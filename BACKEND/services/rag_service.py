"""
RAG (Retrieval-Augmented Generation) Service.
Handles text chunking, embedding generation, vector search, and similarity filtering.
"""

import logging
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Result from a similarity search."""
    chunks: List[str]
    distances: List[float]
    indices: List[int]


class RAGService:
    """Service for handling RAG operations."""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize RAG service.
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model = SentenceTransformer(model_name)
        self.documents: List[str] = []
        self.index: Optional[faiss.Index] = None
        logger.info(f"RAG Service initialized with model: {model_name}")

    def chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        """
        Divide text into chunks of specified size.
        
        Args:
            text: Text to chunk
            chunk_size: Number of words per chunk
            
        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i + chunk_size])
            chunks.append(chunk)
        return chunks

    def create_index(self, texts: List[str]) -> Optional[faiss.Index]:
        """
        Create/update FAISS index from a list of texts.
        
        Args:
            texts: List of texts to index
            
        Returns:
            FAISS index or None if creation failed
        """
        if not texts:
            logger.warning("No texts provided to create index")
            return None
        
        # Divide each text into chunks
        all_chunks = []
        for text in texts:
            if text.strip():  # Only process non-empty texts
                chunks = self.chunk_text(text)
                all_chunks.extend(chunks)
        
        if not all_chunks:
            logger.warning("No valid chunks created from texts")
            return None
        
        self.documents = all_chunks
        logger.info(f"Creating index with {len(self.documents)} chunks")

        # Generate embeddings for each chunk
        embeddings = self.model.encode(self.documents, convert_to_numpy=True)
        embeddings = np.asarray(embeddings, dtype='float32')

        # Create FAISS index
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(embeddings)
        logger.info(f"Successfully created FAISS index with {len(self.documents)} chunks")
        return self.index

    def search_similar_chunks(
        self, 
        query: str, 
        k: int = 5, 
        similarity_threshold: float = 1.5
    ) -> SearchResult:
        """
        Search for similar chunks with similarity threshold filtering.
        
        Args:
            query: Search query
            k: Maximum number of results to return
            similarity_threshold: Maximum distance threshold (lower = more similar)
            
        Returns:
            SearchResult with filtered chunks and metadata
        """
        if self.index is None:
            logger.warning("No index available for search")
            return SearchResult(chunks=[], distances=[], indices=[])
        
        # Generate query embedding
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        query_embedding = np.asarray(query_embedding, dtype='float32')
        
        # Search index
        distances, indices = self.index.search(query_embedding.reshape(1, -1), k)
        
        # Filter results by similarity threshold
        relevant_chunks = []
        relevant_distances = []
        relevant_indices = []
        
        for distance, idx in zip(distances[0], indices[0]):
            if idx != -1 and distance <= similarity_threshold:
                relevant_chunks.append(self.documents[idx])
                relevant_distances.append(float(distance))
                relevant_indices.append(int(idx))
                logger.info(f"Found relevant chunk with distance: {distance:.3f}")
            else:
                logger.info(f"Filtered out chunk with distance: {distance:.3f} (threshold: {similarity_threshold})")
        
        return SearchResult(
            chunks=relevant_chunks,
            distances=relevant_distances,
            indices=relevant_indices
        )

    def get_context_from_chunks(self, chunks: List[str]) -> str:
        """
        Combine chunks into a single context string.
        
        Args:
            chunks: List of text chunks
            
        Returns:
            Combined context string
        """
        return "\n".join(chunks)

    def get_index_stats(self) -> dict:
        """
        Get statistics about the current index.
        
        Returns:
            Dictionary with index statistics
        """
        return {
            "total_chunks": len(self.documents),
            "index_ready": self.index is not None,
            "model_name": self.model._modules['0'].auto_model.name_or_path if hasattr(self.model, '_modules') else 'unknown'
        }

    def clear_index(self):
        """Clear the current index and documents."""
        self.documents = []
        self.index = None
        logger.info("Index and documents cleared")

    def update_index(self, new_texts: List[str]):
        """
        Update index with new texts (recreates the entire index).
        
        Args:
            new_texts: List of new texts to add to the index
        """
        logger.info(f"Updating index with {len(new_texts)} new texts")
        return self.create_index(new_texts)