# Quick Start Guide

Get the Immigration Tracker running in under 5 minutes.

## Prerequisites

- **Docker Desktop** installed and running ([Get Docker](https://www.docker.com/products/docker-desktop))
- **2GB RAM** available
- **Ports available**: 3000, 8000, 5432

## Installation Steps

### 1. Clone or Navigate to Project

```bash
cd /Users/admin/immi-tracker
```

### 2. Start the Application

```bash
docker-compose up -d
```

This command will:
- ✓ Start PostgreSQL database
- ✓ Initialize database schema
- ✓ Start FastAPI backend server
- ✓ Start React frontend server
- ✓ Start data scheduler
- ✓ Load initial sample data (~2 minutes first time)

### 3. Wait for Services

```bash
# Check if services are ready
docker-compose logs -f backend
```

Look for: `Application startup complete`

### 4. Access the Dashboard

Open your browser to:
- **Dashboard**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

## First Steps

### Explore the Dashboard

The dashboard has 4 main visualizations:

1. **Processing Times Monitor** - See how long IRCC takes to process applications
2. **Backlog Trendlines** - View application inventory over time
3. **Shortage Matrix** - Heatmap of labour shortages by province and occupation
4. **Province Rankings** - Which provinces have the highest labour demand

### Use the Filters

At the top of the dashboard:
- Change the **month** to see different time periods
- Select different **provinces** to focus on specific regions
- Switch between **programs** (work permits, Express Entry, etc.)

### Export Data

Click "Export CSV" on any module to download the data for further analysis.

## Common Commands

### View Logs

```bash
# All services
docker-compose logs -f

# Just backend
docker-compose logs -f backend

# Just frontend
docker-compose logs -f frontend
```

### Stop the Application

```bash
docker-compose down
```

### Restart from Scratch

```bash
docker-compose down -v  # Remove volumes
docker-compose up -d    # Restart
```

### Run Demo Script

```bash
./demo.sh
```

This will:
- Test all API endpoints
- Export sample CSVs to `./demo_exports/`
- Show database statistics
- Run sample analytical queries

### Manual Data Refresh

```bash
docker-compose exec backend python -m data_pipeline.orchestrator
```

## API Usage Examples

### Get Processing Times

```bash
curl "http://localhost:8000/api/ircc/processing-times?program=work_permit"
```

### Get Province Rankings

```bash
curl "http://localhost:8000/api/province-rankings?month=2024-09&limit=5"
```

### Export to CSV

```bash
curl "http://localhost:8000/api/export?view=shortage-matrix&month=2024-09&format=csv" > shortage.csv
```

### Get System Status

```bash
curl "http://localhost:8000/api/status"
```

## Database Access

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U immiuser -d immitracker

# Example query
SELECT province, noc_group, shortage_ratio
FROM derived_metrics
WHERE year_month = '2024-09'
ORDER BY shortage_ratio DESC
LIMIT 10;
```

## Troubleshooting

### Frontend Shows "Error Loading Data"

**Solution**: Backend may not be ready. Wait 30 seconds and refresh.

```bash
# Check backend health
curl http://localhost:8000/health
```

### "Port 3000 already in use"

**Solution**: Another app is using port 3000.

```bash
# Option 1: Stop the other app
# Option 2: Change port in docker-compose.yml
#   frontend:
#     ports:
#       - "3001:3000"  # Use 3001 instead
```

### Database Connection Errors

**Solution**: PostgreSQL may not be ready.

```bash
# Check database logs
docker-compose logs postgres

# Restart services
docker-compose restart
```

### No Data Showing

**Solution**: Data ingestion may have failed.

```bash
# Check scheduler logs
docker-compose logs scheduler

# Manually trigger data load
docker-compose exec backend python -m data_pipeline.orchestrator

# Verify data exists
docker-compose exec postgres psql -U immiuser -d immitracker -c "SELECT COUNT(*) FROM job_vacancies;"
```

## Next Steps

1. **Explore the Data**: Try different filters and date ranges
2. **Export CSVs**: Download data for your own analysis
3. **Read the Docs**: Check `README.md` for full documentation
4. **Review Methodology**: See `METHODOLOGY.md` for data sources and metrics
5. **Contribute**: See `CONTRIBUTING.md` for how to help improve the project

## Need Help?

- **Issues**: [GitHub Issues](https://github.com/buildcanada/immi-tracker/issues)
- **Email**: info@buildcanada.org
- **Documentation**: See `README.md` for comprehensive guide

## Using the Makefile (Optional)

For convenience, use make commands:

```bash
make up        # Start services
make down      # Stop services
make logs      # View logs
make test      # Run tests
make demo      # Run demo script
make db        # Connect to database
make ingest    # Trigger data load
make help      # Show all commands
```

---

**Congratulations!** 🎉 You now have a working immigration data analytics platform.

Start exploring Canadian immigration and labour market data!
