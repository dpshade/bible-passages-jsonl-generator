#!/usr/bin/env python3
"""
Test script to verify the spacing fix works.
"""

import sys
import os
sys.path.append('src')

from scraper import EnduringWordScraper
import json

def test_spacing_fix():
    """Test the spacing fix on a single chapter."""
    scraper = EnduringWordScraper()

    # Test with Genesis 1 (we know this has spacing issues)
    print("Testing spacing fix with Genesis 1...")
    passages = scraper.process_chapter('genesis', 1)

    if passages:
        # Print first few passages to check spacing
        for i, passage in enumerate(passages[:3]):
            print(f"\n=== Passage {i+1} ===")
            print(f"ID: {passage['id']}")
            print(f"Text: {passage['text'][:200]}...")

            # Check for common spacing issues
            text = passage['text']
            issues = []
            if 'darknesswas' in text.lower():
                issues.append("'darknesswas' found")
            if 'thatgod' in text.lower():
                issues.append("'thatgod' found")
            if 'whichthey' in text.lower():
                issues.append("'whichthey' found")
            if 'whenwere' in text.lower():
                issues.append("'whenwere' found")

            if issues:
                print(f"SPACING ISSUES FOUND: {', '.join(issues)}")
            else:
                print("No obvious spacing issues detected!")
    else:
        print("No passages found!")

if __name__ == "__main__":
    test_spacing_fix()