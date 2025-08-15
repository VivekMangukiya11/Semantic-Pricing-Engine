# Smart Semantic Pricing Engine API

A FastAPI-based pricing engine that uses semantic search to find and price materials based on natural language queries.

## 🚀 Quick Start with Docker

### Prerequisites
- Docker
- Docker Compose

### Deployment Steps

1. **Clone or download the project files**
   ```bash
   # Make sure you have all the project files in a directory
   ```

2. **Start the application**
   ```bash
   docker-compose up --build
   ```

3. **Wait for initialization**
   - The system will automatically:
     - Start PostgreSQL with pgvector extension
     - Initialize the database schema
     - Generate 1000+ sample materials with embeddings
     - Start the FastAPI server

4. **Access the API**
   - API Base URL: `http://localhost:8000`
   - Interactive Documentation: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/api/v1/health/live`

## 📋 API Endpoints

### Health Check
- `GET /api/v1/health/live` - Check if the service is running
- `GET /api/v1/health/ready` - Check if the service is ready to handle requests
- `GET /api/v1/health/` - Comprehensive system health check

### Materials
- `GET /api/v1/material/price` - Search materials by semantic similarity
- `GET /api/v1/material/{material_id}` - Get material details by ID
- `POST /api/v1/material/` - Create new material
- `PUT /api/v1/material/{material_id}` - Update material
- `DELETE /api/v1/material/{material_id}` - Delete material
- `GET /api/v1/material/region/{region}` - Get materials by region
- `GET /api/v1/material/vendor/{vendor}` - Get materials by vendor
- `GET /api/v1/material/stats/overview` - Get material statistics

### Quotes
- `POST /api/v1/generate-proposal/` - Create a new quote from transcript
- `GET /api/v1/generate-proposal/{quote_id}` - Get quote details
- `DELETE /api/v1/generate-proposal/{quote_id}` - Delete quote
- `GET /api/v1/generate-proposal/region/{region}` - Get quotes by region

### Feedback
- `POST /api/v1/feedback/` - Submit feedback for quotes
- `GET /api/v1/feedback/quote/{quote_id}` - Get feedback by quote
- `GET /api/v1/feedback/user-type/{user_type}` - Get feedback by user type
- `GET /api/v1/feedback/verdict/{verdict}` - Get feedback by verdict
- `GET /api/v1/feedback/analytics/overview` - Get feedback analytics
- `GET /api/v1/feedback/analytics/trends` - Get confidence trends

## 🔍 Example Usage

### Search for Materials
```bash
curl "http://localhost:8000/api/v1/material/price?query=waterproof%20tile%20adhesive&limit=3"
```

### Create a Quote
```bash
curl -X POST "http://localhost:8000/api/v1/generate-proposal/" \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "Need waterproof glue and 60x60cm matte white wall tiles for bathroom walls in Paris",
    "region": "Île-de-France"
  }'
```

### Submit Feedback
```bash
curl -X POST "http://localhost:8000/api/v1/feedback/" \
  -H "Content-Type: application/json" \
  -d '{
    "quote_id": "your-quote-id",
    "user_type": "contractor",
    "verdict": "accurate",
    "comment": "Excellent service and accurate pricing"
  }'
```

### Check Health
```bash
curl http://localhost:8000/api/v1/health/live
```

## 🛠️ Configuration

The application uses the following environment variables (already configured in docker-compose.yml):

- `DATABASE_URL`: PostgreSQL connection string
- `MODEL_NAME`: Sentence transformer model for embeddings
- `LOG_LEVEL`: Logging level (INFO, DEBUG, etc.)

## 📊 Sample Data

The system comes pre-loaded with 1000+ sample materials including:
- Construction materials (tiles, adhesives, sealants, cements, grouts)
- Different regions (Île-de-France, PACA, Belgium, Netherlands, Germany, Switzerland)
- Various vendors (Leroy Merlin, Castorama, Brico Depot, Weldom, Bauhaus, Hornbach)
- Price range: €0.50 - €58.48
- Semantic embeddings for intelligent search

## 🔧 Troubleshooting

### Check if services are running
```bash
docker-compose ps
```

### View logs
```bash
docker-compose logs app
```

### Restart the application
```bash
docker-compose restart app
```

### Reset everything (removes all data)
```bash
docker-compose down -v
docker-compose up --build
```

## 📈 Performance

- **Startup Time**: 2-3 minutes (first run), 30 seconds (subsequent runs)
- **Search Response**: < 500ms for material searches
- **Database**: PostgreSQL with pgvector extension
- **Embedding Model**: sentence-transformers/all-MiniLM-L6-v2
- **Sample Data**: 1000+ materials with embeddings

## 🔒 Security

- Input validation with Pydantic models
- SQL injection protection with SQLAlchemy
- CORS configured for web applications

## 📝 API Documentation

Once the application is running, visit `http://localhost:8000/docs` for interactive API documentation where you can:
- See all available endpoints
- Test API calls directly
- View request/response schemas
- Download OpenAPI specification

## 🚀 Production Deployment

For production deployment, consider:
- Using a reverse proxy (nginx)
- Setting up SSL/TLS certificates
- Configuring proper logging
- Setting up monitoring and alerting
- Using environment-specific configuration files
