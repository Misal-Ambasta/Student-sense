#!/usr/bin/env python3
"""
Test script to verify ChromaDB contains detailed course scores
"""

import asyncio
from vector_store import get_chroma_manager
from loguru import logger

async def test_chromadb_data():
    """Test if ChromaDB contains detailed course scores"""
    try:
        # Get ChromaDB manager
        chroma_manager = get_chroma_manager()
        
        # Query for a specific student's data
        results = await chroma_manager.search_survey_data(
            query="student fs425_08005 course scores",
            k=3
        )
        
        logger.info(f"Found {len(results)} documents")
        
        # Print the first document to see if it contains detailed scores
        if results:
            first_doc = results[0].page_content
            logger.info("First document content:")
            logger.info(first_doc)
            
            # Check if detailed scores are present
            has_course_a = "Course A Detailed Scores:" in first_doc
            has_course_b = "Course B Detailed Scores:" in first_doc
            has_csbt = "CSBT Detailed Scores:" in first_doc
            
            logger.info(f"Contains Course A detailed scores: {has_course_a}")
            logger.info(f"Contains Course B detailed scores: {has_course_b}")
            logger.info(f"Contains CSBT detailed scores: {has_csbt}")
            
            if has_course_a or has_course_b or has_csbt:
                logger.success("✅ ChromaDB contains detailed course scores!")
            else:
                logger.warning("⚠️ ChromaDB does not contain detailed course scores")
        else:
            logger.warning("No documents found in ChromaDB")
            
    except Exception as e:
        logger.error(f"Error testing ChromaDB data: {e}")
        raise

if __name__ == "__main__":
    logger.info("Testing ChromaDB data...")
    asyncio.run(test_chromadb_data())
    logger.info("Test completed!")