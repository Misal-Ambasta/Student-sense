#!/usr/bin/env python3
"""
Test script to verify that the PromptTemplate fixes have resolved the JSON formatting issues.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from langchain.prompts import PromptTemplate
from llm_integration import MultiLLMManager

def test_individual_analysis_template():
    """Test that individual analysis template can be created without errors."""
    try:
        llm_manager = MultiLLMManager()
        template = llm_manager.rag_templates["individual_analysis"]
        print("✓ Individual analysis template created successfully")
        
        # Test formatting with sample data
        formatted = template.format(
            context="Sample context data",
            question="Sample question"
        )
        print("✓ Individual analysis template formatted successfully")
        return True
    except Exception as e:
        print(f"✗ Individual analysis template failed: {e}")
        return False

def test_weekly_report_template():
    """Test that weekly report template can be created without errors."""
    try:
        llm_manager = MultiLLMManager()
        template = llm_manager.rag_templates["weekly_report"]
        print("✓ Weekly report template created successfully")
        
        # Test formatting with sample data
        formatted = template.format(
            context="Sample context data",
            question="Sample question"
        )
        print("✓ Weekly report template formatted successfully")
        return True
    except Exception as e:
        print(f"✗ Weekly report template failed: {e}")
        return False

def test_segmentation_analysis_template():
    """Test that segmentation analysis template can be created without errors."""
    try:
        llm_manager = MultiLLMManager()
        template = llm_manager.rag_templates["segmentation_analysis"]
        print("✓ Segmentation analysis template created successfully")
        
        # Test formatting with sample data
        formatted = template.format(
            context="Sample context data",
            question="Sample question"
        )
        print("✓ Segmentation analysis template formatted successfully")
        return True
    except Exception as e:
        print(f"✗ Segmentation analysis template failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing PromptTemplate fixes...\n")
    
    results = []
    results.append(test_individual_analysis_template())
    results.append(test_weekly_report_template())
    results.append(test_segmentation_analysis_template())
    
    print(f"\nResults: {sum(results)}/{len(results)} tests passed")
    
    if all(results):
        print("\n🎉 All template fixes are working correctly!")
        sys.exit(0)
    else:
        print("\n❌ Some templates still have issues.")
        sys.exit(1)