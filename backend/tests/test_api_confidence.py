#!/usr/bin/env python3
"""
Integration test to verify confidence scores are returned through API endpoints
"""

import asyncio
import json
import sys
import os
from unittest.mock import Mock, patch, AsyncMock

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from routers.chat import process_query
from langchain.schema import Document

async def test_individual_analysis_api():
    """Test Individual Analysis through API endpoint"""
    print("\n🔌 Testing Individual Analysis API Response...")
    
    # Mock response with confidence score
    mock_llm_response = json.dumps({
        "type": "individual_analysis",
        "content": "👤 STUDENT PROFILE: STU001\nDemographic: Fresh Graduate | Grade: A | Attendance: 95%\n\n💡 RECOMMENDED ACTIONS:\n• Continue current trajectory\n• Focus on advanced concepts",
        "student_id": "STU001",
        "risk_level": "low",
        "aspect_scores": {},
        "recommended_actions": [],
        "metadata": {
            "confidence_score": 0.85,
            "data_sources": ["student_survey", "historical_patterns", "demographic_analysis"],
            "analysis_depth": "comprehensive",
            "generated_at": "2024-01-20T10:30:00Z"
        }
    })
    
    # Mock dependencies
    with patch('routers.chat.get_chroma_manager') as mock_chroma, \
         patch('routers.chat.get_llm_manager') as mock_llm:
        
        # Setup mocks
        mock_chroma_instance = AsyncMock()
        mock_llm_instance = AsyncMock()
        
        mock_chroma.return_value = mock_chroma_instance
        mock_llm.return_value = mock_llm_instance
        
        # Mock search results
        mock_chroma_instance.search_survey_data.return_value = [
            Document(
                page_content="Student STU001: Fresh Graduate, NPS: 8, Course A: 4.5",
                metadata={"student_id": "STU001", "document_type": "survey"}
            )
        ]
        mock_chroma_instance.search_student_data.return_value = [
            Document(
                page_content="STU001 demographic data",
                metadata={"student_id": "STU001", "document_type": "demographics"}
            )
        ]
        
        # Mock LLM response
        mock_llm_instance.rag_chat_response.return_value = mock_llm_response
        
        # Test the API call
        try:
            response = await process_query(
                query="Analyze student STU001 performance",
                session_id="test_session",
                student_id="STU001",
                response_format="individual_analysis"
            )
            
            # Parse response
            parsed_response = json.loads(response)
            
            # Check confidence score
            if "metadata" in parsed_response and "confidence_score" in parsed_response["metadata"]:
                confidence = parsed_response["metadata"]["confidence_score"]
                print(f"✅ API Individual Analysis confidence score: {confidence}")
                print(f"   Response type: {parsed_response['type']}")
                return True
            else:
                print("❌ API Individual Analysis missing confidence score")
                print(f"   Response keys: {list(parsed_response.keys())}")
                return False
                
        except Exception as e:
            print(f"❌ API Individual Analysis test failed: {e}")
            return False

async def test_segmentation_analysis_api():
    """Test Segmentation Analysis through API endpoint"""
    print("\n🔌 Testing Segmentation Analysis API Response...")
    
    # Mock response with confidence score
    mock_llm_response = json.dumps({
        "type": "segmentation_analysis",
        "content": "📊 COMPREHENSIVE DEMOGRAPHIC ANALYSIS\n\nWorking Professionals (n=25 in sample)\n• Average Overall NPS: 7.2\n\n🎯 TARGETED RECOMMENDATIONS:\nWorking Professionals: Implement evening sessions",
        "segments": {},
        "metadata": {
            "confidence_score": 0.88,
            "data_sources": ["demographic_survey", "segmentation_analysis", "historical_cohorts"],
            "segments_analyzed": 3,
            "generated_at": "2024-01-20T10:30:00Z"
        }
    })
    
    # Mock dependencies
    with patch('routers.chat.get_chroma_manager') as mock_chroma, \
         patch('routers.chat.get_llm_manager') as mock_llm:
        
        # Setup mocks
        mock_chroma_instance = AsyncMock()
        mock_llm_instance = AsyncMock()
        
        mock_chroma.return_value = mock_chroma_instance
        mock_llm.return_value = mock_llm_instance
        
        # Mock search results for segmentation analysis
        mock_chroma_instance.search_survey_data.return_value = [
            Document(
                page_content="Survey responses for segmentation",
                metadata={"document_type": "survey"}
            )
        ]
        mock_chroma_instance.search_student_data.return_value = [
            Document(
                page_content="Demographics: Working Professional: 25, Fresh Graduate: 18",
                metadata={"document_type": "demographics"}
            )
        ]
        
        # Mock LLM response
        mock_llm_instance.rag_chat_response.return_value = mock_llm_response
        
        # Test the API call
        try:
            response = await process_query(
                query="Perform demographic segmentation analysis",
                session_id="test_session",
                response_format="segmentation_analysis"
            )
            
            # Parse response
            parsed_response = json.loads(response)
            
            # Check confidence score
            if "metadata" in parsed_response and "confidence_score" in parsed_response["metadata"]:
                confidence = parsed_response["metadata"]["confidence_score"]
                print(f"✅ API Segmentation Analysis confidence score: {confidence}")
                print(f"   Segments analyzed: {parsed_response['metadata']['segments_analyzed']}")
                return True
            else:
                print("❌ API Segmentation Analysis missing confidence score")
                print(f"   Response keys: {list(parsed_response.keys())}")
                return False
                
        except Exception as e:
            print(f"❌ API Segmentation Analysis test failed: {e}")
            return False

async def main():
    """Run API confidence score tests"""
    print("🚀 Testing API Confidence Score Integration")
    print("=" * 50)
    
    results = []
    
    # Test Individual Analysis API
    results.append(await test_individual_analysis_api())
    
    # Test Segmentation Analysis API
    results.append(await test_segmentation_analysis_api())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 API TEST RESULTS SUMMARY")
    print(f"Individual Analysis API: {'✅ PASS' if results[0] else '❌ FAIL'}")
    print(f"Segmentation Analysis API: {'✅ PASS' if results[1] else '❌ FAIL'}")
    
    if all(results):
        print("\n🎉 All API tests passed! Confidence scores are properly integrated.")
        return True
    else:
        print("\n⚠️  Some API tests failed. Please check the integration.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)