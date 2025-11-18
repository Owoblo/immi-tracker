# Methodology & Data Sources

This document provides detailed information about data sources, cleaning procedures, metrics computation, and known limitations.

## Data Sources

### 1. IRCC Processing Times

**Official Source**: https://www.canada.ca/en/immigration-refugees-citizenship/services/application/check-processing-times.html

**What it contains**:
- Median and 90th percentile processing times
- Service standard benchmarks
- Updated monthly by IRCC

**Data Collection Method** (Production):
```python
# IRCC publishes processing time data via their website
# Options:
# 1. Scrape the processing times page (respect robots.txt)
# 2. Use undocumented JSON endpoints (may change)
# 3. Parse Open Government CSV releases

# Example structure:
{
  "program": "work_permit",
  "country": null,  # Global average
  "median_days": 75,
  "percentile_90_days": 105,
  "service_standard_days": 60,
  "as_of_date": "2024-09-30"
}
```

**MVP Implementation**: Sample data generator producing realistic values

**Cleaning Steps**:
1. Normalize program names to standard codes
2. Convert dates to ISO format (YYYY-MM-DD)
3. Handle missing country-specific data (use global average)
4. Flag outliers (>3x service standard)

**Update Frequency**: Monthly (IRCC publishes ~monthly)

---

### 2. IRCC Application Inventory

**Official Source**: IRCC monthly operational reports / Open Government datasets

**What it contains**:
- Number of applications in inventory (backlog)
- Applications exceeding service standards
- Breakdown by program

**Data Collection Method** (Production):
```python
# Access via Open Government portal
# Dataset: "Immigration Applications Inventory"
# https://open.canada.ca/data/en/dataset/...

# Parse CSV format:
# year_month,program,applications_in_inventory,over_standard_count
# 2024-09,work_permit,52000,18200
```

**MVP Implementation**: Sample data with realistic growth trends

**Cleaning Steps**:
1. Standardize year-month format (YYYY-MM)
2. Validate inventory counts (non-negative integers)
3. Calculate over-standard percentage
4. Handle program name variations

---

### 3. Immigration Landings Data

**Official Sources**:
- Permanent Residents: Open Government - "Permanent Residents Monthly IRCC Updates"
- Temporary Residents: Open Government - "Temporary Residents Data"

**What it contains**:
- Monthly counts of new arrivals
- Breakdown by province, country of origin, category

**Data Collection Method** (Production):
```python
# Open Government API or CSV downloads
# Tables:
# - PR landings by province
# - Work permit issuances by province
# - Study permit holders by province

# Aggregate to monthly totals
# Map province names to 2-letter codes
```

**MVP Implementation**: Sample data with provincial distribution

**Cleaning Steps**:
1. Normalize province names to codes (ON, BC, etc.)
2. Map landing categories to standard types
3. Handle regional aggregations (combine territories if needed)
4. Fill missing months with interpolation

---

### 4. Job Vacancy Data (JVWS)

**Official Source**: Statistics Canada Table 14-10-0325-01
- **Title**: "Job vacancies, payroll employees, and job vacancy rate by province and territory, quarterly, unadjusted for seasonality"
- **API**: https://www150.statcan.gc.ca/t1/wds/rest/

**What it contains**:
- Job vacancy counts by province
- Vacancy rates by industry (NAICS)
- Quarterly data (convert to monthly estimates)

**Data Collection Method** (Production):
```python
# StatsCan Web Data Service (WDS) REST API
import requests

url = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods"
params = {
    "productId": "14100325",  # Table PID
    "coordinate": "1.1.1.1",   # Dimension coordinates
    "latestN": 20              # Last 20 quarters
}

response = requests.post(url, json=params)
data = response.json()

# Parse and normalize to monthly
# Map NAICS to NOC (requires crosswalk table)
```

**MVP Implementation**: Sample data by province and NOC

