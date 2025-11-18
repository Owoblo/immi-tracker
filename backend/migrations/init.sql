-- Immigration Tracker Database Schema
-- This schema supports time-series analysis of Canadian immigration and labour market data

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table: source_runs
-- Tracks data ingestion runs for monitoring and debugging
CREATE TABLE IF NOT EXISTS source_runs (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL,
    run_started_at TIMESTAMP NOT NULL DEFAULT NOW(),
    run_finished_at TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'running', -- running, success, failed
    rows_fetched INTEGER,
    error_message TEXT,
    metadata JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_source_runs_name_started ON source_runs(source_name, run_started_at DESC);
CREATE INDEX idx_source_runs_status ON source_runs(status);

-- Table: ircc_processing_times
-- IRCC processing times by program and country
CREATE TABLE IF NOT EXISTS ircc_processing_times (
    id SERIAL PRIMARY KEY,
    source_date DATE NOT NULL,
    program VARCHAR(100) NOT NULL, -- work_permit, express_entry, study_permit, pnp, etc.
    country_of_applicant VARCHAR(100), -- nullable, for country-specific times
    median_processing_days INTEGER,
    percentile_80_days INTEGER,
    percentile_90_days INTEGER,
    service_standard_days INTEGER,
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(source_date, program, COALESCE(country_of_applicant, ''))
);

CREATE INDEX idx_ircc_proc_times_date_program ON ircc_processing_times(source_date DESC, program);
CREATE INDEX idx_ircc_proc_times_program ON ircc_processing_times(program);

-- Table: ircc_inventory_monthly
-- Monthly application inventory (backlog) by program
CREATE TABLE IF NOT EXISTS ircc_inventory_monthly (
    id SERIAL PRIMARY KEY,
    year_month VARCHAR(7) NOT NULL, -- YYYY-MM format
    program VARCHAR(100) NOT NULL,
    applications_in_inventory INTEGER NOT NULL,
    service_standard_days INTEGER,
    applications_over_standard INTEGER, -- count exceeding service standard
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(year_month, program)
);

CREATE INDEX idx_ircc_inventory_month_program ON ircc_inventory_monthly(year_month DESC, program);

-- Table: landings_monthly
-- Immigration landings by type and province
CREATE TABLE IF NOT EXISTS landings_monthly (
    id SERIAL PRIMARY KEY,
    year_month VARCHAR(7) NOT NULL,
    landing_type VARCHAR(50) NOT NULL, -- permanent, temporary, student, work_permit
    province VARCHAR(2), -- two-letter province code (ON, BC, etc.)
    country_of_origin VARCHAR(100),
    count INTEGER NOT NULL,
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(year_month, landing_type, COALESCE(province, ''), COALESCE(country_of_origin, ''))
);

CREATE INDEX idx_landings_month_province ON landings_monthly(year_month DESC, province);
CREATE INDEX idx_landings_type ON landings_monthly(landing_type);

-- Table: job_vacancies
-- Job vacancy statistics by province and occupation
CREATE TABLE IF NOT EXISTS job_vacancies (
    id SERIAL PRIMARY KEY,
    year_month VARCHAR(7) NOT NULL,
    province VARCHAR(2) NOT NULL,
    noc_group VARCHAR(10), -- NOC code (e.g., '72', '1234')
    industry VARCHAR(100), -- NAICS industry classification
    vacancies_count INTEGER NOT NULL,
    avg_posted_salary NUMERIC(10, 2),
    vacancy_rate NUMERIC(5, 2), -- percentage
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(year_month, province, COALESCE(noc_group, ''), COALESCE(industry, ''))
);

CREATE INDEX idx_vacancies_month_province ON job_vacancies(year_month DESC, province);
CREATE INDEX idx_vacancies_noc ON job_vacancies(noc_group);

-- Table: cops_projections
-- Canadian Occupational Projection System long-term forecasts
CREATE TABLE IF NOT EXISTS cops_projections (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL,
    noc_group VARCHAR(10) NOT NULL,
    province VARCHAR(2),
    projected_openings INTEGER,
    projected_shortage_index NUMERIC(5, 2), -- custom index 0-100
    employment_outlook VARCHAR(50), -- 'favorable', 'limited', etc.
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(year, noc_group, COALESCE(province, ''))
);

CREATE INDEX idx_cops_year_noc ON cops_projections(year, noc_group);

-- Table: provincial_pnp
-- Provincial Nominee Program allocations and nominations
CREATE TABLE IF NOT EXISTS provincial_pnp (
    id SERIAL PRIMARY KEY,
    province VARCHAR(2) NOT NULL,
    year_month VARCHAR(7) NOT NULL,
    nominations_allocated INTEGER,
    nominations_issued INTEGER,
    target_occupations TEXT[], -- array of NOC codes
    notes TEXT,
    retrieved_at TIMESTAMP NOT NULL DEFAULT NOW(),
    source_run_id INTEGER REFERENCES source_runs(id),
    UNIQUE(province, year_month)
);

CREATE INDEX idx_pnp_province_month ON provincial_pnp(province, year_month DESC);

-- Table: derived_metrics
-- Pre-computed metrics for fast dashboard queries
CREATE TABLE IF NOT EXISTS derived_metrics (
    id SERIAL PRIMARY KEY,
    year_month VARCHAR(7) NOT NULL,
    province VARCHAR(2),
    noc_group VARCHAR(10),
    immigrants_landed_count INTEGER DEFAULT 0,
    vacancies_count INTEGER DEFAULT 0,
    shortage_ratio NUMERIC(10, 2), -- vacancies / landings
    backlog_count INTEGER DEFAULT 0,
    processing_time_median INTEGER, -- median processing days
    processing_delay_index NUMERIC(5, 2), -- median / service_standard
    vacancy_growth_rate NUMERIC(5, 2), -- % growth vs 12 months prior
    computed_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE(year_month, COALESCE(province, ''), COALESCE(noc_group, ''))
);

CREATE INDEX idx_derived_month_province ON derived_metrics(year_month DESC, province);
CREATE INDEX idx_derived_shortage ON derived_metrics(shortage_ratio DESC NULLS LAST);
CREATE INDEX idx_derived_noc ON derived_metrics(noc_group);

-- Table: noc_mappings
-- NOC code to occupation name mappings
CREATE TABLE IF NOT EXISTS noc_mappings (
    noc_code VARCHAR(10) PRIMARY KEY,
    noc_title VARCHAR(200) NOT NULL,
    noc_version VARCHAR(10) DEFAULT '2021', -- NOC 2016, 2021, etc.
    skill_level VARCHAR(2),
    broad_category VARCHAR(100)
);

-- Insert sample NOC mappings (extend as needed)
INSERT INTO noc_mappings (noc_code, noc_title, noc_version, skill_level, broad_category) VALUES
    ('72', 'Industrial, electrical and construction trades', '2021', 'B', 'Trades'),
    ('13', 'Finance, insurance and related business', '2021', 'B', 'Business'),
    ('31', 'Professional occupations in health', '2021', 'A', 'Health'),
    ('63', 'Service supervisors and specialized service', '2021', 'B', 'Services'),
    ('21', 'Professional occupations in natural and applied sciences', '2021', 'A', 'STEM')
ON CONFLICT (noc_code) DO NOTHING;

-- Table: province_mappings
-- Province code to name mappings
CREATE TABLE IF NOT EXISTS province_mappings (
    province_code VARCHAR(2) PRIMARY KEY,
    province_name VARCHAR(50) NOT NULL,
    region VARCHAR(50) -- Atlantic, Central, Prairie, West Coast
);

INSERT INTO province_mappings (province_code, province_name, region) VALUES
    ('AB', 'Alberta', 'Prairie'),
    ('BC', 'British Columbia', 'West Coast'),
    ('MB', 'Manitoba', 'Prairie'),
    ('NB', 'New Brunswick', 'Atlantic'),
    ('NL', 'Newfoundland and Labrador', 'Atlantic'),
    ('NS', 'Nova Scotia', 'Atlantic'),
    ('NT', 'Northwest Territories', 'North'),
    ('NU', 'Nunavut', 'North'),
    ('ON', 'Ontario', 'Central'),
    ('PE', 'Prince Edward Island', 'Atlantic'),
    ('QC', 'Quebec', 'Central'),
    ('SK', 'Saskatchewan', 'Prairie'),
    ('YT', 'Yukon', 'North')
ON CONFLICT (province_code) DO NOTHING;

-- View: latest_processing_times
-- Convenience view for most recent processing time data
CREATE OR REPLACE VIEW latest_processing_times AS
SELECT DISTINCT ON (program, country_of_applicant)
    program,
    country_of_applicant,
    source_date,
    median_processing_days,
    percentile_90_days,
    service_standard_days,
    ROUND(CAST(median_processing_days AS NUMERIC) / NULLIF(service_standard_days, 0), 2) AS delay_index
FROM ircc_processing_times
ORDER BY program, country_of_applicant, source_date DESC;

-- View: province_shortage_summary
-- Summary of shortage metrics by province
CREATE OR REPLACE VIEW province_shortage_summary AS
SELECT
    dm.province,
    pm.province_name,
    dm.year_month,
    SUM(dm.vacancies_count) as total_vacancies,
    SUM(dm.immigrants_landed_count) as total_newcomers,
    ROUND(AVG(dm.shortage_ratio), 2) as avg_shortage_ratio,
    ROUND(AVG(dm.vacancy_growth_rate), 2) as avg_vacancy_growth,
    COUNT(DISTINCT dm.noc_group) as occupation_count
FROM derived_metrics dm
LEFT JOIN province_mappings pm ON dm.province = pm.province_code
WHERE dm.province IS NOT NULL
GROUP BY dm.province, pm.province_name, dm.year_month;

-- Grant permissions (adjust as needed for production)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO immiuser;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO immiuser;
