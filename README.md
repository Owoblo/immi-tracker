# 🇨🇦 Immigration Tracker

An interactive data dashboard that analyzes the alignment between Canada's labour market needs and immigration flows. Built for [Build Canada](https://buildcanada.org) to provide evidence-based insights for immigration policy.

## Overview

The Immigration Tracker MVP aggregates public data from IRCC, Statistics Canada, and provincial sources to reveal misalignments between:
- **Labour demand** (job vacancies by occupation and province)
- **Immigration supply** (newcomer arrivals and processing capacity)
- **System capacity** (processing times and application backlogs)

### Key Features

- **Processing Times Monitor**: Track IRCC processing delays across programs
- **Backlog Trendlines**: Visualize application inventory and service standard breaches
- **Shortage Matrix**: Heatmap of vacancies vs newcomers by province and occupation
- **Province Rankings**: Composite scores showing labour demand intensity
- **CSV Export**: Download any view for further analysis
- **Automated Updates**: Daily data refresh with monitoring

## Quick Start

### Prerequisites

- Docker and Docker Compose
- 2GB RAM minimum
- Port 3000 (frontend), 8000 (backend), 5432 (database) available

### One-Command Setup

```bash
git clone https://github.com/buildcanada/immi-tracker.git
cd immi-tracker
docker-compose up
```

That's it! The application will:
1. Start PostgreSQL database
2. Run initial database migrations
3. Load sample data (first run takes ~2 minutes)
4. Start backend API server
5. Start frontend development server
6. Start scheduler for daily updates

**Access the dashboard**: http://localhost:3000
**API documentation**: http://localhost:8000/docs

## Architecture

```
immi-tracker/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── main.py      # API endpoints
│   │   ├── models.py    # Database models
│   │   ├── schemas.py   # Pydantic schemas
│   │   ├── config.py    # Configuration
│   │   ├── database.py  # DB connection
│   │   ├── scheduler.py # Cron scheduler
│   │   └── services/    # Business logic
│   ├── migrations/      # SQL migrations
│   └── tests/           # Unit & integration tests
├── data_pipeline/        # Data ingestion
│   ├── orchestrator.py  # Pipeline coordinator
│   ├── ircc_processing_times.py
│   ├── ircc_inventory.py
│   ├── landings_monthly.py
│   ├── job_vacancies.py
│   └── compute_metrics.py
├── frontend/             # React SPA
│   └── src/
│       ├── components/  # Visualization modules
│       ├── api.js       # API client
│       └── App.jsx      # Main app
└── docker-compose.yml   # Orchestration
```

## Data Sources

All data is sourced from **public, official datasets**:

### Immigration, Refugees and Citizenship Canada (IRCC)

- **Processing Times**: Monthly median and 90th percentile by program
- **Inventory Data**: Application backlog counts and service standard compliance
- **Landings Data**: Permanent and temporary resident arrivals by province

