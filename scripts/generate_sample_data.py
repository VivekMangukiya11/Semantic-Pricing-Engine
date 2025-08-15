#!/usr/bin/env python3
"""
Sample Data Generator for Smart Semantic Pricing Engine

This script generates realistic construction material data for testing and development.
It creates materials with proper embeddings, regional pricing, and vendor information.
"""

import sys
import os
import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal, init_db
from app.models import Material
from app.embedding_service import embedding_service

# Sample data configuration
REGIONS = ["Île-de-France", "PACA", "Belgium", "Netherlands", "Germany", "Switzerland"]
VENDORS = ["Leroy Merlin", "Castorama", "Brico Depot", "Weldom", "Bauhaus", "Hornbach"]
MATERIAL_TYPES = {
    "tiles": {
        "sizes": ["30x30cm", "60x60cm", "20x20cm", "15x15cm"],
        "finishes": ["matte", "polished", "textured", "glossy"],
        "colors": ["white", "beige", "gray", "black", "brown", "blue"],
        "applications": ["wall", "floor", "bathroom", "kitchen"],
        "units": ["€/m²"],
        "price_range": (15.0, 45.0)
    },
    "adhesives": {
        "types": ["tile adhesive", "waterproof adhesive", "flexible adhesive", "rapid adhesive"],
        "applications": ["tile", "stone", "ceramic", "porcelain"],
        "units": ["€/kg", "€/liter"],
        "price_range": (2.0, 8.0)
    },
    "cements": {
        "types": ["portland cement", "white cement", "rapid cement", "waterproof cement"],
        "applications": ["construction", "outdoor", "foundation", "repair"],
        "units": ["€/kg", "€/bag"],
        "price_range": (0.5, 3.0)
    },
    "grouts": {
        "types": ["cement grout", "epoxy grout", "flexible grout", "colored grout"],
        "colors": ["white", "gray", "beige", "black"],
        "units": ["€/kg"],
        "price_range": (3.0, 12.0)
    },
    "sealants": {
        "types": ["silicone sealant", "acrylic sealant", "polyurethane sealant"],
        "colors": ["transparent", "white", "black", "gray"],
        "units": ["€/tube", "€/liter"],
        "price_range": (5.0, 25.0)
    }
}


def generate_material_name(material_type: str, subtype: str, attributes: List[str]) -> str:
    """Generate a realistic material name"""
    brand = random.choice(["HydroFix", "TilePro", "CementMax", "SealMaster", "GroutPlus"])
    
    if material_type == "tiles":
        size = attributes[0] if attributes else "60x60cm"
        finish = attributes[1] if len(attributes) > 1 else "matte"
        color = attributes[2] if len(attributes) > 2 else "white"
        return f"{brand} {finish.title()} {color.title()} Tile {size}"
    
    elif material_type == "adhesives":
        adhesive_type = attributes[0] if attributes else "tile adhesive"
        return f"{brand} {adhesive_type.title()}"
    
    elif material_type == "cements":
        cement_type = attributes[0] if attributes else "portland cement"
        return f"{brand} {cement_type.title()}"
    
    elif material_type == "grouts":
        grout_type = attributes[0] if attributes else "cement grout"
        color = attributes[1] if len(attributes) > 1 else "white"
        return f"{brand} {color.title()} {grout_type.title()}"
    
    elif material_type == "sealants":
        sealant_type = attributes[0] if attributes else "silicone sealant"
        color = attributes[1] if len(attributes) > 1 else "transparent"
        return f"{brand} {color.title()} {sealant_type.title()}"
    
    return f"{brand} {subtype.title()}"


def generate_description(material_type: str, subtype: str, attributes: List[str]) -> str:
    """Generate a realistic material description"""
    if material_type == "tiles":
        size = attributes[0] if attributes else "60x60cm"
        finish = attributes[1] if len(attributes) > 1 else "matte"
        color = attributes[2] if len(attributes) > 2 else "white"
        application = attributes[3] if len(attributes) > 3 else "wall"
        return f"{size} {finish} ceramic {color} tile for {application} installation, high quality finish"
    
    elif material_type == "adhesives":
        adhesive_type = attributes[0] if attributes else "tile adhesive"
        application = "tile" if "tile" in adhesive_type else "general"
        waterproof = "waterproof " if "waterproof" in adhesive_type else ""
        return f"{waterproof}{adhesive_type} for {application} bonding, high strength formula"
    
    elif material_type == "cements":
        cement_type = attributes[0] if attributes else "portland cement"
        application = "construction" if "portland" in cement_type else "specialized"
        return f"{cement_type} for {application} applications, durable and reliable"
    
    elif material_type == "grouts":
        grout_type = attributes[0] if attributes else "cement grout"
        color = attributes[1] if len(attributes) > 1 else "white"
        return f"{color} {grout_type} for tile joints, stain resistant and durable"
    
    elif material_type == "sealants":
        sealant_type = attributes[0] if attributes else "silicone sealant"
        color = attributes[1] if len(attributes) > 1 else "transparent"
        return f"{color} {sealant_type} for waterproofing and sealing applications"
    
    return f"High quality {subtype} for construction applications"


