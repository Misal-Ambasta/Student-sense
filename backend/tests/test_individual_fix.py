#!/usr/bin/env python3
"""
Simple test script to check individual analysis data retrieval
"""

import asyncio
import json
from loguru import logger
from celery_tasks.data_processing import get_sync_db
from sqlalchemy import text

def check_student_demographic_data():
    """Check what demographic data exists for student fsd25_08008"""
    try:
        # Get database connection
        db = get_sync_db()
        
        target_student = "fsd25_08008"
        logger.info(f"Checking demographic data for {target_student}")
        
        # Check demographics table
        demographics_query = text("""
            SELECT student_id, demographic_type, current_grade, attendance_rate
            FROM demographics
            WHERE student_id = :student_id
        """)
        
        result = db.execute(demographics_query, {"student_id": target_student})
        demographics = result.fetchall()
        
        logger.info(f"Found {len(demographics)} demographic records for {target_student}")
        
        for demo in demographics:
            logger.info(f"  Student: {demo[0]}")
            logger.info(f"  Demographic Type: {demo[1]}")
            logger.info(f"  Current Grade: {demo[2]}")
            logger.info(f"  Attendance Rate: {demo[3]}")
        
        # Check survey data with detailed scores
        survey_query = text("""
            SELECT student_id, course_a_scores, course_b_scores, csbt_scores,
                   aspect_1_score, aspect_2_score, aspect_3_score
            FROM surveys
            WHERE student_id = :student_id
            ORDER BY timestamp DESC
            LIMIT 1
        """)
        
        result = db.execute(survey_query, {"student_id": target_student})
        survey = result.fetchone()
        
        if survey:
            logger.info(f"\nSurvey data for {target_student}:")
            logger.info(f"  Course A Scores: {survey[1]}")
            logger.info(f"  Course B Scores: {survey[2]}")
            logger.info(f"  CSBT Scores: {survey[3]}")
            logger.info(f"  Aspect 1 Score: {survey[4]}")
            logger.info(f"  Aspect 2 Score: {survey[5]}")
            logger.info(f"  Aspect 3 Score: {survey[6]}")
            
            # Calculate averages from detailed scores
            if survey[1]:  # course_a_scores
                course_a_avg = sum(survey[1].values()) / len(survey[1]) if survey[1] else 0
                logger.info(f"  Course A Average: {course_a_avg:.2f}")
            
            if survey[2]:  # course_b_scores
                course_b_avg = sum(survey[2].values()) / len(survey[2]) if survey[2] else 0
                logger.info(f"  Course B Average: {course_b_avg:.2f}")
            
            if survey[3]:  # csbt_scores
                csbt_avg = sum(survey[3].values()) / len(survey[3]) if survey[3] else 0
                logger.info(f"  CSBT Average: {csbt_avg:.2f}")
        else:
            logger.warning(f"No survey data found for {target_student}")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error checking student data: {e}")
        raise

if __name__ == "__main__":
    check_student_demographic_data()