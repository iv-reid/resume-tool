#!/usr/bin/env python3
"""
Semantic Search Engine for iv-cvgen
Uses sentence transformers for vector embeddings and similarity search
"""

from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import json
import hashlib
import pickle
from datetime import datetime

# Optional imports - gracefully degrade if not installed
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False


class SemanticSearchEngine:
    """
    Semantic search engine for profile data using sentence embeddings.

    Features:
    - Vector embeddings using sentence-transformers
    - Cosine similarity matching
    - Persistent caching to avoid recomputation
    - Fallback to keyword search if transformers unavailable
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        cache_dir: Optional[Path] = None
    ):
        """
        Initialize semantic search engine.

        Args:
            model_name: HuggingFace model name (default: lightweight all-MiniLM-L6-v2)
            cache_dir: Directory for caching embeddings
        """
        self.model_name = model_name
        self.model = None
        self.semantic_available = SEMANTIC_AVAILABLE

        # Set up cache directory
        if cache_dir:
            self.cache_dir = Path(cache_dir)
        else:
            # Use user's home directory
            self.cache_dir = Path.home() / ".iv-cvgen" / "cache" / "embeddings"

        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Load model if available
        if self.semantic_available:
            try:
                self.model = SentenceTransformer(model_name)
            except Exception as e:
                print(f"Warning: Could not load semantic model: {e}")
                self.semantic_available = False

    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text."""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]

    def _get_cache_path(self, cache_key: str) -> Path:
        """Get cache file path for key."""
        return self.cache_dir / f"{cache_key}.pkl"

    def _load_from_cache(self, cache_key: str) -> Optional[np.ndarray]:
        """Load embedding from cache."""
        cache_path = self._get_cache_path(cache_key)
        if cache_path.exists():
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                return None
        return None

    def _save_to_cache(self, cache_key: str, embedding: np.ndarray):
        """Save embedding to cache."""
        cache_path = self._get_cache_path(cache_key)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(embedding, f)
        except Exception as e:
            print(f"Warning: Could not cache embedding: {e}")

    def encode(self, texts: List[str], use_cache: bool = True) -> List[np.ndarray]:
        """
        Encode texts to vector embeddings.

        Args:
            texts: List of texts to encode
            use_cache: Whether to use cached embeddings

        Returns:
            List of embedding vectors
        """
        if not self.semantic_available or self.model is None:
            # Fallback: return empty arrays
            return [np.array([]) for _ in texts]

        embeddings = []
        texts_to_encode = []
        text_indices = []

        for i, text in enumerate(texts):
            if use_cache:
                cache_key = self._get_cache_key(text)
                cached = self._load_from_cache(cache_key)
                if cached is not None:
                    embeddings.append(cached)
                    continue

            # Need to encode this text
            embeddings.append(None)  # Placeholder
            texts_to_encode.append(text)
            text_indices.append(i)

        # Encode texts that weren't cached
        if texts_to_encode:
            new_embeddings = self.model.encode(texts_to_encode, show_progress_bar=False)

            # Store new embeddings
            for idx, embedding in zip(text_indices, new_embeddings):
                embeddings[idx] = embedding

                # Cache it
                if use_cache:
                    cache_key = self._get_cache_key(texts[idx])
                    self._save_to_cache(cache_key, embedding)

        return embeddings

    def search(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        text_field: str = "content",
        top_k: int = 10,
        min_similarity: float = 0.0
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Search documents for semantic similarity to query.

        Args:
            query: Search query
            documents: List of document dicts
            text_field: Field name containing text to search
            top_k: Number of top results to return
            min_similarity: Minimum similarity threshold (0-1)

        Returns:
            List of (document, similarity_score) tuples, sorted by similarity
        """
        if not self.semantic_available or self.model is None:
            # Fallback to keyword search
            return self._keyword_search(query, documents, text_field, top_k)

        # Encode query
        query_embedding = self.encode([query], use_cache=False)[0]

        # Encode documents
        doc_texts = [doc.get(text_field, "") for doc in documents]
        doc_embeddings = self.encode(doc_texts, use_cache=True)

        # Calculate similarities
        results = []
        for doc, doc_embedding in zip(documents, doc_embeddings):
            if len(doc_embedding) == 0:
                continue

            similarity = cosine_similarity(
                query_embedding.reshape(1, -1),
                doc_embedding.reshape(1, -1)
            )[0][0]

            if similarity >= min_similarity:
                results.append((doc, float(similarity)))

        # Sort by similarity (descending) and limit
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def _keyword_search(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        text_field: str,
        top_k: int
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Fallback keyword-based search when semantic search unavailable.
        """
        query_lower = query.lower()
        query_words = set(query_lower.split())

        results = []
        for doc in documents:
            text = doc.get(text_field, "").lower()

            # Simple keyword matching with score
            matches = sum(1 for word in query_words if word in text)
            if matches > 0:
                score = matches / len(query_words)  # Normalized score
                results.append((doc, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the search engine."""
        # Count cached embeddings
        cached_count = len(list(self.cache_dir.glob("*.pkl")))

        # Calculate cache size
        cache_size = sum(f.stat().st_size for f in self.cache_dir.glob("*.pkl"))

        return {
            "semantic_available": self.semantic_available,
            "model_name": self.model_name if self.semantic_available else None,
            "cache_dir": str(self.cache_dir),
            "cached_embeddings": cached_count,
            "cache_size_mb": round(cache_size / 1024 / 1024, 2)
        }

    def clear_cache(self) -> int:
        """Clear embedding cache. Returns number of files deleted."""
        count = 0
        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                cache_file.unlink()
                count += 1
            except Exception:
                pass
        return count


# Global instance (lazy loaded)
_search_engine: Optional[SemanticSearchEngine] = None


def get_search_engine() -> SemanticSearchEngine:
    """Get or create global search engine instance."""
    global _search_engine
    if _search_engine is None:
        _search_engine = SemanticSearchEngine()
    return _search_engine
