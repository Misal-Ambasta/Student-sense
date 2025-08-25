import pandas as pd
import json
from unittest.mock import patch, MagicMock
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from celery_tasks.data_processing import map_headers_with_llm

def test_header_mapping_mock():
    """Test header mapping with mocked LLM response to avoid token consumption"""
    
    # Create sample DataFrame with complex headers
    sample_data = {
        'Timestamp': ['2024-01-01 10:00:00', '2024-01-02 11:00:00'],
        'Student code': ['fsd25_001', 'fsd25_002'],
        'How likely are you to recommend Masai school to someone like you?': [9, 8],
        'What can we do to make sure you rate us 10?': ['Better support', 'More practice'],
        'Course A - Lecture Experience': [4, 5],
        'Course A - Instructor content delivery': [5, 4],
        'Course B - Lecture Experience': [3, 4],
        'Additional feedback': ['Good course', 'Need improvement']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Mock the LLM response
    mock_response = json.dumps({
        "student_id": "Student code",
        "timestamp": "Timestamp",
        "nps_score": "How likely are you to recommend Masai school to someone like you?",
        "course_id": "DERIVED",
        "week_number": "DERIVED",
        "aspect_1_score": "Course A - Lecture Experience",
        "aspect_2_score": "Course A - Instructor content delivery",
        "aspect_3_score": "Course B - Lecture Experience",
        "comments": "What can we do to make sure you rate us 10?"
    })
    
    # Mock the LLM manager and its generate_response method
    with patch('celery_tasks.data_processing.get_llm_manager') as mock_get_llm:
        mock_llm_manager = MagicMock()
        mock_llm_manager.generate_response.return_value = mock_response
        mock_get_llm.return_value = mock_llm_manager
        
        # Test the function
        try:
            result = map_headers_with_llm(df)
            
            print("✅ Header mapping test passed!")
            print(f"Generated mapping: {result}")
            
            # Verify the mapping contains expected keys
            expected_keys = ['student_id', 'timestamp', 'nps_score', 'course_id', 'week_number', 'aspect_1_score', 'aspect_2_score', 'aspect_3_score', 'comments']
            for key in expected_keys:
                assert key in result, f"Missing key: {key}"
            
            print("✅ All expected keys found in mapping")
            return True
            
        except Exception as e:
            print(f"❌ Header mapping test failed: {e}")
            return False

def test_simple_fallback():
    """Test the fallback mapping when LLM fails"""
    
    # Create simple DataFrame
    sample_data = {
        'col1': ['data1', 'data2'],
        'col2': ['data3', 'data4'],
        'col3': ['data5', 'data6']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Mock LLM to raise an exception
    with patch('celery_tasks.data_processing.get_llm_manager') as mock_get_llm:
        mock_llm_manager = MagicMock()
        mock_llm_manager.generate_response.side_effect = Exception("LLM Error")
        mock_get_llm.return_value = mock_llm_manager
        
        try:
            result = map_headers_with_llm(df)
            
            print("✅ Fallback mapping test passed!")
            print(f"Fallback mapping: {result}")
            
            # Should contain fallback mapping
            assert 'student_id' in result
            assert result['student_id'] == 'Student code'  # This will be the fallback
            
            return True
            
        except Exception as e:
            print(f"❌ Fallback mapping test failed: {e}")
            return False

if __name__ == "__main__":
    print("🧪 Testing Header Mapping Function...")
    print("=" * 50)
    
    # Test 1: Mock LLM response
    print("\n📋 Test 1: Header mapping with mocked LLM")
    test1_result = test_header_mapping_mock()
    
    # Test 2: Fallback behavior
    print("\n📋 Test 2: Fallback mapping behavior")
    test2_result = test_simple_fallback()
    
    print("\n" + "=" * 50)
    if test1_result and test2_result:
        print("🎉 All tests passed! Header mapping function is working correctly.")
    else:
        print("❌ Some tests failed. Please check the implementation.")