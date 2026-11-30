# Deployment verification

- **Application** — Canada Labour Market Analytics, Job Bank-only edition
- **Verification date** — 30 November 2026, America/Toronto (EST, UTC−05:00)
- **Baseline** — `19bb93c3b327648ea086d351769c0fff532a0013`
- **Review branch** — `test/deployment-verification`

**Result:** All 14 checks passed, including the fresh deployment, repeat run, and four Power BI Desktop checks. The refreshed dashboard returned **165,297 posting locations** and **317,683 advertised openings**.

## Environment

| Component | Observed |
| --- | --- |
| Workstation | AMD Ryzen 9 9950X3D, 16 cores / 32 logical processors, 47.7 GiB RAM |
| Graphics and storage | NVIDIA GeForce RTX 5090 and a ToDesk virtual display adapter listed by Windows. The system drive had 167.2 GiB free at inventory time. |
| Operating system | Windows 11 Pro, 64-bit, build 26200 |
| Shells | Windows PowerShell 5.1.26100.9818 and PowerShell 7.6.9 |
| Python | CPython 3.15.2 in the checkout's virtual environment, pip 26.2.2, MySQL Connector/Python 9.5.0 |
| MySQL | Community Server 8.4.11, Win64 x86-64 |
| Power BI | Power BI Desktop 2.159.1231.0 (26.10) installed, MySQL Connector/NET 26.10.0.0 |
| Repository | Git 2.55.0.windows.3. The deployment worktree started at the same commit as GitHub `main` and `test/deployment-verification`. |

## Execution log

Times were recorded on the test workstation. The successful deployment runs used the raw CSVs tracked in the checkout. A separate download check used an empty scratch directory.