def generate_price(material_type: str, region: str) -> float:
    """Generate realistic pricing based on material type and region"""
    base_range = MATERIAL_TYPES[material_type]["price_range"]
    base_price = random.uniform(base_range[0], base_range[1])
    
    # Regional price adjustments
    regional_multipliers = {
        "Île-de-France": 1.2,  # Paris region - higher prices
        "PACA": 1.1,           # South of France - slightly higher
        "Belgium": 1.0,        # Standard pricing
        "Netherlands": 1.15,   # Slightly higher
        "Germany": 1.05,       # Slightly higher
        "Switzerland": 1.3     # Much higher
    }
    
    multiplier = regional_multipliers.get(region, 1.0)
    return round(base_price * multiplier, 2)


def generate_source_url(vendor: str, material_name: str) -> str:
    """Generate a realistic source URL"""
    vendor_domains = {
        "Leroy Merlin": "leroymerlin.fr",
        "Castorama": "castorama.fr",
        "Brico Depot": "bricodepot.fr",
        "Weldom": "weldom.fr",
        "Bauhaus": "bauhaus.de",
        "Hornbach": "hornbach.de"
    }
    
    domain = vendor_domains.get(vendor, "example.com")
    product_id = random.randint(100000, 999999)
    return f"https://www.{domain}/produit/{material_name.lower().replace(' ', '-')}-{product_id}"


def generate_materials(count: int = 1000) -> List[Dict[str, Any]]:
    """Generate a list of material dictionaries"""
    materials = []
    
    for i in range(count):
        # Select material type
        material_type = random.choice(list(MATERIAL_TYPES.keys()))
        type_config = MATERIAL_TYPES[material_type]
        
        # Generate attributes based on type
        attributes = []
        if material_type == "tiles":
            attributes = [
                random.choice(type_config["sizes"]),
                random.choice(type_config["finishes"]),
                random.choice(type_config["colors"]),
                random.choice(type_config["applications"])
            ]
        elif material_type == "adhesives":
            attributes = [random.choice(type_config["types"])]
        elif material_type == "cements":
            attributes = [random.choice(type_config["types"])]
        elif material_type == "grouts":
            attributes = [
                random.choice(type_config["types"]),
                random.choice(type_config["colors"])
            ]
        elif material_type == "sealants":
            attributes = [
                random.choice(type_config["types"]),
                random.choice(type_config["colors"])
            ]
        
        # Generate material data
        region = random.choice(REGIONS)
        vendor = random.choice(VENDORS)
        unit = random.choice(type_config["units"])
        
        material_name = generate_material_name(material_type, material_type, attributes)
        description = generate_description(material_type, material_type, attributes)
        unit_price = generate_price(material_type, region)
        source = generate_source_url(vendor, material_name)
        
        # Generate embedding
        material_text = f"{material_name} {description}"
        embedding = embedding_service.encode_text(material_text)
        embedding_str = ','.join(map(str, embedding))
        
        material = {
            "material_name": material_name,
            "description": description,
            "unit_price": unit_price,
            "unit": unit,
            "region": region,
            "vendor": vendor,
            "vat_rate": random.choice([0.10, 0.20]),  # 10% or 20% VAT
            "quality_score": random.randint(1, 5),
            "source": source,
            "embedding": embedding_str,
            "updated_at": datetime.utcnow() - timedelta(days=random.randint(0, 30))
        }
        
        materials.append(material)
    
    return materials


def insert_materials_to_db(materials: List[Dict[str, Any]]):
    """Insert materials into the database"""
    db = SessionLocal()
    try:
        print(f"Inserting {len(materials)} materials into database...")
        
        for i, material_data in enumerate(materials):
            if i % 100 == 0:
                print(f"Progress: {i}/{len(materials)} materials processed")
            
            material = Material(**material_data)
            db.add(material)
        
        db.commit()
        print(f"Successfully inserted {len(materials)} materials")
        
    except Exception as e:
        db.rollback()
        print(f"Error inserting materials: {e}")
        raise
    finally:
        db.close()


def main():
    """Main function to generate and insert sample data"""
    print("Smart Semantic Pricing Engine - Sample Data Generator")
    print("=" * 50)
    
    # Initialize database
    print("Initializing database...")
    init_db()
    
    # Generate materials
    count = int(input("Enter number of materials to generate (default 1000): ") or "1000")
    print(f"Generating {count} materials...")
    
    materials = generate_materials(count)
    
    # Insert into database
    insert_materials_to_db(materials)
    
    print("Sample data generation completed successfully!")
    print(f"Generated {count} materials across {len(REGIONS)} regions")
    print(f"Material types: {list(MATERIAL_TYPES.keys())}")
    print(f"Vendors: {VENDORS}")


if __name__ == "__main__":
    main()
