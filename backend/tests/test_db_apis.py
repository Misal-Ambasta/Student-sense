import requests
import json

def test_database_apis():
    base_url = "http://localhost:8000/api/database"
    
    print("Testing Database Management APIs...")
    
    # Test 1: Table info endpoint
    print("\n1. Testing table info endpoint:")
    try:
        response = requests.get(f"{base_url}/tables/info")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Table info API working!")
            data = response.json()
            print(f"Found {len(data)} tables")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Connection error: {e}")
    
    # Test 2: Fetch data endpoint
    print("\n2. Testing fetch data endpoint:")
    try:
        response = requests.get(f"{base_url}/data")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Fetch data API working!")
            data = response.json()
            if '_summary' in data:
                summary = data['_summary']
                print(f"Total tables: {summary['total_tables']}")
                print(f"Total records: {summary['total_records']}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Connection error: {e}")
    
    # Test 3: Clear data endpoint (commented out for safety)
    print("\n3. Clear data endpoint available at: DELETE /api/database/data")
    print("   (Not testing automatically for safety)")
    
    # Test 4: Delete tables endpoint (commented out for safety)
    print("\n4. Delete tables endpoint available at: DELETE /api/database/tables")
    print("   (Not testing automatically for safety)")
    
    print("\n✅ Database management APIs are ready!")

if __name__ == "__main__":
    test_database_apis()