| ID | Command or test action | Start | End | Exit |
| --- | --- | --- | --- | --- |
| DEP-01 | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -ServerHome "$serverHome"`, with an isolated Windows profile while port 3307 was occupied | 06:01:24.681 | 06:01:30.016 | 1 |
| DEP-02 | Same Windows PowerShell command, after freeing port 3307. The runner initialized a fresh MySQL data directory. | 06:02:51.218 | 06:03:39.066 | 0 |
| DATA-02 | `.\.venv\Scripts\python.exe -B -`, calling the existing `pipeline.acquire(True)` with a temporary empty raw-data directory | 06:03:15.154 | 06:03:21.154 | 0 |
| REP-01 | `pwsh.exe -NoProfile -ExecutionPolicy Bypass -File .\run.ps1`, with the same isolated instance running and the MySQL installation path detected automatically | 06:03:41.640 | 06:04:26.648 | 0 |
| PB-01–PB-04 | Open a temporary copy of the shipped PBIX in Power BI Desktop. Visit the pages, test the slicer and drill-through, then use **Home → Refresh**. | 06:12:08.808 | 06:16:34.132 | Desktop checks passed |

`$serverHome` is the installed MySQL 8.4.11 Community Server directory. `LOCALAPPDATA` was overridden for the child runner so the deployment created a separate MySQL instance. The original Job Bank instance was authenticated and identified by its configured PID path before it was stopped. It was restarted and verified at **06:04:31.894 EST**. The temporary process-scoped execution policy applied only to the test invocations.

## Test results

| ID | Test | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| DEP-01 | Occupied-port guard | Exit before initialization or load when a different instance holds port 3307. | Python setup installed the pinned connector. At MySQL startup the runner reported `Port 3307 is already in use by another application.` and returned exit 1. | Pass |
| DEP-02 | Fresh database deployment | Initialize MySQL, load the three pinned releases, run SQL analysis, and pass the verifier. | The runner completed all four stages in 47.85 s. The verifier reported 165,297 posting locations and 317,683 advertised openings. | Pass |
| DATA-01 | Tracked CSV integrity | The three checkout CSVs match the hashes pinned by the pipeline. | All three matched byte for byte by SHA-256. See the checksum evidence below. | Pass |
| DATA-02 | Public source acquisition | All three releases download into an empty cache and pass the checksum guard. | Three downloads completed with the same sizes and hashes as the tracked CSVs. | Pass |
| DB-01 | Connectivity and schema | MySQL serves `jobbank` on `127.0.0.1:3307`. Nine base tables, six foreign keys, and 15 views are present. | The listener was `127.0.0.1:3307`. MySQL reported nine base tables, 113 base-table columns, six foreign keys, 15 views, three `TimePeriod` rows, 165,297 `JobPosting` rows, and 134,346 qualification links. | Pass |
| DB-02 | TLS | The reader negotiates TLS and the server refuses a connection with TLS disabled. | `require_secure_transport=ON`; the successful session negotiated TLS 1.3 with `TLS_AES_256_GCM_SHA384`. The deliberately non-TLS attempt was rejected with MySQL error 1045. | Pass |
| DB-03 | Reader permissions | `jobbank_reader@localhost` can select the reporting view. Direct access to staging rows is denied. | `SHOW GRANTS` returned `USAGE` and `SELECT` on `jobbank.powerbi_postings` only. A direct `SELECT` on `postings` returned MySQL error 1142. | Pass |
| SQL-01 | Row and result reconciliation | Raw and clean snapshot IDs reconcile with the SQL reporting view. Monthly, geography, occupation, and hourly pay checks pass. | Both verifier runs passed. Independent view aggregation matched `results/monthly.csv` for each month. The view had 165,297 distinct snapshot IDs and 29 columns. | Pass |
| REP-01 | Repeated execution | Reuse the isolated instance and reproduce the first deployment's data and analytical results. | PowerShell 7 completed in 45.01 s. All 20 comparable CSV files and every ordered reporting-view row matched. The source-audit values matched after excluding the run timestamp. | Pass |
| PBI-01 | Connector/NET and packaged report | TLS connection with the Power BI reader settings returns expected totals. The PBIX contains its saved model and seven pages. | Connector/NET 26.10 connected over TLS and returned both totals. The PBIX passed ZIP integrity checks and contained the embedded model and seven report pages. | Pass |

### Dataset checksum evidence

Each SHA-256 value matched the corresponding pin in [`src/pipeline.py`](../src/pipeline.py) for both the checkout file and its fresh download. The unit is one first-advertised Job Bank posting location. Openings are summed separately.

| Release | Bytes | SHA-256 |
| --- | ---: | --- |
| August 2026 | 47,922,744 | `f2ad4cfa3eb5fd9fb9b1aaf846f8dfdb4f83f4fca221db4b819702053242a75f` |
| September 2026 | 46,462,508 | `0952ffeea10eb20e9b794c1e695140cfb93529e58a88b0382d9d7b88f5eb548c` |
| October 2026 | 52,295,194 | `07751bcfd66148a419f96d354a2c595d2b7898d893c1b2604adfd47b0b42244f` |

### SQL and reproducibility evidence

| Posting month | Posting locations | Advertised openings |
| --- | ---: | ---: |
| August 2026 | 53,799 | 96,054 |
| September 2026 | 52,368 | 95,555 |
| October 2026 | 59,130 | 126,074 |
| **Total** | **165,297** | **317,683** |

The runs were compared using SHA-256 over the ordered reporting rows and the published CSVs. The source audit's `processed_at` field was excluded from the comparison because it records the run time. The rest of its values matched.

| Artifact or check | SHA-256 observed in both runs |
| --- | --- |
| Reporting view, all row values ordered by snapshot ID | `6705c6d73756541d6249035c10716b2c305d2bc389bbc8178b7c7c7fe6434203` |
| Reporting view, column metadata | `cb6457d7eb1e11c1736244818ab31a42f21e9f1f01d780af1416d5d34f98aab7` |
| `data/clean/postings.csv` | `0506e7c75ba277738bcdd410db7cd630ce6f8235fcda4af918d93d3c16a84cc5` |
| `results/monthly.csv` | `8d5983a3b9d50ddc0225a62f97c8f7c27bc42ee972a370c12fc106dadb44ba66` |
| `results/pay.csv` | `c12ae2d6054c149f8a90e5905af94853251e53467624e3f5ca86a74e6362dee9` |
| `results/integration.csv` | `5f44013ed10cf1253d6aed0ddb298fce3f86ecd933a5261fe65d3c607c1cc0ba` |

### Errors and corrective actions

- The first isolated attempt found port 3307 occupied. After confirming it belonged to the existing Job Bank instance, the test paused that instance, ran against a separate data directory, and restored the original instance.
- The restricted shell could not read Windows CIM inventory. The inventory was rerun with access to the Windows host and returned the hardware and OS values above. The application's deployment code remained as shipped.
- Expected security denials were exercised with a plaintext connection and an unauthorized table read. The authorized TLS session and view query succeeded.

### Supporting logs

The following lines are from the deployment and verification output. Local profile paths were redacted and credentials were omitted.

```text
[2/4] Starting the dedicated MySQL instance
MySQL ready on 127.0.0.1:3307.
[3/4] Acquiring releases, loading data and running SQL analysis
Rebuilt cleaned records, MySQL database, audit and analysis tables.
[4/4] Verifying inputs, MySQL and analytical results
Verified 165,297 posting locations and 317,683 advertised openings.
Raw releases, clean identifiers, MySQL rows, monthly results, geography, occupations and hourly medians agree.
Repeat snapshots match across both runs.
Listener 127.0.0.1:3307
Connector/NET over TLS: 165297 posting locations, 317683 advertised openings.
```

The local evidence files are `run-1.log`, `run-2.log`, `run-1.json`, `run-2.json`, and `schema.txt`. The JSON snapshots record the checksums and the read-only probe results. No database credentials are included.

## Power BI Desktop verification

These checks were performed on a temporary copy of the [shipped PBIX](../powerbi/Job%20Bank%20-%20Redesigned.pbix) using the [Power BI setup instructions](../README.md#refresh-the-dashboard). Desktop initially showed the Windows authentication tab. Switching to **Database** and entering the documented localhost reader account with a blank password allowed refresh to complete.

| ID | Manual action | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| PB-01 | Open the PBIX and visit the six visible pages. | Each page renders. With filters cleared, Overview shows 165,297 posting locations and 317,683 advertised openings. | Overview, Demand Over Time, Geographic Distribution, Qualifications, Compensation, and Work Conditions all loaded. Overview showed both expected totals. | Pass |
| PB-02 | Select August 2026 in the time-period slicer, navigate to Demand, then clear the filter. | The selection carries across the relevant pages and returns 53,799 posting locations and 96,054 openings. Clearing it restores full totals. | Overview and Demand both showed 53,799 locations and 96,054 openings with August selected. Clearing the slicer restored 165,297 and 317,683. | Pass |
| PB-03 | Choose an occupation row on Overview and open its drill-through page. | Occupation detail opens with the selected occupation's context. Back returns to the report. | Cooks (63200) opened in Occupation detail with 7,261 posting locations and 11,018 openings. **Back to selection** returned to Overview. | Pass |
| PB-04 | With MySQL running, choose **Home → Refresh** using the README connection settings. | Desktop completes refresh over the local MySQL connection and the unfiltered KPIs match the verified totals. | The **Postings** partition recorded a refresh at 06:15:46.413 EST. A read-only query of the in-memory Power BI model returned 165,297 rows and 317,683 advertised openings, matching Overview and MySQL. | Pass |

After refresh, the local Analysis Services endpoint returned the following evidence.

```text
Postings partition RefreshedTime (UTC) | 2026-11-30T11:15:46.4133330
COUNTROWS(Postings)                  | 165297
SUM(Postings[Vacancies])             | 317683
```

The temporary session was closed without saving. The shipped PBIX retained its SHA-256 hash.
