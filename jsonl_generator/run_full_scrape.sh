#!/bin/bash
#
# Launch script for full Bible scraping
# Creates complete Bible passage dataset with checkpoints
#

echo "🚀 BIBLE PASSAGES SCRAPER"
echo "========================="
echo "Starting complete Bible scraping with book-by-book checkpoints"
echo

# Activate virtual environment
if [ -d ".venv" ]; then
    echo "📦 Activating virtual environment..."
    source .venv/bin/activate
else
    echo "❌ Virtual environment not found. Please run:"
    echo "   python -m venv .venv"
    echo "   source .venv/bin/activate"
    echo "   pip install requests beautifulsoup4 tiktoken"
    exit 1
fi

# Change to src directory
cd src

# Check dependencies
echo "🔍 Checking dependencies..."
python -c "import requests, bs4, tiktoken; print('✅ All dependencies found')" || {
    echo "❌ Missing dependencies. Installing..."
    pip install requests beautifulsoup4 tiktoken
}

# Clean previous partial runs if requested
if [ "$1" = "--clean" ]; then
    echo "🧹 Cleaning previous output..."
    rm -rf ../output/books/*.jsonl
    rm -f ../output/bible_complete.jsonl
    rm -f ../output/scrape_summary.json
fi

# Show disk space
echo "💾 Available disk space:"
df -h . | tail -1

echo
echo "🎯 STARTING FULL BIBLE SCRAPE"
echo "=============================="
echo "⏰ Estimated time: 3-6 hours"
echo "📊 Expected output: ~30,000 passages"
echo "💾 Expected size: ~300MB"
echo "📁 Output directory: ../output/"
echo "📋 Book checkpoints: ../output/books/"
echo

# Start the scraping
python bible_scraper.py

# Check results
if [ -f "../output/bible_complete.jsonl" ]; then
    echo
    echo "🎉 SUCCESS! Bible scraping completed"
    echo "======================================"

    # Show statistics
    echo "📊 Final Statistics:"
    echo "   Individual books: $(ls ../output/books/*.jsonl | wc -l)"
    echo "   Total passages: $(wc -l < ../output/bible_complete.jsonl)"
    echo "   Combined file size: $(ls -lh ../output/bible_complete.jsonl | awk '{print $5}')"
    echo "   Summary: ../output/scrape_summary.json"

    echo
    echo "✅ Ready for embedding and semantic search!"

else
    echo
    echo "❌ Scraping may have failed or been interrupted"
    echo "   Check individual book files in ../output/books/"
    echo "   Re-run to resume from where it left off"
fi