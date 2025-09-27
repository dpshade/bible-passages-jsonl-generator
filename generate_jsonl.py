#!/usr/bin/env python3
"""
Bible Passages JSONL Generator

Main entry point for generating JSONL files of Bible passages with commentary.
This script creates structured JSONL datasets from biblical text and commentary.
"""

import sys
import os
from pathlib import Path

# Add the jsonl_generator directory to the path
sys.path.insert(0, str(Path(__file__).parent / "jsonl_generator"))

from bible_scraper import BibleScraper

def main():
    """Generate JSONL files of Bible passages."""
    print("Bible Passages JSONL Generator")
    print("=" * 50)

    # Default settings
    output_dir = "output"
    max_tokens = 1800

    # Parse command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] in ["-h", "--help"]:
            print_help()
            return
        output_dir = sys.argv[1]

    if len(sys.argv) > 2:
        try:
            max_tokens = int(sys.argv[2])
        except ValueError:
            print(f"Error: max_tokens must be an integer, got '{sys.argv[2]}'")
            return 1

    print(f"Output directory: {output_dir}")
    print(f"Max tokens per entry: {max_tokens}")
    print()

    # Create and run the scraper
    scraper = BibleScraper(output_dir, max_tokens)
    results = scraper.scrape_all_books()

    print("\nGeneration complete!")
    return 0

def print_help():
    """Print help message."""
    help_text = """
Bible Passages JSONL Generator

Usage: python generate_jsonl.py [output_dir] [max_tokens]

Arguments:
  output_dir    Directory to save JSONL files (default: output)
  max_tokens    Maximum tokens per entry (default: 1800)

Options:
  -h, --help    Show this help message

Examples:
  python generate_jsonl.py                    # Use defaults
  python generate_jsonl.py data/              # Custom output directory
  python generate_jsonl.py data/ 2000         # Custom directory and token limit

Output:
  - Individual book JSONL files in output/books/
  - Combined bible_complete.jsonl file
  - Summary statistics in scrape_summary.json
"""
    print(help_text)

if __name__ == "__main__":
    sys.exit(main())