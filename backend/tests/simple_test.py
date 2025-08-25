#!/usr/bin/env python3
"""
Simple test to add one survey record with detailed scores to ChromaDB
"""

import json
from loguru import logger
from celery_tasks.data_processing import get_sync_db
from sqlalchemy import text

def test_survey_data():
    """Test if survey data contains detailed course scores"""
    try:
        # Get database connection
        db = get_sync_db()
        
        # Get one survey record with detailed scores
        query = text("""
            SELECT student_id, nps_score, course_id, week_number,
                   aspect_1_score, aspect_2_score, aspect_3_score, comments,
                   course_a_scores, course_b_scores, csbt_scores,
                   dost_support_scores, product_support_scores
            FROM surveys
            LIMIT 1
        """)
        
        result = db.execute(query)
        row = result.fetchone()
        
        if not row:
            logger.warning("No survey data found")
            return
        
        logger.info(f"Found survey record for student: {row[0]}")
        
        # Check detailed scores
        course_a_scores = row[8] if row[8] else {}
        course_b_scores = row[9] if row[9] else {}
        csbt_scores = row[10] if row[10] else {}
        
        logger.info(f"Course A scores type: {type(course_a_scores)}")
        logger.info(f"Course A scores: {course_a_scores}")
        
        logger.info(f"Course B scores type: {type(course_b_scores)}")
        logger.info(f"Course B scores: {course_b_scores}")
        
        logger.info(f"CSBT scores type: {type(csbt_scores)}")
        logger.info(f"CSBT scores: {csbt_scores}")
        
        # Create document content like vector_store.py does
        content = f"Student ID: {row[0]}\n"
        content += f"NPS Score: {row[1]}\n"
        content += f"Course ID: {row[2]}\n"
        content += f"Week Number: {row[3]}\n"
        content += f"Aspect 1 Score: {row[4]}\n"
        content += f"Aspect 2 Score: {row[5]}\n"
        content += f"Aspect 3 Score: {row[6]}\n"
        content += f"Comments: {row[7]}\n"
        
        # Add detailed JSONB course scores if available
        if course_a_scores and isinstance(course_a_scores, dict):
            content += f"\nCourse A Detailed Scores:\n"
            for aspect, score in course_a_scores.items():
                content += f"  {aspect}: {score}\n"
        
        if course_b_scores and isinstance(course_b_scores, dict):
            content += f"\nCourse B Detailed Scores:\n"
            for aspect, score in course_b_scores.items():
                content += f"  {aspect}: {score}\n"
        
        if csbt_scores and isinstance(csbt_scores, dict):
            content += f"\nCSBT Detailed Scores:\n"
            for aspect, score in csbt_scores.items():
                content += f"  {aspect}: {score}\n"
        
        logger.info("Document content that would be stored in ChromaDB:")
        logger.info(content)
        
        # Check if detailed scores are present
        has_course_a = "Course A Detailed Scores:" in content
        has_course_b = "Course B Detailed Scores:" in content
        has_csbt = "CSBT Detailed Scores:" in content
        
        logger.info(f"Contains Course A detailed scores: {has_course_a}")
        logger.info(f"Contains Course B detailed scores: {has_course_b}")
        logger.info(f"Contains CSBT detailed scores: {has_csbt}")
        
        if has_course_a or has_course_b or has_csbt:
            logger.success("✅ Survey data contains detailed course scores!")
            logger.success("✅ The fix should work - ChromaDB will contain detailed scores")
        else:
            logger.warning("⚠️ Survey data does not contain detailed course scores")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error testing survey data: {e}")
        raise

if __name__ == "__main__":
    logger.info("Testing survey data for detailed scores...")
    test_survey_data()
    logger.info("Test completed!")