**Cleaning Steps**:
1. Convert quarterly to monthly (divide by 3, distribute)
2. Map NAICS industry codes to NOC occupation groups
3. Handle seasonally unadjusted data
4. Impute missing province-NOC combinations

**Mapping Challenge**: JVWS uses NAICS (industry), but immigration uses NOC (occupation)
- **Solution**: Use StatsCan concordance tables or approximate mapping
- NOC 2021 → NAICS 2017 crosswalk available from StatsCan

---

### 5. Provincial Nominee Programs (PNP)

**Sources** (varies by province):
- Ontario: OINP reports
- British Columbia: BC PNP statistics
- Alberta: AINP annual reports
- Others: Provincial immigration websites

**What it contains**:
- Nomination allocations by year
- Nominations issued by stream
- Target occupations (NOC lists)

**Data Collection Method** (Production):
- Scrape provincial websites (PDF/HTML reports)
- Manual data entry (low frequency - quarterly/annual)
- Email alerts for new reports

**MVP Implementation**: Partial - not fully integrated

**Cleaning Steps**:
1. Extract tables from PDF reports (tabula-py)
2. Standardize occupation lists to NOC codes
3. Handle program name changes over time

---

## Derived Metrics

All derived metrics are computed by `data_pipeline/compute_metrics.py`

### Shortage Ratio

**Formula**:
```
shortage_ratio = vacancies_count / max(1, immigrants_landed_count)
```

**Interpretation**:
- **< 1**: More newcomers than vacancies (surplus)
- **1-2**: Roughly balanced
- **2-5**: Moderate shortage (2-5 vacancies per newcomer)
- **5-10**: High shortage
- **> 10**: Critical shortage (severe mismatch)

**Caveats**:
- Assumes newcomers enter labour force immediately (not realistic)
- Does not account for occupation matching
- Provincial aggregation masks sub-provincial variation

**Improvements Needed**:
- Weight by NOC-specific landing rates
- Adjust for labour force participation delays
- Include credential recognition barriers

---

### Processing Delay Index

**Formula**:
```
delay_index = median_processing_days / service_standard_days
```

**Interpretation**:
- **< 1**: Faster than service standard
- **1**: Meeting service standard
- **1.5**: 50% slower than standard
- **> 2**: Significantly delayed (2x or more)

**Usage**:
- Highlights program-specific bottlenecks
- Predicts labour supply delays
- Identifies trends (improving vs worsening)

---

### Province Need Score

**Formula**:
```
need_score = (
    normalized_vacancy_rate * 0.50 +
    normalized_shortage_ratio * 0.30 +
    normalized_vacancy_growth * 0.20
)
```

**Components**:
1. **Vacancy Rate** (50% weight): Total vacancies / labour force size
2. **Shortage Ratio** (30% weight): Vacancies / newcomers
3. **Vacancy Growth** (20% weight): YoY percentage change

**Normalization**:
- Min-max scaling to [0, 1] range
- Caps at reasonable thresholds to avoid outliers

**Interpretation**:
- Score 0-30: Low need
- Score 30-50: Moderate need
- Score 50-70: High need
- Score 70-100: Critical need

**Limitations**:
- Weights are subjective (could use PCA or expert elicitation)
- Does not account for provincial policies
- Ignores quality-of-life factors affecting settlement

---

## Data Quality & Caveats

### Known Issues

1. **Temporal Lag**:
   - IRCC data: 1-2 month lag
   - JVWS data: Quarterly, 2-3 month lag
   - Landings data: 1 month lag
   - **Impact**: Recent months are estimates

2. **Geographic Granularity**:
   - Province-level only (no city/CMA breakdowns)
   - Territories often combined or excluded due to small sample sizes

3. **Occupation Mapping**:
   - NOC 2016 → NOC 2021 transition (May 2022)
   - IRCC Express Entry uses NOC, but JVWS uses NAICS
   - Not all newcomers work in their NOC-categorized occupation

