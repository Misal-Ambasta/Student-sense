import asyncio
import aiohttp
import json

async def test_query_with_auto_classify():
    """Test the /query endpoint with auto-classification enabled"""
    
    # Test payload with auto-classification
    payload = {
        "query": "Hi",
        "auto_classify": "true"  # Enable auto-classification
    }
    
    # API endpoint
    url = "http://localhost:8000/api/chat/query"
    
    try:
        async with aiohttp.ClientSession() as session:
            # Send POST request
            async with session.post(
                url,
                params=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                print(f"Status Code: {response.status}")
                print(f"Response Headers: {dict(response.headers)}")
                
                # Get response text
                response_text = await response.text()
                print(f"Response Text: {response_text}")
                
                # Try to parse as JSON
                try:
                    response_json = json.loads(response_text)
                    print(f"Response JSON: {json.dumps(response_json, indent=2)}")
                    
                    # Validate expected fields
                    expected_fields = ["session_id", "query", "response", "classification"]
                    for field in expected_fields:
                        if field in response_json:
                            print(f"✓ Field '{field}' present: {response_json[field]}")
                        else:
                            print(f"✗ Field '{field}' missing")
                            
                    # Check if classification was auto-detected
                    if "classification" in response_json:
                        print(f"✓ Auto-classification result: {response_json['classification']}")
                        
                except json.JSONDecodeError as e:
                    print(f"Failed to parse JSON response: {e}")
                    
    except aiohttp.ClientError as e:
        print(f"HTTP Client Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    print("Testing /query endpoint with auto-classification...")
    print("="*50)
    asyncio.run(test_query_with_auto_classify())
    print("="*50)
    print("Test completed.")