**Sources**:
- [IRCC Processing Times](https://www.canada.ca/en/immigration-refugees-citizenship/services/application/check-processing-times.html)
- [Open Government - IRCC Datasets](https://open.canada.ca/data/en/organization/immigration-refugees-and-citizenship-canada)

### Statistics Canada

- **Job Vacancy and Wage Survey (JVWS)**: Vacancies by province, NOC, and industry
- **Labour Force Survey (LFS)**: Employment by occupation and province
- **COPS Projections**: Long-term occupational demand forecasts

**Sources**:
- [Table 14-10-0325-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1410032501) (Job vacancies)
- [StatsCan Web Data Service API](https://www.statcan.gc.ca/en/developers)

### Provincial Data

- **PNP Allocations**: Provincial Nominee Program targets and issuances
- **Occupation Lists**: In-demand occupations by province

**Note**: For the MVP, sample data generators are provided. Production deployment requires connecting to actual data sources (see `METHODOLOGY.md`).

## API Endpoints

Full API documentation available at http://localhost:8000/docs

### Key Endpoints

```
GET /api/status                    # System status and last update
GET /api/ircc/processing-times     # Processing time data
GET /api/ircc/backlog              # Application inventory
GET /api/shortage-matrix           # Vacancy vs newcomer matrix
GET /api/province-rankings         # Province rankings by need
GET /api/province-summary          # Detailed province summary
GET /api/export                    # CSV export
GET /api/metadata/provinces        # Province list
GET /api/metadata/noc-groups       # NOC occupation groups
```

### Example Queries

```bash
# Get work permit processing times for 2024
curl "http://localhost:8000/api/ircc/processing-times?program=work_permit&from=2024-01-01&to=2024-12-31"

# Get shortage matrix for September 2024
curl "http://localhost:8000/api/shortage-matrix?month=2024-09"

# Export Ontario province summary as CSV
curl "http://localhost:8000/api/export?view=province-summary&province=ON&month=2024-09&format=csv" > ontario_summary.csv
```

## Database Schema

The system uses PostgreSQL with normalized time-series tables:

### Core Tables

- `ircc_processing_times`: Processing time metrics by program
- `ircc_inventory_monthly`: Application backlog counts
- `landings_monthly`: Newcomer arrivals by type and province
- `job_vacancies`: Labour market vacancy data
- `derived_metrics`: Pre-computed shortage ratios and indices
- `source_runs`: Ingestion run logging

### Derived Metrics

Computed daily by the `compute_metrics` pipeline:

- **Shortage Ratio**: `vacancies_count / max(1, immigrants_landed_count)`
- **Processing Delay Index**: `median_processing_days / service_standard_days`
- **Vacancy Growth Rate**: `((current - previous_year) / previous_year) * 100`
- **Province Need Score**: Weighted composite of vacancy rate (50%), shortage ratio (30%), and growth (20%)

See `backend/migrations/init.sql` for full schema.

## Development

### Running Tests

```bash
# Backend tests
cd backend
pip install pytest
pytest tests/ -v

# API integration tests
pytest tests/test_api.py -v

# Ingestion pipeline tests
pytest tests/test_ingestion.py -v
```

### Manual Data Ingestion

```bash
# Run all pipelines manually
docker-compose exec backend python -m data_pipeline.orchestrator

# Run specific ingester
docker-compose exec backend python -c "from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester; IRCCProcessingTimesIngester().run()"
```

### Database Access

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U immiuser -d immitracker

# View recent processing times
SELECT program, source_date, median_processing_days
FROM ircc_processing_times
ORDER BY source_date DESC
LIMIT 10;

# Top shortage provinces
SELECT province, shortage_ratio, vacancies_count, immigrants_landed_count
FROM derived_metrics
WHERE year_month = '2024-09' AND province IS NOT NULL
ORDER BY shortage_ratio DESC
LIMIT 10;
```

## Deployment

### Production Checklist

1. **Replace sample data generators** with actual API calls
   - Update `data_pipeline/*_ingester.py` files
   - Implement proper error handling and rate limiting

2. **Set environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit .env with production values
   ```

3. **Configure scheduler**
   - Adjust `UPDATE_SCHEDULE_CRON` in `.env`
   - Default: `0 2 * * *` (daily at 2 AM)

4. **Security hardening**
   - Use strong database passwords
   - Enable HTTPS
   - Configure CORS origins
   - Set up monitoring and alerting

5. **Deploy to cloud**
   ```bash
   # Example: Deploy to single VM
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

### Scaling Considerations

For MVP, system runs on 1 vCPU / 2GB RAM. For production:

- Add database connection pooling
- Implement caching (Redis) for frequent queries
- Use read replicas for analytics queries
- Consider serverless functions for ingestion pipelines

## Known Limitations

### MVP Scope

- **Sample Data**: Uses mock data generators instead of live API connections
- **NOC Mapping**: Simplified occupation-to-NOC mapping (needs enhancement)
- **Historical Data**: Limited to last 24 months
- **Provincial PNP**: Incomplete provincial nominee data

### Future Enhancements

1. **Real-time data connectors** for IRCC and StatsCan APIs
2. **Machine learning** for shortage prediction
3. **PDF report generation** for policy briefs
4. **Twitter bot** for automated insights
5. **Comparison with peer countries** (US, Australia, UK)
6. **Industry-specific dashboards** (tech, healthcare, trades)

## Troubleshooting

### Database Connection Issues

```bash
# Check if database is ready
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up
```

### Frontend Not Loading

```bash
# Check backend API
curl http://localhost:8000/health

# Rebuild frontend
docker-compose build frontend
docker-compose up frontend
```

### Data Not Appearing

```bash
# Check scheduler logs
docker-compose logs scheduler

# Manually trigger data load
docker-compose exec backend python -m data_pipeline.orchestrator
```

## Contributing

This is an open-source project. Contributions welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file

## Contact

Built by [Build Canada](https://buildcanada.org)

- **Issues**: [GitHub Issues](https://github.com/buildcanada/immi-tracker/issues)
- **Questions**: info@buildcanada.org
- **Twitter**: [@BuildCanada](https://twitter.com/buildcanada)

## Acknowledgments

Data sources:
- Immigration, Refugees and Citizenship Canada (IRCC)
- Statistics Canada
- Provincial immigration ministries

Inspired by the need for evidence-based immigration policy reform.

---

**Note**: This is an MVP demonstrating the concept. For production use with real data, additional API integrations and error handling are required. See `METHODOLOGY.md` for detailed implementation guidance.
