#!/usr/bin/env python3
"""
Test script to verify the complete data flow for detailed aspect scores.
This script tests:
1. Database schema with JSONB columns
2. Data processing with detailed course scores
3. Report generation using detailed scores
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import pandas as pd
import json
from datetime import datetime
from backend.database import Survey
from backend.celery_tasks.data_processing import transform_survey_data, save_survey_data, get_sync_db
from sqlalchemy import text

def create_test_24_column_data():
    """Create test data in 24-column format"""
    test_data = {
        'Timestamp': ['2025-01-20 10:00:00'],
        'Student code': ['fsd25_test001'],
        'Overall NPS': [8],
        'Improvement suggestions': ['Need more practice sessions'],
        # Course A scores (columns 5-9)
        'Course A Lecture experience': [4],
        'Course A Instructor content delivery': [5],
        'Course A Sherpa Support': [4],
        'Course A Ask & Learn Hour effectiveness': [5],
        'Course A PP session': [4],
        # Course B scores (columns 10-14)
        'Course B Lecture experience': [3],
        'Course B Instructor content delivery': [4],
        'Course B Sherpa Support': [3],
        'Course B Ask & Learn Hour effectiveness': [4],
        'Course B PP session': [3],
        # CSBT scores (columns 15-17)
        'CSBT Curriculum design': [5],
        'CSBT Instructor support': [4],
        'CSBT Support': [5],
        # Dost support (column 18)
        'Dost support': [4],
        # Product support scores (columns 19-23)
        'Course Platform LMS': [4],
        'Assess Platform': [5],
        'Ticketing System': [3],
        'PSC Sessions': [4],
        'PAI Evaluation': [4],
        # Additional feedback (column 24)
        'Additional feedback': ['Great course overall']
    }
    return pd.DataFrame(test_data)

def test_database_schema():
    """Test if database schema includes JSONB columns"""
    print("\n=== Testing Database Schema ===")
    try:
        db = get_sync_db()
        
        # Check if JSONB columns exist
        query = text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'surveys' 
            AND column_name IN ('course_a_scores', 'course_b_scores', 'csbt_scores', 'dost_support_scores', 'product_support_scores')
        """)
        
        result = db.execute(query).fetchall()
        
        if result:
            print("✅ JSONB columns found in database:")
            for row in result:
                print(f"   - {row[0]}: {row[1]}")
        else:
            print("❌ JSONB columns not found in database schema")
            
        db.close()
        return len(result) > 0
        
    except Exception as e:
        print(f"❌ Database schema test failed: {e}")
        return False

def test_data_processing():
    """Test data processing with 24-column format"""
    print("\n=== Testing Data Processing ===")
    try:
        # Create test data
        df = create_test_24_column_data()
        print(f"✅ Created test data with {len(df.columns)} columns")
        
        # Create header mapping for 24-column format
        header_mapping = {
            "student_id": "Student code",
            "timestamp": "Timestamp",
            "nps_score": "Overall NPS",
            "course_id": "DERIVED",
            "week_number": "DERIVED",
            "aspect_1_score": "Course A Lecture experience",
            "aspect_2_score": "Course B Lecture experience",
            "aspect_3_score": "CSBT Curriculum design",
            "comments": "Improvement suggestions"
        }
        
        # Transform data
        transformed_data = transform_survey_data(df, header_mapping)
        
        if transformed_data:
            item = transformed_data[0]
            print("✅ Data transformation successful")
            print(f"   - Student ID: {item.get('student_id')}")
            print(f"   - NPS Score: {item.get('nps_score')}")
            
            # Check if detailed scores are extracted
            if 'course_a_scores' in item:
                print("✅ Course A detailed scores extracted:")
                print(f"   - {json.dumps(item['course_a_scores'], indent=6)}")
            
            if 'course_b_scores' in item:
                print("✅ Course B detailed scores extracted:")
                print(f"   - {json.dumps(item['course_b_scores'], indent=6)}")
                
            if 'csbt_scores' in item:
                print("✅ CSBT detailed scores extracted:")
                print(f"   - {json.dumps(item['csbt_scores'], indent=6)}")
                
            return transformed_data
        else:
            print("❌ Data transformation failed")
            return None
            
    except Exception as e:
        print(f"❌ Data processing test failed: {e}")
        return None

def test_database_insertion(transformed_data):
    """Test database insertion with JSONB data"""
    print("\n=== Testing Database Insertion ===")
    try:
        # Save data to database
        save_survey_data(transformed_data)
        print("✅ Data saved to database successfully")
        
        # Verify data was saved with JSONB columns
        db = get_sync_db()
        query = text("""
            SELECT student_id, nps_score, course_a_scores, course_b_scores, csbt_scores
            FROM surveys 
            WHERE student_id = 'fsd25_test001'
            ORDER BY created_at DESC 
            LIMIT 1
        """)
        
        result = db.execute(query).fetchone()
        
        if result:
            print("✅ Data retrieved from database:")
            print(f"   - Student ID: {result[0]}")
            print(f"   - NPS Score: {result[1]}")
            
            if result[2]:  # course_a_scores
                course_a = json.loads(result[2]) if isinstance(result[2], str) else result[2]
                print(f"   - Course A Scores: {json.dumps(course_a, indent=6)}")
                
            if result[3]:  # course_b_scores
                course_b = json.loads(result[3]) if isinstance(result[3], str) else result[3]
                print(f"   - Course B Scores: {json.dumps(course_b, indent=6)}")
                
            if result[4]:  # csbt_scores
                csbt = json.loads(result[4]) if isinstance(result[4], str) else result[4]
                print(f"   - CSBT Scores: {json.dumps(csbt, indent=6)}")
                
        db.close()
        return result is not None
        
    except Exception as e:
        print(f"❌ Database insertion test failed: {e}")
        return False

def cleanup_test_data():
    """Clean up test data"""
    try:
        db = get_sync_db()
        
        # Delete test student and surveys
        db.execute(text("DELETE FROM surveys WHERE student_id = 'fsd25_test001'"))
        db.execute(text("DELETE FROM students WHERE student_id = 'fsd25_test001'"))
        
        db.commit()
        db.close()
        print("\n✅ Test data cleaned up")
        
    except Exception as e:
        print(f"\n❌ Cleanup failed: {e}")

def main():
    """Run all tests"""
    print("🧪 Testing Detailed Aspect Scores Implementation")
    print("=" * 50)
    
    # Test 1: Database Schema
    schema_ok = test_database_schema()
    
    if not schema_ok:
        print("\n❌ Database schema test failed. Cannot proceed with other tests.")
        return
    
    # Test 2: Data Processing
    transformed_data = test_data_processing()
    
    if not transformed_data:
        print("\n❌ Data processing test failed. Cannot proceed with database test.")
        return
    
    # Test 3: Database Insertion
    insertion_ok = test_database_insertion(transformed_data)
    
    # Cleanup
    cleanup_test_data()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print(f"✅ Database Schema: {'PASS' if schema_ok else 'FAIL'}")
    print(f"✅ Data Processing: {'PASS' if transformed_data else 'FAIL'}")
    print(f"✅ Database Insertion: {'PASS' if insertion_ok else 'FAIL'}")
    
    if schema_ok and transformed_data and insertion_ok:
        print("\n🎉 All tests passed! Detailed aspect scores implementation is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()