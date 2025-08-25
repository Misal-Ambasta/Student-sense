#!/usr/bin/env python3
"""
Script to test the segmentation analysis endpoint
"""

import requests
import json
from loguru import logger

def test_segmentation_endpoint():
    """Test the segmentation analysis endpoint"""
    try:
        url = "http://localhost:8000/api/chat/query"
        payload = {
            "query": "Compare performance between working professionals and fresh graduates",
            "auto_classify": True,
            "response_format": "segmentation_analysis"
        }
        headers = {
            "Content-Type": "application/json"
        }
        
        logger.info(f"Testing segmentation endpoint: {url}")
        logger.info(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        
        logger.info(f"Response status code: {response.status_code}")
        logger.info(f"Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                response_data = response.json()
                logger.info("Response data:")
                logger.info(json.dumps(response_data, indent=2))
                
                # Check if Working Professional data is present
                if 'demographic_analysis' in response_data:
                    demo_analysis = response_data['demographic_analysis']
                    logger.info("\n=== DEMOGRAPHIC ANALYSIS RESULTS ===")
                    
                    for demo_type, data in demo_analysis.items():
                        logger.info(f"\n{demo_type}:")
                        if isinstance(data, dict):
                            for key, value in data.items():
                                logger.info(f"  {key}: {value}")
                        else:
                            logger.info(f"  {data}")
                    
                    # Specifically check Working Professional
                    if 'Working Professional' in demo_analysis:
                        wp_data = demo_analysis['Working Professional']
                        logger.info(f"\n✓ Working Professional data found: {wp_data}")
                        if 'sample_size' in wp_data and wp_data['sample_size'] > 0:
                            logger.info("✓ Working Professional sample size > 0 - Issue FIXED!")
                        else:
                            logger.warning("⚠ Working Professional still shows 0 sample size")
                    else:
                        logger.warning("⚠ Working Professional not found in demographic analysis")
                else:
                    logger.warning("No demographic_analysis found in response")
                    
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.info(f"Raw response text: {response.text}")
        else:
            logger.error(f"Request failed with status {response.status_code}")
            logger.error(f"Response text: {response.text}")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Request failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    test_segmentation_endpoint()