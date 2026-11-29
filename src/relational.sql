-- Define the normalized dimensions, posting facts, and source context tables. InnoDB
-- supplies foreign-key checks and supports the transaction that replaces study facts.
CREATE TABLE IF NOT EXISTS Occupation (
    occupation_id INT AUTO_INCREMENT PRIMARY KEY, noc_code CHAR(5) NOT NULL UNIQUE,
    occupation_title VARCHAR(255), classification VARCHAR(16) NOT NULL DEFAULT 'NOC 2021'
) ENGINE=InnoDB;
-- Store a binary SHA-256 key for the exact location tuple. The labels can remain nullable
-- without weakening the unique key used by integration.
CREATE TABLE IF NOT EXISTS Location (
    location_id INT AUTO_INCREMENT PRIMARY KEY, natural_key BINARY(32) NOT NULL UNIQUE,
    province VARCHAR(80), city VARCHAR(255), economic_region VARCHAR(255)
) ENGINE=InnoDB;
-- Use a monthly key and calendar attributes so posting and survey records can refer to the
-- same period.
CREATE TABLE IF NOT EXISTS TimePeriod (
    period_id CHAR(7) PRIMARY KEY, period_date DATE NOT NULL UNIQUE,
    calendar_year SMALLINT NOT NULL, calendar_month TINYINT NOT NULL
) ENGINE=InnoDB;
-- Qualify each label by its domain so an education level and an experience level with the
-- same text remain separate.
CREATE TABLE IF NOT EXISTS Qualification (
    qualification_id INT AUTO_INCREMENT PRIMARY KEY, qualification_type VARCHAR(16) NOT NULL,
    qualification_name VARCHAR(255) NOT NULL, UNIQUE(qualification_type,qualification_name)
) ENGINE=InnoDB;
-- Model one fact per posting location. An occupation match may be absent, while every fact
-- requires a location and a month. Store pay with its original unit.
CREATE TABLE IF NOT EXISTS JobPosting (
    posting_id VARCHAR(40) PRIMARY KEY, occupation_id INT, location_id INT NOT NULL, period_id CHAR(7) NOT NULL,
    salary_min DECIMAL(18,6), salary_max DECIMAL(18,6), salary_per VARCHAR(80), vacancies INT UNSIGNED NOT NULL,
    weekly_hours_min DECIMAL(18,6), weekly_hours_max DECIMAL(18,6), employment_type VARCHAR(80),
    FOREIGN KEY (occupation_id) REFERENCES Occupation(occupation_id),
    FOREIGN KEY (location_id) REFERENCES Location(location_id),
    FOREIGN KEY (period_id) REFERENCES TimePeriod(period_id)
) ENGINE=InnoDB;
-- The composite key prevents duplicate qualification links. Cascading from the posting
-- permits a clean fact reload without deleting the lookup terms.
CREATE TABLE IF NOT EXISTS PostingQualification (
    posting_id VARCHAR(40) NOT NULL, qualification_id INT NOT NULL, PRIMARY KEY(posting_id,qualification_id),
    FOREIGN KEY (posting_id) REFERENCES JobPosting(posting_id) ON DELETE CASCADE,
    FOREIGN KEY (qualification_id) REFERENCES Qualification(qualification_id)
) ENGINE=InnoDB;
-- Reserve a separate table for dated occupation-page text and provenance. The current load
-- records that automated occupation-page retrieval was skipped.
CREATE TABLE IF NOT EXISTS ScrapedJobText (
    scraped_text_id BIGINT AUTO_INCREMENT PRIMARY KEY, occupation_id INT NOT NULL,
    page_url VARCHAR(512) NOT NULL, description TEXT, duties TEXT, requirements TEXT, retrieved_at DATETIME NOT NULL,
    UNIQUE(occupation_id,page_url,retrieved_at), FOREIGN KEY (occupation_id) REFERENCES Occupation(occupation_id)
) ENGINE=InnoDB;
-- Store survey series metadata once. Observations reference the series and period rather
-- than repeating national context on every posting.
CREATE TABLE IF NOT EXISTS StatCanSeries (
    series_id INT PRIMARY KEY, series_title VARCHAR(255) NOT NULL, geography VARCHAR(80) NOT NULL,
    unit VARCHAR(20) NOT NULL, table_code VARCHAR(20) NOT NULL
) ENGINE=InnoDB;
-- Allow one observation per series and month and retain the source URL for the value
-- loaded.
CREATE TABLE IF NOT EXISTS StatCanObservation (
    series_id INT NOT NULL, period_id CHAR(7) NOT NULL, value DECIMAL(9,3) NOT NULL, source_url TEXT NOT NULL,
    PRIMARY KEY(series_id,period_id), FOREIGN KEY(series_id) REFERENCES StatCanSeries(series_id),
    FOREIGN KEY(period_id) REFERENCES TimePeriod(period_id)
) ENGINE=InnoDB;
