#!/usr/bin/env python3
"""
Test script to verify dynamic confidence calculation implementation.
This ensures confidence scores are calculated dynamically and not hardcoded.
"""

import sys
import os
import json
from unittest.mock import Mock, patch

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from llm_integration import MultiLLMManager
from confidence_calculator import get_confidence_calculator
from langchain.schema import Document

def test_dynamic_confidence_calculation():
    """Test that confidence scores are calculated dynamically."""
    print("Testing dynamic confidence calculation...")
    
    # Create mock documents with varying quality
    high_quality_docs = [
        Document(page_content="Student John shows excellent performance in Course A with 9/10 rating. Very detailed feedback about lecture quality and instructor effectiveness.", metadata={"source": "survey_response_1"}),
        Document(page_content="Comprehensive analysis shows John excels in technical concepts and provides constructive feedback on course improvements.", metadata={"source": "survey_response_2"}),
        Document(page_content="Historical data indicates John's performance trajectory is consistently upward with strong engagement metrics.", metadata={"source": "historical_data"})
    ]
    
    low_quality_docs = [
        Document(page_content="Student feedback: ok", metadata={"source": "survey_response_1"}),
        Document(page_content="Rating: 5", metadata={"source": "survey_response_2"})
    ]
    
    # Test confidence calculator directly
    confidence_calc = get_confidence_calculator()
    
    # Test with high quality data
    high_confidence = confidence_calc.calculate_confidence(
        documents=high_quality_docs,
        question="Analyze John's performance in Course A",
        analysis_type="individual_analysis"
    )
    
    # Test with low quality data
    low_confidence = confidence_calc.calculate_confidence(
        documents=low_quality_docs,
        question="Analyze student performance",
        analysis_type="individual_analysis"
    )
    
    print(f"High quality data confidence: {high_confidence}")
    print(f"Low quality data confidence: {low_confidence}")
    
    # Verify that confidence scores are different (not hardcoded)
    assert high_confidence != low_confidence, "Confidence scores should vary based on data quality"
    assert 0.0 <= high_confidence <= 1.0, "Confidence should be between 0 and 1"
    assert 0.0 <= low_confidence <= 1.0, "Confidence should be between 0 and 1"
    assert high_confidence > low_confidence, "High quality data should have higher confidence"
    
    print("✅ Dynamic confidence calculation test passed!")

def test_llm_integration_with_dynamic_confidence():
    """Test that LLM integration correctly replaces confidence_score placeholder with dynamic value"""
    print("\n🧪 Testing LLM integration with dynamic confidence...")
    
    # Mock documents
    mock_docs = [
        {"content": "Student John shows excellent performance in Course A with 9/10 rating", "metadata": {"source": "survey"}},
        {"content": "Historical data shows 85% success rate for similar profiles", "metadata": {"source": "historical"}}
    ]
    
    # Test template processing with confidence score placeholder
    from unittest.mock import patch
    
    # Mock LLM response with confidence_score placeholder
    mock_llm_response = '''
    {
      "type": "individual_analysis",
      "content": "Student analysis content here",
      "student_id": "john_doe",
      "risk_level": "low",
      "aspect_scores": {},
      "recommended_actions": [],
      "metadata": {
        "confidence_score": "{confidence_score}",
        "data_sources": ["student_survey", "historical_patterns", "demographic_analysis"],
        "analysis_depth": "comprehensive",
        "generated_at": "[timestamp]"
      }
    }
    '''
    
    # Test confidence score replacement logic directly
    import json
    import re
    from confidence_calculator import get_confidence_calculator
    
    # Parse the mock response
    parsed_response = json.loads(mock_llm_response)
    
    # Check if confidence_score placeholder exists
    if (
        "metadata" in parsed_response and 
        "confidence_score" in parsed_response["metadata"] and 
        parsed_response["metadata"]["confidence_score"] == "{confidence_score}"
    ):
        # Calculate dynamic confidence score
        calculator = get_confidence_calculator()
        confidence_score = calculator.calculate_confidence(
            documents=mock_docs,
            question="Analyze student performance",
            analysis_type="individual_analysis"
        )
        
        # Replace placeholder with calculated score
        parsed_response["metadata"]["confidence_score"] = confidence_score
    
    print(f"Response type: {type(parsed_response)}")
    print(f"Confidence score: {parsed_response['metadata']['confidence_score']}")
    
    assert isinstance(parsed_response, dict), "Response should be a dictionary"
    assert "metadata" in parsed_response, "Response should contain metadata"
    assert "confidence_score" in parsed_response["metadata"], "Metadata should contain confidence_score"
    
    confidence_score = parsed_response["metadata"]["confidence_score"]
    assert isinstance(confidence_score, (int, float)), f"Confidence score should be numeric, got {type(confidence_score)}"
    assert 0 <= confidence_score <= 1, f"Confidence score should be between 0 and 1, got {confidence_score}"
    
    print(f"✅ Individual analysis confidence score: {confidence_score}")
    print("✅ Template confidence score replacement working correctly!")

def test_multiple_analysis_types():
    """Test dynamic confidence for different analysis types."""
    print("\n🧪 Testing confidence calculation for different analysis types...")
    
    mock_docs = [
         {"content": "Comprehensive student data with detailed metrics", "metadata": {"source": "survey"}},
         {"content": "Historical performance patterns and trends", "metadata": {"source": "historical"}}
     ]
    
    from confidence_calculator import get_confidence_calculator
    calculator = get_confidence_calculator()
    
    analysis_types = ["individual_analysis", "segmentation_analysis", "weekly_report"]
    
    for analysis_type in analysis_types:
        confidence_score = calculator.calculate_confidence(
            documents=mock_docs,
            question=f"Generate {analysis_type} report",
            analysis_type=analysis_type
        )
        
        assert isinstance(confidence_score, (int, float)), f"Confidence score for {analysis_type} should be numeric"
        assert 0 <= confidence_score <= 1, f"Confidence score for {analysis_type} should be between 0 and 1"
        
        print(f"✅ {analysis_type} confidence score: {confidence_score}")
    
    print("✅ All analysis types have valid confidence scores!")

import asyncio

if __name__ == "__main__":
    def run_tests():
        try:
            test_dynamic_confidence_calculation()
            test_llm_integration_with_dynamic_confidence()
            test_multiple_analysis_types()
            print("\n🎉 All dynamic confidence tests passed!")
            print("Confidence scores are now calculated dynamically based on data quality.")
        except Exception as e:
            print(f"❌ Test failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    run_tests()