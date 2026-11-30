# Canada Labour Market Analytics

**BSMM.8730 · D.4.3 Full Application Submission**

[GitHub repository](https://github.com/Deltazzz/-BSMM.8730-Canada-Labour-Market-Analytics) · [Run the application](#set-up-and-run-on-windows) · [Open the Power BI report](powerbi/Job%20Bank%20-%20Redesigned.pbix) · [Browse the source](src/)

## Contents

- [Project overview](#project-overview)
- [Datasets and sources](#datasets-and-sources)
- [Technology stack](#technology-stack)
- [Set up and run on Windows](#set-up-and-run-on-windows)
- [Refresh the dashboard](#refresh-the-dashboard)
- [System Architecture](#system-architecture)
- [Database Schema](#database-schema)
- [Repository structure and source files](#repository-structure-and-source-files)
- [Troubleshooting](#troubleshooting)
- [Data licence](#data-licence)

## Project overview

This application analyzes Canadian Job Bank postings first advertised from August through October 2026. It tracks changes in posting volume and advertised openings across occupations, locations, and posting channels. It also examines advertised education, experience, pay, and work conditions. A source record represents one posting location and may advertise several openings. The three releases contain **165,297 posting locations** and **317,683 advertised openings**.

- **Reproducible data preparation.** The Python pipeline checks each release against a pinned SHA-256 hash, validates record identifiers and date coverage, and produces cleaned records, a data dictionary, and audit files.
- **SQL analysis and verification.** MySQL views summarize posting counts, response coverage, pay distributions, and work characteristics. The verifier reconciles raw and cleaned records, MySQL view rows, and key aggregates in the SQL exports.
- **Interactive reporting.** Power BI Desktop provides views of demand over time, geography, qualifications, compensation, and work conditions, with occupation drill-through. The PBIX includes the study snapshot and can be refreshed manually from the local database.

The professor confirmed that a local application is sufficient for D.4.3 and that online deployment is optional. This submission runs on Windows, with GitHub providing access to the source and submission artifacts.

## Datasets and sources

| Dataset | Scope and use | Repository files |
| --- | --- | --- |
| [Government of Canada Job Bank](https://open.canada.ca/data/en/dataset/ea639e28-c0fc-48bf-b5dd-b8899bd43072) | Three English monthly releases. The published `.csv` files contain UTF-16 tab-separated records. They supply posting locations, openings, NOC, geography, qualifications, pay, and work conditions. | [August](data/raw/job-bank-open-data-all-job-postings-en-aug2026.csv) · [September](data/raw/job-bank-open-data-all-job-postings-en-sept2026.csv) · [October](data/raw/job-bank-open-data-all-job-postings-en-oct2026.csv) |
| [Statistics Canada table 14-10-0287-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410028701) | Monthly national unemployment rate, seasonally adjusted, for people aged 15 and older. Vector `2062815` provides national context at the month level. | [Dated fallback snapshot](data/reference/statcan-14100287-2026-11-06.json) |
| Cleaned Job Bank dataset | The validated release set in UTF-8 with standardized fields, source identifiers, and derived measures. | [Cleaned records](data/clean/postings.csv) · [Data dictionary](data/clean/data_dictionary.csv) |

## Technology stack

| Technology | Project role |
| --- | --- |
| Windows PowerShell 5.1 or PowerShell 7 | Runs setup, data processing, and verification through `run.ps1`. |
| Python 3.11+ and MySQL Connector/Python | Acquire and validate the releases, transform data, load MySQL, and verify outputs. |
| MySQL Community Server 8.4 and SQL | Store the validated data and run relational integration and analysis. |
| Power BI Desktop and Oracle MySQL Connector/NET | Open the supplied report and refresh it from the local MySQL reporting view. |
| Git and GitHub | Version the source and make the submission files available to reviewers. |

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

## System Architecture

`run.ps1` runs the backend on a local Windows workstation. Python checks and processes the pinned Job Bank releases and Statistics Canada context, loads MySQL, and exports the SQL analysis and audit files. The verifier reconciles those outputs with the original releases and the MySQL reporting view. Power BI Desktop reads that view when a user refreshes the report. GitHub hosts the project repository.

![System architecture showing the external data and GitHub services, local Windows pipeline, MySQL analytics and Power BI Desktop](docs/system-architecture.svg)

[Full-size SVG](docs/system-architecture.svg) · [High-resolution PNG](docs/system-architecture.png) · [Editable diagram source](docs/system-architecture.py)

## Database Schema

The physical ERD shows all 11 MySQL tables and their eight enforced foreign keys. `JobPosting` stores one row per posting location. `PostingQualification` links postings to education and experience terms, and `TimePeriod` provides the shared month key for postings and Statistics Canada observations.

The staging tables `postings` and `releases` have no declared foreign keys. The SQL joins them by `release_month`. Power BI reads the `jobbank.powerbi_postings` view.

![Crow’s Foot ERD for the Job Bank MySQL database](docs/database-schema.svg)

[Full-size SVG](docs/database-schema.svg) · [High-resolution PNG](docs/database-schema.png) · [Editable diagram source](docs/database-schema.py)

## Repository structure and source files

| Path | Purpose |
| --- | --- |
| [`run.ps1`](run.ps1) and [`requirements.txt`](requirements.txt) | Windows execution entry point and pinned Python dependency. |
| [`src/pipeline.py`](src/pipeline.py) | Pinned data acquisition, field normalization, upload to MySQL, and CSV exports. |
| [`src/database.py`](src/database.py) | MySQL connection handling, staging schema creation, and batched loads. |
| [`src/context_data.py`](src/context_data.py) | Statistics Canada retrieval, cached and dated fallback handling, and monthly observation loads. |
| [`src/verify.py`](src/verify.py) | Independent checks of snapshot identifiers, monthly totals, geographic and occupation totals, and hourly pay medians. |
| [`src/relational.sql`](src/relational.sql), [`src/integrate.sql`](src/integrate.sql), and [`src/analysis.sql`](src/analysis.sql) | Table definitions, integration of dimensions and posting facts, analytical views, and the Power BI reporting view. |
| [`data/`](data/) | Raw releases, cleaned records and dictionary, and the dated Statistics Canada reference file. |
| `results/` | Generated analytical CSVs and run audits. |
| [`powerbi/`](powerbi/) | The final Power BI Desktop report with its saved study data. |
| [`docs/`](docs/) | Architecture and ERD exports and editable sources. |

## Troubleshooting

- The runner creates `data/raw/`, `data/clean/`, and `results/` as needed. The MySQL instance and its administrator and loader credentials are stored under your Windows account in `%LOCALAPPDATA%\JobBankMySQL\instance`.
- If port 3307 is already occupied, check which application owns it. The runner only uses the dedicated Job Bank instance.
- If MySQL fails to start, inspect `mysql.err` in the instance directory. If a pinned download is unavailable, place the original CSV for that release in `data/raw/` and rerun. A changed checksum requires checking the source before continuing.

## Data licence

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).
