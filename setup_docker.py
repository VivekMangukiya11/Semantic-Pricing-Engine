#!/usr/bin/env python3
"""
Docker Setup Script for Smart Semantic Pricing Engine

This script runs non-interactively in Docker to:
1. Initialize the database with pgvector extension
2. Create all tables
3. Generate sample data
4. Verify the setup
"""

import sys
import os
import time
from sqlalchemy import text

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from app.database import init_db, engine, SessionLocal
from app.models import Material, Quote, QuoteTask, QuoteMaterial, Feedback, SystemMetrics
from scripts.generate_sample_data import generate_materials, insert_materials_to_db

def check_database_connection():
    """Check if database is accessible"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def check_pgvector_extension():
    """Check if pgvector extension is available"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
            if result.fetchone():
                print("✅ pgvector extension is available")
                return True
            else:
                print("❌ pgvector extension not found")
                return False
    except Exception as e:
        print(f"❌ Error checking pgvector: {e}")
        return False

def create_tables():
    """Create all database tables"""
    try:
        print("Creating database tables...")
        init_db()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def verify_tables():
    """Verify that all tables exist"""
    try:
        with engine.connect() as conn:
            tables = ['materials', 'quotes', 'quote_tasks', 'quote_materials', 'feedback', 'system_metrics']
            for table in tables:
                result = conn.execute(text(f"SELECT 1 FROM information_schema.tables WHERE table_name = '{table}'"))
                if result.fetchone():
                    print(f"✅ Table '{table}' exists")
                else:
                    print(f"❌ Table '{table}' missing")
                    return False
        return True
    except Exception as e:
        print(f"❌ Error verifying tables: {e}")
        return False

def generate_sample_data(count=1000):
    """Generate and insert sample data"""
    try:
        print(f"Generating {count} sample materials...")
        materials = generate_materials(count)
        
        print("Inserting materials into database...")
        insert_materials_to_db(materials)
        
        print(f"✅ Successfully generated and inserted {count} materials")
        return True
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return False

def verify_sample_data():
    """Verify that sample data was inserted correctly"""
    try:
        db = SessionLocal()
        material_count = db.query(Material).count()
        print(f"✅ Database contains {material_count} materials")
        
        # Check regions
        regions = db.query(Material.region).distinct().all()
        print(f"✅ Materials available in {len(regions)} regions: {[r[0] for r in regions]}")
        
        # Check vendors
        vendors = db.query(Material.vendor).distinct().filter(Material.vendor.isnot(None)).all()
        print(f"✅ Materials from {len(vendors)} vendors: {[v[0] for v in vendors]}")
        
        # Check price range
        min_price = db.query(Material.unit_price).order_by(Material.unit_price).first()[0]
        max_price = db.query(Material.unit_price).order_by(Material.unit_price.desc()).first()[0]
        print(f"✅ Price range: €{min_price:.2f} - €{max_price:.2f}")
        
        db.close()
        return True
    except Exception as e:
        print(f"❌ Error verifying sample data: {e}")
        return False

def test_embedding_functionality():
    """Test that embeddings are working correctly"""
    try:
        from app.embedding_service import embedding_service
        from app.material_service import material_service
        
        print("Testing embedding functionality...")
        
        # Test query
        test_query = "waterproof tile adhesive"
        results, query_time, confidence_dist = material_service.search_materials_semantic(
            db=SessionLocal(),
            query=test_query,
            limit=3
        )
        
        if results:
            print(f"✅ Semantic search working - found {len(results)} results in {query_time:.2f}ms")
            print(f"   Best match: {results[0].material_name} (confidence: {results[0].confidence_tier})")
            return True
        else:
            print("❌ No search results found")
            return False
            
    except Exception as e:
        print(f"❌ Error testing embeddings: {e}")
        return False

def main():
    """Main setup function for Docker"""
    print("Smart Semantic Pricing Engine - Docker Setup")
    print("=" * 50)
    
    # Step 1: Check database connection
    print("\n1. Checking database connection...")
    if not check_database_connection():
        print("Please ensure PostgreSQL is running and accessible")
        return False
    
    # Step 2: Check pgvector extension
    print("\n2. Checking pgvector extension...")
    if not check_pgvector_extension():
        print("Please ensure pgvector extension is installed in PostgreSQL")
        return False
    
    # Step 3: Create tables
    print("\n3. Creating database tables...")
    if not create_tables():
        return False
    
    # Step 4: Verify tables
    print("\n4. Verifying tables...")
    if not verify_tables():
        return False
    
    # Step 5: Generate sample data (non-interactive)
    print("\n5. Generating sample data...")
    sample_count = 1000  # Fixed value for Docker
    if not generate_sample_data(sample_count):
        return False
    
    # Step 6: Verify sample data
    print("\n6. Verifying sample data...")
    if not verify_sample_data():
        return False
    
    # Step 7: Test embedding functionality
    print("\n7. Testing embedding functionality...")
    if not test_embedding_functionality():
        return False
    
    print("\n" + "=" * 50)
    print("✅ DOCKER SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 50)
    print(f"Generated {sample_count} materials with embeddings")
    print("API server will start automatically...")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
