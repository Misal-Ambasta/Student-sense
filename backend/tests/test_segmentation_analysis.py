#!/usr/bin/env python3
"""
Test script for segmentation analysis endpoint.
This script tests the /query endpoint with segmentation analysis queries
to verify the detailed aspect scores implementation works correctly.
"""

import sys
import os
import json
import requests
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Test configuration
BASE_URL = "http://localhost:8000"
API_ENDPOINT = f"{BASE_URL}/api/chat/query"

def print_test_header(test_name):
    """Print formatted test header"""
    print(f"\n{'='*60}")
    print(f"🧪 {test_name}")
    print(f"{'='*60}")

def print_test_result(success, message):
    """Print formatted test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")

def test_segmentation_analysis_endpoint():
    """Test segmentation analysis through the /query endpoint"""
    print_test_header("Segmentation Analysis Endpoint Test")
    
    # Test queries for segmentation analysis
    test_queries = [
        {
            "name": "Basic Demographic Comparison",
            "query": "Compare performance between working professionals and fresh graduates",
            "expected_type": "segmentation_analysis"
        },
        {
            "name": "Course-specific Segmentation",
            "query": "Analyze demographic differences in course satisfaction for fsd25",
            "expected_type": "segmentation_analysis",
            "course_id": "fsd25"
        },
        {
            "name": "Support System Comparison",
            "query": "Compare support system ratings across different student segments",
            "expected_type": "segmentation_analysis"
        },
        {
            "name": "Aspect-based Segmentation",
            "query": "Show demographic breakdown of Course A vs Course B performance",
            "expected_type": "segmentation_analysis"
        }
    ]
    
    for i, test_case in enumerate(test_queries, 1):
        print(f"\n--- Test {i}: {test_case['name']} ---")
        
        try:
            # Prepare request payload
            payload = {
                "query": test_case["query"],
                "auto_classify": True,
                "response_format": None  # Let auto-classification work
            }
            
            # Add course_id if specified
            if "course_id" in test_case:
                payload["course_id"] = test_case["course_id"]
            
            print(f"Query: {test_case['query']}")
            print(f"Payload: {json.dumps(payload, indent=2)}")
            
            # Make API request
            response = requests.post(API_ENDPOINT, json=payload, timeout=60)
            
            # Check response status
            if response.status_code != 200:
                print_test_result(False, f"HTTP {response.status_code}: {response.text}")
                continue
            
            # Parse response
            response_data = response.json()
            print(f"Response status: {response.status_code}")
            print(f"Classification: {response_data.get('classification', 'None')}")
            
            # Validate classification
            classification = response_data.get("classification")
            if classification != test_case["expected_type"]:
                print_test_result(False, f"Expected {test_case['expected_type']}, got {classification}")
                continue
            
            # Validate response structure
            response_content = response_data.get("response")
            if not response_content:
                print_test_result(False, "No response content received")
                continue
            
            # Try to parse as JSON for structured analysis
            try:
                if isinstance(response_content, str):
                    parsed_response = json.loads(response_content)
                else:
                    parsed_response = response_content
                
                # Validate segmentation analysis structure
                if validate_segmentation_response(parsed_response):
                    print_test_result(True, "Segmentation analysis response is valid")
                    print_response_summary(parsed_response)
                else:
                    print_test_result(False, "Invalid segmentation analysis structure")
                    print(f"Response: {json.dumps(parsed_response, indent=2)[:500]}...")
                    
            except json.JSONDecodeError:
                # Handle text response
                if len(response_content) > 100:  # Reasonable response length
                    print_test_result(True, "Received text-based segmentation analysis")
                    print(f"Response preview: {response_content[:200]}...")
                else:
                    print_test_result(False, "Response too short or invalid")
                    print(f"Response: {response_content}")
            
        except Exception as e:
            print_test_result(False, f"Exception occurred: {str(e)}")
            continue

def validate_segmentation_response(response):
    """Validate the structure of segmentation analysis response"""
    if not isinstance(response, dict):
        return False
    
    # Check for required fields in segmentation analysis
    required_fields = ["type", "analysis_date"]
    for field in required_fields:
        if field not in response:
            return False
    
    # Validate analysis type
    if response.get("type") != "segmentation_analysis":
        return False
    
    # Check for demographic segments
    if "demographic_segments" not in response:
        return False
    
    segments = response["demographic_segments"]
    if not isinstance(segments, dict):
        return False
    
    # Validate each segment has required data
    for segment_name, segment_data in segments.items():
        if not isinstance(segment_data, dict):
            return False
        
        # Check for basic metrics
        expected_metrics = ["sample_size", "average_nps"]
        for metric in expected_metrics:
            if metric not in segment_data:
                return False
    
    return True

def print_response_summary(response):
    """Print a summary of the segmentation analysis response"""
    print("\n📊 Response Summary:")
    print(f"   Type: {response.get('type', 'Unknown')}")
    print(f"   Analysis Date: {response.get('analysis_date', 'Unknown')}")
    
    if "demographic_segments" in response:
        segments = response["demographic_segments"]
        print(f"   Segments Found: {len(segments)}")
        
        for segment_name, segment_data in segments.items():
            sample_size = segment_data.get("sample_size", "N/A")
            avg_nps = segment_data.get("average_nps", "N/A")
            print(f"     - {segment_name}: {sample_size} students, NPS: {avg_nps}")
    
    if "key_insights" in response:
        insights = response["key_insights"]
        print(f"   Key Insights: {len(insights)} found")
        for insight in insights[:2]:  # Show first 2 insights
            print(f"     • {insight}")

def test_server_availability():
    """Test if the server is running and accessible"""
    print_test_header("Server Availability Test")
    
    try:
        # Test basic health check
        response = requests.get(f"{BASE_URL}/", timeout=10)
        if response.status_code == 200:
            print_test_result(True, "Server is running and accessible")
            return True
        else:
            print_test_result(False, f"Server returned status {response.status_code}")
            return False
    except Exception as e:
        print_test_result(False, f"Cannot connect to server: {str(e)}")
        print("\n💡 Make sure to start the server with:")
        print("   cd backend && source .venv/Scripts/activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        return False

def test_classification_endpoint():
    """Test the classification endpoint specifically"""
    print_test_header("Classification Endpoint Test")
    
    test_queries = [
        "Compare performance between working professionals and fresh graduates",
        "Show demographic breakdown of course satisfaction",
        "Analyze differences between student segments"
    ]
    
    for query in test_queries:
        try:
            response = requests.get(f"{BASE_URL}/api/chat/classify", params={"query": query}, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                query_type = data.get("query_type")
                confidence = data.get("confidence")
                
                if query_type == "segmentation_analysis":
                    print_test_result(True, f"Correctly classified as segmentation_analysis (confidence: {confidence})")
                else:
                    print_test_result(False, f"Misclassified as {query_type} instead of segmentation_analysis")
            else:
                print_test_result(False, f"Classification failed with status {response.status_code}")
                
        except Exception as e:
            print_test_result(False, f"Classification error: {str(e)}")

def main():
    """Run all tests"""
    print("🚀 Starting Segmentation Analysis Endpoint Tests")
    print(f"Target URL: {BASE_URL}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test 1: Server availability
    server_available = test_server_availability()
    if not server_available:
        print("\n❌ Cannot proceed with tests - server is not available")
        return
    
    # Test 2: Classification endpoint
    test_classification_endpoint()
    
    # Test 3: Main segmentation analysis tests
    test_segmentation_analysis_endpoint()
    
    print("\n" + "="*60)
    print("🏁 Test Suite Completed")
    print("="*60)
    print("\n💡 Tips:")
    print("   - If tests fail, check server logs for detailed error messages")
    print("   - Ensure database has sample data for meaningful segmentation analysis")
    print("   - Verify ChromaDB is populated with survey data")

if __name__ == "__main__":
    main()