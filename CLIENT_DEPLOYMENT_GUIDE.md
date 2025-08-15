# 🚀 Client Deployment Guide - Smart Semantic Pricing Engine

## Quick Start (2 minutes)

### For Windows Users:
**Option 1: Batch File (Recommended)**
1. Double-click `deploy.bat`
2. Wait for the application to start (2-3 minutes)
3. Open `http://localhost:8000/docs` in your browser

**Option 2: PowerShell Script**
1. Right-click `deploy.ps1` and select "Run with PowerShell"
2. Wait for the application to start (2-3 minutes)
3. Open `http://localhost:8000/docs` in your browser

### For Linux/Mac Users:
1. Open terminal in the project folder
2. Run: `./deploy.sh`
3. Wait for the application to start (2-3 minutes)
4. Open `http://localhost:8000/docs` in your browser

## What's Included

✅ **Complete API System** - All endpoints ready to use
✅ **Automatic Database Setup** - PostgreSQL with pgvector extension
✅ **Sample Data** - 1000+ materials with embeddings
✅ **Health Checks** - Monitor system status
✅ **Interactive Documentation** - Test API directly in browser

## API Endpoints Available

### Health & Status
- `GET /api/v1/health/live` - Check if service is running
- `GET /api/v1/health/ready` - Check if service is ready
- `GET /api/v1/health/` - Comprehensive system health check

### Materials
- `GET /api/v1/material/price?query=waterproof tile adhesive` - Search materials
- `GET /api/v1/material/{id}` - Get material details
- `POST /api/v1/material/` - Create new material
- `PUT /api/v1/material/{id}` - Update material
- `DELETE /api/v1/material/{id}` - Delete material
- `GET /api/v1/material/region/{region}` - Get materials by region
- `GET /api/v1/material/vendor/{vendor}` - Get materials by vendor
- `GET /api/v1/material/stats/overview` - Get material statistics

### Quotes
- `POST /api/v1/generate-proposal/` - Create new quote from transcript
- `GET /api/v1/generate-proposal/{id}` - Get quote details
- `DELETE /api/v1/generate-proposal/{id}` - Delete quote
- `GET /api/v1/generate-proposal/region/{region}` - Get quotes by region

### Feedback
- `POST /api/v1/feedback/` - Submit feedback
- `GET /api/v1/feedback/quote/{quote_id}` - Get feedback by quote
- `GET /api/v1/feedback/user-type/{user_type}` - Get feedback by user type
- `GET /api/v1/feedback/verdict/{verdict}` - Get feedback by verdict
- `GET /api/v1/feedback/analytics/overview` - Get feedback analytics
- `GET /api/v1/feedback/analytics/trends` - Get confidence trends

## Testing Your API

### Option 1: Interactive Documentation
1. Go to `http://localhost:8000/docs`
2. Click on any endpoint
3. Click "Try it out"
4. Enter parameters and click "Execute"

### Option 2: Command Line
```bash
# Test health
curl http://localhost:8000/api/v1/health/live

# Search materials
curl "http://localhost:8000/api/v1/material/price?query=waterproof%20tile%20adhesive&limit=3"

# Create a quote
curl -X POST "http://localhost:8000/api/v1/generate-proposal/" \
  -H "Content-Type: application/json" \
  -d '{"transcript":"Need waterproof glue and 60x60cm matte white wall tiles for bathroom walls in Paris","region":"Île-de-France"}'

# Submit feedback
curl -X POST "http://localhost:8000/api/v1/feedback/" \
  -H "Content-Type: application/json" \
  -d '{"quote_id":"your-quote-id","user_type":"contractor","verdict":"accurate","comment":"Excellent service"}'
```

### Option 3: Python Test Script
```bash
python test_endpoints.py
```

## Troubleshooting

### Application won't start
```bash
# Check logs
docker-compose logs app

# Restart everything
docker-compose down
docker-compose up --build
```

### Database issues
```bash
# Reset everything (removes all data)
docker-compose down -v
docker-compose up --build
```

### Port already in use
```bash
# Stop existing containers
docker-compose down

# Check what's using port 8000
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac
```

### Windows Batch File Issues
If `deploy.bat` doesn't work:
1. Try running `deploy.ps1` instead (PowerShell script)
2. Or run manually: `docker-compose up --build -d`

## Performance Expectations

- **Startup Time**: 2-3 minutes (first run), 30 seconds (subsequent runs)
- **Search Response**: < 500ms for material searches
- **API Response**: < 1000ms for all endpoints
- **Memory Usage**: ~2GB RAM total
- **Storage**: ~1GB disk space

## Sample Data Included

The system comes with 1000+ sample materials:
- Construction materials (tiles, adhesives, sealants, cements, grouts)
- Multiple regions (Île-de-France, PACA, Belgium, Netherlands, Germany, Switzerland)
- Various vendors (Leroy Merlin, Castorama, Brico Depot, Weldom, Bauhaus, Hornbach)
- Price range: €0.50 - €58.48
- Semantic embeddings for intelligent search

## Security Notes

- No authentication required for testing
- All input is validated
- SQL injection protection enabled
- CORS configured for web applications

## Support

If you encounter issues:
1. Check the logs: `docker-compose logs app`
2. Restart the application: `docker-compose restart app`
3. Reset everything: `docker-compose down -v && docker-compose up --build`

## Files Included

- `docker-compose.yml` - Main deployment configuration
- `Dockerfile` - Application container definition
- `start.sh` - Startup script (Linux/Mac)
- `deploy.sh` - Deployment script (Linux/Mac)
- `deploy.bat` - Deployment script (Windows)
- `deploy.ps1` - PowerShell deployment script (Windows)
- `test_endpoints.py` - API testing script
- `README.md` - Detailed documentation
- `requirements.txt` - Python dependencies

## Next Steps

1. **Test all endpoints** using the interactive documentation
2. **Integrate with your application** using the API endpoints
3. **Customize the data** by modifying the sample data generation
4. **Scale for production** by adding authentication and monitoring

---

**Ready to use!** 🎉
