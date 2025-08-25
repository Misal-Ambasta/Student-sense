import asyncio
import json
from routers.chat import process_query

async def test_individual_analysis_fix():
    """
    Test case to verify individual analysis endpoint fixes:
    1. Demographic data (type, grade, attendance) displays actual values instead of 'Unknown'
    2. Course scores (A, B, CSBT) calculate averages from detailed JSONB scores
    """
    print("\n=== Testing Individual Analysis Fixes ===")
    
    # Test student ID that we know has data
    student_id = "fsd25_08008"
    
    print(f"\n1. Testing individual analysis for student {student_id}...")
    
    query = f"Give me individual analysis for student {student_id}"
    
    try:
        response = await process_query(
            query=query,
            session_id="test_session_001",
            student_id=student_id,
            course_id="course_001",
            response_format="individual_analysis"
        )
        
        print("\n2. Analysis Response:")
        print("=" * 50)
        
        if isinstance(response, str):
            try:
                response_json = json.loads(response)
                content = response_json.get('content', response)
                print(content)
            except json.JSONDecodeError:
                print(response)
        else:
            print(response)
        
        print("=" * 50)
        
        # Verify fixes
        print("\n3. Verification Results:")
        response_str = str(response)
        
        # Check if demographic data is no longer 'Unknown'
        unknown_count = response_str.count("Unknown")
        if unknown_count > 0:
            print(f"   ❌ Found {unknown_count} 'Unknown' values in response")
            # Show where Unknown appears
            lines = response_str.split('\n')
            for i, line in enumerate(lines):
                if "Unknown" in line:
                    print(f"      Line {i+1}: {line.strip()}")
        else:
            print("   ✅ No 'Unknown' values found")
        
        # Check if proper demographic fields are present
        if "Demographic:" in response_str:
            print("   ✅ Demographic field found in response")
        else:
            print("   ❌ Demographic field not found in response")
            
        if "Grade:" in response_str:
            print("   ✅ Grade field found in response")
        else:
            print("   ❌ Grade field not found in response")
            
        if "Attendance:" in response_str:
            print("   ✅ Attendance field found in response")
        else:
            print("   ❌ Attendance field not found in response")
        
        # Check if course averages are calculated properly
        if "Average" in response_str and "/5" in response_str:
            print("   ✅ Course averages with '/5' scale found")
        else:
            print("   ❌ Course averages with '/5' scale not found")
            
        # Check for specific course performance sections
        if "Course A Performance:" in response_str:
            print("   ✅ Course A Performance section found")
        else:
            print("   ❌ Course A Performance section not found")
            
        if "Course B Performance:" in response_str:
            print("   ✅ Course B Performance section found")
        else:
            print("   ❌ Course B Performance section not found")
            
        if "CSBT Readiness:" in response_str:
            print("   ✅ CSBT Readiness section found")
        else:
            print("   ❌ CSBT Readiness section not found")
            
        # Check for detailed aspect breakdown
        if "DETAILED ASPECT BREAKDOWN:" in response_str:
            print("   ✅ Detailed aspect breakdown section found")
        else:
            print("   ❌ Detailed aspect breakdown section not found")
            
        print("\n=== Test Complete ===")
        
        # Summary
        if unknown_count == 0:
            print("\n🎉 SUCCESS: All 'Unknown' values have been fixed!")
        else:
            print(f"\n⚠️  PARTIAL: Still {unknown_count} 'Unknown' values need fixing")
        
    except Exception as e:
        print(f"   ❌ Error during individual analysis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_individual_analysis_fix())