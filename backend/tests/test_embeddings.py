#!/usr/bin/env python3
"""
Test script to check embedding models individually and test the MultiModelEmbeddings class
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the backend directory to Python path
sys.path.append(str(Path(__file__).parent))

def test_gemini_embeddings():
    """Test Gemini embeddings"""
    try:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001",
            google_api_key=os.getenv("GOOGLE_API_KEY", "")
        )
        result = embeddings.embed_query("test query")
        print("✅ Gemini embeddings working")
        return True
    except Exception as e:
        print(f"❌ Gemini embeddings failed: {e}")
        return False

def test_nomic_embeddings():
    """Test Nomic embeddings"""
    try:
        nomic_api_key = os.getenv("NOMIC_API_KEY")
        if not nomic_api_key:
            print("❌ Nomic embeddings failed: No API key found")
            return False
            
        from langchain_nomic import NomicEmbeddings
        embeddings = NomicEmbeddings(
            model="nomic-embed-text-v1.5",
            nomic_api_key=nomic_api_key
        )
        result = embeddings.embed_query("test query")
        print("✅ Nomic embeddings working")
        return True
    except Exception as e:
        print(f"❌ Nomic embeddings failed: {e}")
        return False

def test_huggingface_embeddings():
    """Test HuggingFace embeddings"""
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
        result = embeddings.embed_query("test query")
        print("✅ HuggingFace embeddings working")
        return True
    except Exception as e:
        print(f"❌ HuggingFace embeddings failed: {e}")
        return False

def test_multi_model_embeddings():
    """Test the MultiModelEmbeddings class"""
    try:
        from vector_store import MultiModelEmbeddings
        embeddings = MultiModelEmbeddings()
        print(f"Current model: {embeddings.current_model}")
        
        # Test embedding a query
        result = embeddings.embed_query("test query")
        print(f"✅ MultiModelEmbeddings working with {embeddings.current_model}")
        print(f"Embedding dimension: {len(result)}")
        return True
    except Exception as e:
        print(f"❌ MultiModelEmbeddings failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing embedding models...")
    print()
    
    print("=== Individual Model Tests ===")
    test_gemini_embeddings()
    test_nomic_embeddings()
    test_huggingface_embeddings()
    
    print()
    print("=== MultiModelEmbeddings Test ===")
    test_multi_model_embeddings()