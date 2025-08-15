import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Dict, Any
import time
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self):
        self.model = None
        self.model_name = settings.model_name
        self._load_model()
    
    def _load_model(self):
        """Load the sentence transformer model"""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def encode_text(self, text: str) -> np.ndarray:
        """Encode a single text into embedding vector"""
        if self.model is None:
            raise RuntimeError("Embedding model not loaded")
        
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding
        except Exception as e:
            logger.error(f"Failed to encode text: {e}")
            raise
    
    def encode_batch(self, texts: List[str]) -> np.ndarray:
        """Encode a batch of texts into embedding vectors"""
        if self.model is None:
            raise RuntimeError("Embedding model not loaded")
        
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            return embeddings
        except Exception as e:
            logger.error(f"Failed to encode batch: {e}")
            raise
    
    def compute_similarity(self, query_embedding: np.ndarray, material_embeddings: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between query and material embeddings"""
        try:
            # Normalize embeddings for cosine similarity
            query_norm = query_embedding / np.linalg.norm(query_embedding)
            material_norms = material_embeddings / np.linalg.norm(material_embeddings, axis=1, keepdims=True)
            
            # Compute cosine similarity
            similarities = np.dot(material_norms, query_norm)
            return similarities
        except Exception as e:
            logger.error(f"Failed to compute similarity: {e}")
            raise
    
    def get_confidence_tier(self, similarity_score: float) -> str:
        """Convert similarity score to confidence tier"""
        if similarity_score >= settings.high_confidence_threshold:
            return "HIGH"
        elif similarity_score >= settings.medium_confidence_threshold:
            return "MEDIUM"
        else:
            return "LOW"
    
    def preprocess_query(self, query: str) -> str:
        """Preprocess query for better semantic matching"""
        # Convert to lowercase
        query = query.lower().strip()
        
        # Remove extra whitespace
        query = " ".join(query.split())
        
        # Add context keywords for better matching
        context_keywords = []
        
        # Material type detection
        if any(word in query for word in ["tile", "carrelage", "ceramic"]):
            context_keywords.extend(["tile", "ceramic", "wall covering"])
        
        if any(word in query for word in ["glue", "adhesive", "colle", "mortier"]):
            context_keywords.extend(["adhesive", "glue", "bonding material"])
        
        if any(word in query for word in ["cement", "ciment", "mortar"]):
            context_keywords.extend(["cement", "mortar", "construction material"])
        
        # Application context
        if any(word in query for word in ["bathroom", "salle de bain", "shower", "douche"]):
            context_keywords.extend(["bathroom", "wet area", "waterproof"])
        
        if any(word in query for word in ["wall", "mur", "vertical"]):
            context_keywords.extend(["wall", "vertical surface"])
        
        if any(word in query for word in ["floor", "sol", "ground"]):
            context_keywords.extend(["floor", "horizontal surface"])
        
        # Quality indicators
        if any(word in query for word in ["quality", "high", "premium", "durable"]):
            context_keywords.extend(["high quality", "premium"])
        
        if any(word in query for word in ["cheap", "low", "budget"]):
            context_keywords.extend(["budget", "economy"])
        
        # Combine original query with context keywords
        enhanced_query = query
        if context_keywords:
            enhanced_query = f"{query} {' '.join(context_keywords)}"
        
        return enhanced_query
    
    def extract_material_requirements(self, transcript: str) -> List[Dict[str, Any]]:
        """Extract material requirements from contractor transcript"""
        requirements = []
        
        # Simple keyword-based extraction (in production, use more sophisticated NLP)
        transcript_lower = transcript.lower()
        
        # Tile detection
        if any(word in transcript_lower for word in ["tile", "carrelage", "ceramic"]):
            size_match = None
            if "60x60" in transcript_lower or "60 by 60" in transcript_lower:
                size_match = "60x60cm"
            elif "30x30" in transcript_lower or "30 by 30" in transcript_lower:
                size_match = "30x30cm"
            
            requirements.append({
                "type": "tile",
                "size": size_match,
                "surface": "wall" if "wall" in transcript_lower or "mur" in transcript_lower else "floor",
                "finish": "matte" if "matte" in transcript_lower else "polished" if "polished" in transcript_lower else None,
                "color": "white" if "white" in transcript_lower or "blanc" in transcript_lower else None
            })
        
        # Adhesive detection
        if any(word in transcript_lower for word in ["glue", "adhesive", "colle", "mortier"]):
            requirements.append({
                "type": "adhesive",
                "application": "tile" if "tile" in transcript_lower or "carrelage" in transcript_lower else "general",
                "waterproof": "waterproof" in transcript_lower or "étanche" in transcript_lower
            })
        
        # Cement/Mortar detection
        if any(word in transcript_lower for word in ["cement", "ciment", "mortar"]):
            requirements.append({
                "type": "cement",
                "application": "outdoor" if "outdoor" in transcript_lower or "extérieur" in transcript_lower else "general"
            })
        
        return requirements


# Global embedding service instance
embedding_service = EmbeddingService()
