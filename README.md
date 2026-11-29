# Canada Labour Market Analytics

The project analyzes Government of Canada Job Bank postings first advertised from August through October 2026. One record represents one posting location and can advertise several openings. Statistics Canada unemployment rates provide national context. [Job Bank open data](https://open.canada.ca/data/en/dataset/ea639e28-c0fc-48bf-b5dd-b8899bd43072) · [Statistics Canada table 14-10-0287-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410028701)

## Set up and run on Windows

Install Python 3.11 or newer with the Windows `py` launcher or add Python to PATH. Install or extract MySQL Community Server 8.4. For dashboard refreshes, install Power BI Desktop and Oracle MySQL Connector/NET. [Python](https://www.python.org/downloads/windows/) · [MySQL Community Server](https://dev.mysql.com/downloads/mysql/8.4.html) · [Power BI MySQL connector](https://learn.microsoft.com/en-us/power-query/connectors/mysql-database)

Open Windows PowerShell 5.1 or PowerShell 7 in the project folder and run:

```powershell
.\run.ps1
```

If the runner cannot locate MySQL, pass the directory that contains `bin\mysqld.exe`:

```powershell
.\run.ps1 -ServerHome "C:\path\to\mysql"
```

If PowerShell blocks the downloaded script, review it and use `Unblock-File -LiteralPath .\run.ps1`. If your account policy still blocks local scripts and your organization permits it, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` in that PowerShell window.

The runner prepares Python, starts the dedicated local MySQL instance, downloads and checks the three pinned releases, cleans and loads the data, runs the SQL analysis, and verifies the results. Run the same command again to rebuild using the cached releases. Expected totals are **165,297 posting locations** and **317,683 advertised openings**. The script reports both totals after verification passes.

## Refresh the dashboard

Open [Job Bank - Redesigned.pbix](powerbi/Job%20Bank%20-%20Redesigned.pbix) in Power BI Desktop and select **Home → Refresh**. Use these settings when prompted:

| Setting | Value |
| --- | --- |
| Server | `127.0.0.1:3307` |
| Database | `jobbank` |
| Authentication | Database |
| Username | `jobbank_reader` |
| Password | Leave blank |

The demonstration account connects over localhost with TLS and can read only `jobbank.powerbi_postings`. Connector/NET 26.10 accepted a blank password in a standalone connection test. If Power BI prompts for old credentials, clear that source's saved credentials under **File → Options and settings → Data source settings**, then retry with Database authentication. Keep encrypted connections enabled. You can open the report with its saved study data while resolving a connector issue. [Microsoft MySQL connector setup](https://learn.microsoft.com/en-us/power-query/connectors/mysql-database)

## Files and troubleshooting

- `src/` holds the Python pipeline, verifier and SQL. `data/reference/` contains the dated Statistics Canada fallback.
- `data/raw/`, `data/clean/` and `results/` appear during a run. The MySQL instance and its administrator and loader credentials are stored under your Windows account in `%LOCALAPPDATA%\JobBankMySQL\instance`.
- If port 3307 is already occupied, check which application owns it. The runner only uses the dedicated Job Bank instance.
- If MySQL fails to start, inspect `mysql.err` in the instance directory. If a pinned download is unavailable, place the original CSV for that release in `data/raw/` and rerun. A changed checksum requires checking the source before continuing.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).
