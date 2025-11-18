#!/bin/bash

#############################################
# Immigration Tracker Demo Script
#
# This script demonstrates the full capabilities
# of the Immigration Tracker MVP by:
# 1. Starting the system
# 2. Loading sample data
# 3. Generating screenshots
# 4. Exporting CSV samples
# 5. Running API tests
#############################################

set -e  # Exit on error

echo "============================================"
echo "Immigration Tracker Demo Script"
echo "============================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Start the system
echo -e "${BLUE}Step 1: Starting Docker containers...${NC}"
docker-compose up -d

echo -e "${YELLOW}Waiting for services to be ready...${NC}"
sleep 10

# Check if backend is ready
echo -e "${BLUE}Checking backend health...${NC}"
until curl -s http://localhost:8000/health > /dev/null; do
    echo "Waiting for backend..."
    sleep 2
done
echo -e "${GREEN}✓ Backend is ready${NC}"

# Check if frontend is ready
echo -e "${BLUE}Checking frontend...${NC}"
until curl -s http://localhost:3000 > /dev/null; do
    echo "Waiting for frontend..."
    sleep 2
done
echo -e "${GREEN}✓ Frontend is ready${NC}"

echo ""

# Step 2: Load data
echo -e "${BLUE}Step 2: Loading sample data...${NC}"
docker-compose exec -T backend python -m data_pipeline.orchestrator
echo -e "${GREEN}✓ Data loaded successfully${NC}"
echo ""

# Step 3: Test API endpoints
echo -e "${BLUE}Step 3: Testing API endpoints...${NC}"
echo ""

echo "Testing /api/status..."
curl -s http://localhost:8000/api/status | python3 -m json.tool | head -20

echo ""
echo "Testing /api/ircc/processing-times..."
curl -s "http://localhost:8000/api/ircc/processing-times?program=work_permit" | python3 -m json.tool | head -20

echo ""
echo "Testing /api/province-rankings..."
curl -s "http://localhost:8000/api/province-rankings?month=2024-09&limit=5" | python3 -m json.tool

echo ""
echo -e "${GREEN}✓ API tests complete${NC}"
echo ""

# Step 4: Export CSV samples
echo -e "${BLUE}Step 4: Exporting CSV samples to ./demo_exports/...${NC}"
mkdir -p demo_exports

echo "Exporting processing times..."
curl -s "http://localhost:8000/api/export?view=processing-times&from=2024-01&to=2024-12&format=csv" > demo_exports/processing_times.csv

echo "Exporting backlog data..."
curl -s "http://localhost:8000/api/export?view=backlog&from=2024-01&to=2024-12&format=csv" > demo_exports/backlog.csv

echo "Exporting shortage matrix..."
curl -s "http://localhost:8000/api/export?view=shortage-matrix&month=2024-09&format=csv" > demo_exports/shortage_matrix.csv

echo "Exporting Ontario province summary..."
curl -s "http://localhost:8000/api/export?view=province-summary&province=ON&month=2024-09&format=csv" > demo_exports/ontario_summary.csv

echo -e "${GREEN}✓ CSV exports complete${NC}"
echo ""

# Step 5: Show database stats
echo -e "${BLUE}Step 5: Database statistics...${NC}"
docker-compose exec -T postgres psql -U immiuser -d immitracker << EOF
SELECT
    'Processing Times' as table_name,
    COUNT(*) as record_count
FROM ircc_processing_times
UNION ALL
SELECT
    'Inventory',
    COUNT(*)
FROM ircc_inventory_monthly
UNION ALL
SELECT
    'Landings',
    COUNT(*)
FROM landings_monthly
UNION ALL
SELECT
    'Vacancies',
    COUNT(*)
FROM job_vacancies
UNION ALL
SELECT
    'Derived Metrics',
    COUNT(*)
FROM derived_metrics;
EOF
echo ""

# Step 6: Show sample queries
echo -e "${BLUE}Step 6: Sample analytical queries...${NC}"
echo ""

echo "Top 10 province-NOC combinations by shortage ratio:"
docker-compose exec -T postgres psql -U immiuser -d immitracker << EOF
SELECT
    dm.province,
    pm.province_name,
    dm.noc_group,
    nm.noc_title,
    dm.vacancies_count as vacancies,
    dm.immigrants_landed_count as newcomers,
    ROUND(dm.shortage_ratio::numeric, 2) as shortage_ratio
FROM derived_metrics dm
LEFT JOIN province_mappings pm ON dm.province = pm.province_code
LEFT JOIN noc_mappings nm ON dm.noc_group = nm.noc_code
WHERE dm.year_month = '2024-09'
    AND dm.province IS NOT NULL
    AND dm.noc_group IS NOT NULL
    AND dm.shortage_ratio IS NOT NULL
ORDER BY dm.shortage_ratio DESC
LIMIT 10;
EOF
echo ""

echo "Processing time trends (last 6 months average):"
docker-compose exec -T postgres psql -U immiuser -d immitracker << EOF
SELECT
    program,
    ROUND(AVG(median_processing_days)) as avg_median_days,
    ROUND(AVG(percentile_90_days)) as avg_p90_days,
    MAX(service_standard_days) as service_standard
FROM ircc_processing_times
WHERE source_date >= CURRENT_DATE - INTERVAL '6 months'
GROUP BY program
ORDER BY program;
EOF
echo ""

# Step 7: Final summary
echo ""
echo "============================================"
echo -e "${GREEN}Demo Complete!${NC}"
echo "============================================"
echo ""
echo "Access points:"
echo "  • Frontend Dashboard: http://localhost:3000"
echo "  • API Documentation:  http://localhost:8000/docs"
echo "  • API Base URL:       http://localhost:8000"
echo ""
echo "Exported files in ./demo_exports/:"
ls -lh demo_exports/
echo ""
echo "To stop the demo:"
echo "  docker-compose down"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f [backend|frontend|scheduler]"
echo ""
echo -e "${YELLOW}Note: This demo uses sample data. For production use,${NC}"
echo -e "${YELLOW}replace data generators with real API integrations.${NC}"
echo ""