4. **Undercount Biases**:
   - JVWS excludes:
     - Self-employed
     - Agricultural workers
     - Religious organizations
   - Landings exclude:
     - Undocumented workers
     - Intra-company transfers (some categories)

5. **Seasonality**:
   - Job vacancies peak in summer
   - Immigration flows peak in spring/summer
   - **Mitigation**: Use seasonally adjusted data when available

### Confidence Levels

| Metric | Data Quality | Confidence | Notes |
|--------|--------------|------------|-------|
| Processing Times | High | High | Official IRCC data |
| Inventory/Backlog | High | High | IRCC operational data |
| Landings | High | High | Administrative records |
| Job Vacancies | Medium | Medium | Survey-based (JVWS) |
| Shortage Ratio | Medium | Low-Medium | Derived, many assumptions |
| NOC-specific matches | Low | Low | Coarse mapping, no direct link |

### Recommendations for Use

**Suitable Uses**:
- High-level policy analysis
- Trend identification (direction, not precision)
- Provincial comparisons (relative, not absolute)
- Communication to non-technical audiences

**Not Suitable For**:
- Precise forecasting
- Individual-level decisions
- Legal/regulatory purposes
- Granular workforce planning (use detailed LMI)

---

## Data Refresh Schedule

### Automated Daily Updates

The scheduler runs at 2:00 AM daily (configurable):

1. **Check for new data** on source websites
2. **Fetch and parse** updated datasets
3. **Validate** data quality (range checks, nulls)
4. **Upsert** to database (update existing, insert new)
5. **Re-compute** derived metrics
6. **Log** results to `source_runs` table

### Manual Override

```bash
# Force full refresh
docker-compose exec backend python -m data_pipeline.orchestrator

# Refresh single source
docker-compose exec backend python -c "
from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester
IRCCProcessingTimesIngester().run()
"
```

---

## Production Implementation Checklist

To move from MVP to production with real data:

- [ ] **IRCC Processing Times**: Implement scraper or API client
- [ ] **IRCC Inventory**: Connect to Open Government CSV API
- [ ] **Landings Data**: Integrate Open Government dataset
- [ ] **JVWS Data**: Implement StatsCan WDS API client
- [ ] **NOC Mapping**: Add NOC ↔ NAICS concordance table
- [ ] **Error Handling**: Retry logic, dead letter queue for failed records
- [ ] **Rate Limiting**: Respectful scraping (delay, user agent)
- [ ] **Data Validation**: Schema validation (Pydantic), anomaly detection
- [ ] **Monitoring**: Alerting for ingestion failures
- [ ] **Backfill**: Historical data load (3-5 years)
- [ ] **Documentation**: API keys, access credentials (use secrets manager)

---

## References

### Official Data Sources

1. **IRCC Processing Times**: https://www.canada.ca/en/immigration-refugees-citizenship/services/application/check-processing-times.html
2. **Open Government Canada**: https://open.canada.ca/en/open-data
3. **Statistics Canada JVWS**: https://www23.statcan.gc.ca/imdb/p2SV.pl?Function=getSurvey&SDDS=5217
4. **StatsCan Web Data Service**: https://www.statcan.gc.ca/en/developers/wds
5. **NOC 2021**: https://noc.esdc.gc.ca/

### Methodological References

- Statistics Canada (2023). "Job Vacancy and Wage Survey: User Guide"
- IRCC (2022). "2022 Annual Report to Parliament on Immigration"
- Expert Panel on Immigration Levels (2023). Report to Minister

### Related Projects

- [Immigration Watch Canada](https://www.immigrationwatchcanada.org/) - advocacy
- [CIIP Labour Market Information](https://www.ciip-icpi.ca/) - settlement services
- [Conference Board of Canada](https://www.conferenceboard.ca/topics/immigration/) - economic analysis

---

**Last Updated**: 2024-11-17
**Document Version**: 1.0 (MVP)
