"""Reconcile raw releases, clean rows and MySQL analytical results."""
import csv
from collections import Counter, defaultdict
from statistics import median

from database import connect
from pipeline import CLEAN, RESULTS, acquire


def require(test, message):
    if not test:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def main():
    ids=set()
    counts=Counter()
    openings=Counter()
    raw_hourly=defaultdict(list)
    ecount=Counter()
    for month,path,_,_ in acquire(False):
        with path.open(encoding="utf-16",newline="") as f:
            for r in csv.DictReader(f,delimiter="\t"):
                key=r["WIC Job Location Snapshot ID"]
                require(key and key not in ids,"Duplicate ID")
                ids.add(key)
                require(r["First Posting Date"][:7].replace("/","-")==month,"Wrong posting month")
                counts[month]+=1
                openings[month]+=int(r["Vacancy Count"])
                ecount[month]+=int(r["External Indicator"])
                if r["Salary Per"]=="Hour" and r["Salary Minimum"]!="NA" and r["Salary Maximum"]!="NA":
                    lo,hi=map(float,[r["Salary Minimum"],r["Salary Maximum"]])
                    if 0<lo<=hi:
                        raw_hourly[month].append((lo+hi)/2)
    checkids=set()
    for r in rows(CLEAN/"postings.csv"):
        require(r["snapshot_id"] not in checkids,"Duplicate cleaned ID")
        checkids.add(r["snapshot_id"])
    require(ids==checkids,"Raw and cleaned CSV identifiers differ")
    b_ids=set()
    b_counts=Counter()
    b_open=Counter()
    b_hour=defaultdict(list)
    with connect("reader") as db, db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT * FROM powerbi_postings")
        for r in cursor:
            require(r["Snapshot ID"] not in b_ids,"Duplicate MySQL view ID")
            b_ids.add(r["Snapshot ID"])
            b_counts[r["Month"]]+=1
            b_open[r["Month"]]+=int(r["Vacancies"])
            if r["Pay period"]=="Hour" and r["Midpoint amount"]:
                b_hour[r["Month"]].append(float(r["Midpoint amount"]))
    require((ids,counts,openings)==(b_ids,b_counts,b_open),"MySQL report view differs from raw data")
    monthly=list(rows(RESULTS/"monthly.csv"))
    require(set(counts)=={r["posting_month"] for r in monthly},"Missing month in output")
    for r in monthly:
        m=r["posting_month"]
        require((counts[m],openings[m],ecount[m])==tuple(int(r[k]) for k in ["records","advertised_openings","external"]),"Monthly measures differ")
    for r in rows(RESULTS/"pay.csv"):
        if r["scope"]=="Canada" and r["salary_per"]=="Hour":
            m=r["posting_month"]
            require(len(raw_hourly[m])==int(r["comparable_records"]) and median(raw_hourly[m])==float(r["median_midpoint"])==median(b_hour[m]),"Hourly pay mismatch")
    for name in ("occupations","provinces","geography"):
        sums=Counter()
        for r in rows(RESULTS/(name+".csv")):
            sums[r["posting_month"]]+=int(r["records"])
        require(sums==counts,name+" totals differ")
    require(sum(counts.values()) == 165297 and sum(openings.values()) == 317683,
            "Study totals differ from the pinned releases")
    print(f"Verified {len(ids):,} posting locations and {sum(openings.values()):,} advertised openings.")
    print("Raw releases, clean identifiers, MySQL rows, monthly results, geography, occupations and hourly medians agree.")

if __name__=="__main__":
    main()
