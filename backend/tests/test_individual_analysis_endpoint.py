#!/usr/bin/env python3
"""
Script to test the individual analysis endpoint with the fixed ChromaDB data
"""

import asyncio
import json
from loguru import logger
from routers.chat import process_query
from vector_store import get_chroma_manager

async def test_individual_analysis_endpoint():
    """Test the individual analysis endpoint"""
    try:
        # Test with student fsd25_08007 who we know has detailed scores
        test_student = "fsd25_08007"
        query = f"Analyze student {test_student} performance and provide detailed breakdown"
        
        logger.info(f"Testing individual analysis for student: {test_student}")
        logger.info(f"Query: {query}")
        
        # Call the process_query function directly
        test_session_id = "test_session_123"
        response = await process_query(
            query=query,
            session_id=test_session_id,
            student_id=test_student,
            response_format="individual_analysis"
        )
        
        logger.info(f"Response type: {type(response)}")
        logger.info(f"Response keys: {response.keys() if isinstance(response, dict) else 'Not a dict'}")
        
        # Check if response contains the expected structure
        if isinstance(response, dict):
            if 'response' in response:
                analysis_data = response['response']
                logger.info(f"Analysis data type: {type(analysis_data)}")
                
                # Try to parse as JSON if it's a string
                if isinstance(analysis_data, str):
                    try:
                        parsed_analysis = json.loads(analysis_data)
                        logger.info("✓ Successfully parsed analysis as JSON")
                        logger.info(f"Parsed keys: {parsed_analysis.keys() if isinstance(parsed_analysis, dict) else 'Not a dict'}")
                        
                        # Check for key fields
                        if isinstance(parsed_analysis, dict):
                            student_profile = parsed_analysis.get('student_profile', {})
                            journey_overview = parsed_analysis.get('journey_overview', {})
                            detailed_breakdown = parsed_analysis.get('detailed_aspect_breakdown', {})
                            
                            logger.info(f"Student Profile: {student_profile}")
                            logger.info(f"Journey Overview: {journey_overview}")
                            logger.info(f"Detailed Breakdown keys: {detailed_breakdown.keys() if isinstance(detailed_breakdown, dict) else 'Not available'}")
                            
                            # Check if we have detailed scores instead of "Unknown"
                            course_a_performance = journey_overview.get('course_a_performance', 'Not found')
                            course_b_performance = journey_overview.get('course_b_performance', 'Not found')
                            csbt_readiness = journey_overview.get('csbt_readiness', 'Not found')
                            
                            logger.info(f"Course A Performance: {course_a_performance}")
                            logger.info(f"Course B Performance: {course_b_performance}")
                            logger.info(f"CSBT Readiness: {csbt_readiness}")
                            
                            # Check if any of these contain "Unknown"
                            has_unknown = any([
                                'Unknown' in str(course_a_performance),
                                'Unknown' in str(course_b_performance),
                                'Unknown' in str(csbt_readiness)
                            ])
                            
                            if has_unknown:
                                logger.warning("✗ PROBLEM: Still contains 'Unknown' values")
                            else:
                                logger.info("✓ SUCCESS: No 'Unknown' values found in key fields")
                                
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse analysis as JSON: {e}")
                        logger.info(f"Raw analysis data: {analysis_data[:500]}...")
                        
                elif isinstance(analysis_data, dict):
                    logger.info("Analysis data is already a dictionary")
                    logger.info(f"Keys: {analysis_data.keys()}")
                    
            if 'confidence' in response:
                logger.info(f"Confidence score: {response['confidence']}")
                
        else:
            logger.warning(f"Unexpected response format: {response}")
            
    except Exception as e:
        logger.error(f"Error testing individual analysis: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(test_individual_analysis_endpoint())