#!/usr/bin/env python3
"""
Pre-flight readiness check for full Bible scraping.
Validates configuration, estimates timing, and checks rate limits.
"""

import time
import requests
from datetime import datetime, timedelta
from bible_scraper import BibleScraper
from osis_mapping import get_all_books, BOOK_NAMES


def test_rate_limiting():
    """Test current rate limiting and server response."""
    print("🔄 RATE LIMITING TEST")
    print("-" * 40)

    scraper = BibleScraper()
    base_url = scraper.scraper.base_url

    print(f"Testing server response times for: {base_url}")

    # Test a few requests to gauge response time
    test_urls = [
        "genesis-1/",
        "matthew-1/",
        "revelation-1/"
    ]

    response_times = []

    for url in test_urls:
        start_time = time.time()
        try:
            response = scraper.scraper.session.get(base_url + url)
            response.raise_for_status()
            elapsed = time.time() - start_time
            response_times.append(elapsed)
            print(f"  {url:<15} | {elapsed:.2f}s | {response.status_code}")
            time.sleep(1)  # Current rate limit
        except Exception as e:
            print(f"  {url:<15} | ERROR: {e}")
            return False

    avg_response = sum(response_times) / len(response_times)
    print(f"\nAverage response time: {avg_response:.2f}s")
    print(f"Current rate limit: 1.0s between requests")
    print(f"Effective request rate: {1/(avg_response + 1.0):.2f} requests/second")

    if avg_response > 5:
        print("⚠️  WARNING: Server responses are slow")
        return False

    print("✅ Rate limiting looks good")
    return True


def estimate_full_bible_time():
    """Estimate time for full Bible scraping."""
    print("\n⏰ TIME ESTIMATION")
    print("-" * 40)

    books = get_all_books()

    # Estimate chapters per book (rough averages)
    chapter_estimates = {
        # Large books
        'psalm': 150, 'isaiah': 66, 'jeremiah': 52, 'ezekiel': 48,
        'genesis': 50, 'exodus': 40, 'leviticus': 27, 'numbers': 36, 'deuteronomy': 34,
        '1-chronicles': 29, '2-chronicles': 36, 'matthew': 28, 'luke': 24, 'acts': 28,

        # Medium books (10-25 chapters)
        'joshua': 24, 'judges': 21, '1-samuel': 31, '2-samuel': 24,
        '1-kings': 22, '2-kings': 25, 'ezra': 10, 'nehemiah': 13,
        'job': 42, 'proverbs': 31, 'ecclesiastes': 12, 'daniel': 12,
        'hosea': 14, 'zechariah': 14, 'john': 21, 'romans': 16,
        '1-corinthians': 16, '2-corinthians': 13, 'hebrews': 13,

        # Small books (1-9 chapters)
        'ruth': 4, 'esther': 10, 'lamentations': 5, 'joel': 3,
        'amos': 9, 'jonah': 4, 'micah': 7, 'nahum': 3, 'habakkuk': 3,
        'zephaniah': 3, 'haggai': 2, 'malachi': 4, 'mark': 16,
        'galatians': 6, 'ephesians': 6, 'philippians': 4, 'colossians': 4,
        '1-thessalonians': 5, '2-thessalonians': 3, '1-timothy': 6,
        '2-timothy': 4, 'titus': 3, 'philemon': 1, 'james': 5,
        '1-peter': 5, '2-peter': 3, '1-john': 5, '2-john': 1,
        '3-john': 1, 'jude': 1, 'revelation': 22
    }

    total_chapters = 0
    for book in books:
        chapters = chapter_estimates.get(book, 20)  # Default to 20 if unknown
        total_chapters += chapters

    print(f"Total books: {len(books)}")
    print(f"Estimated total chapters: {total_chapters}")

    # Time calculations
    time_per_chapter = 1.5  # Request time + rate limit + processing
    time_per_book = 5       # Book overhead (saving, stats, etc.)

    chapter_time = total_chapters * time_per_chapter
    book_time = len(books) * time_per_book
    total_time_seconds = chapter_time + book_time

    total_time = timedelta(seconds=total_time_seconds)

    print(f"\nTime estimates:")
    print(f"  Per chapter: {time_per_chapter}s")
    print(f"  Per book overhead: {time_per_book}s")
    print(f"  Total chapter time: {chapter_time/60:.1f} minutes")
    print(f"  Total book overhead: {book_time/60:.1f} minutes")
    print(f"  ESTIMATED TOTAL TIME: {total_time}")

    # Conservative estimate (add 50% buffer)
    conservative_time = timedelta(seconds=total_time_seconds * 1.5)
    print(f"  Conservative estimate: {conservative_time}")

    return total_time, conservative_time


def check_disk_space():
    """Check available disk space."""
    print("\n💾 DISK SPACE CHECK")
    print("-" * 40)

    import shutil
    import os

    # Check current directory space
    total, used, free = shutil.disk_usage('.')
    free_gb = free / (1024**3)

    print(f"Available disk space: {free_gb:.2f} GB")

    # Estimate space needed
    # Based on test data: Ruth (4 chapters) = ~57KB
    # Scale up: ~1200 chapters total ≈ 17MB per chapter average
    estimated_size_mb = 1200 * 0.02  # Conservative 20KB per chapter
    estimated_size_gb = estimated_size_mb / 1024

    print(f"Estimated space needed: {estimated_size_gb:.2f} GB")

    if free_gb < estimated_size_gb * 10:  # 10x buffer
        print("⚠️  WARNING: Low disk space")
        return False

    print("✅ Sufficient disk space")
    return True


def check_dependencies():
    """Check all required dependencies."""
    print("\n📦 DEPENDENCY CHECK")
    print("-" * 40)

    try:
        import requests
        import bs4
        import tiktoken
        from chunker import TextChunker
        from osis_mapping import get_all_books
        from bible_scraper import BibleScraper

        print("✅ All dependencies available")

        # Test chunker
        chunker = TextChunker()
        tokens = chunker.count_tokens("Test text")
        print(f"✅ Token counting works: {tokens} tokens")

        return True

    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        return False


def main():
    """Run complete readiness check."""
    print("🚀 FULL BIBLE SCRAPING READINESS CHECK")
    print("=" * 80)

    checks = []

    # Run all checks
    checks.append(("Dependencies", check_dependencies()))
    checks.append(("Rate Limiting", test_rate_limiting()))
    checks.append(("Disk Space", check_disk_space()))

    # Time estimation (always runs)
    total_time, conservative_time = estimate_full_bible_time()

    print("\n" + "=" * 80)
    print("READINESS SUMMARY")
    print("=" * 80)

    all_passed = True
    for check_name, passed in checks:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check_name:<15} | {status}")
        if not passed:
            all_passed = False

    print(f"\nEstimated completion time: {conservative_time}")
    print(f"Estimated completion at: {datetime.now() + conservative_time}")

    if all_passed:
        print("\n🎯 READY FOR FULL BIBLE SCRAPING!")
        print("Run: ./run_full_scrape.sh")
    else:
        print("\n⚠️  ISSUES DETECTED - Fix before proceeding")

    return all_passed


if __name__ == "__main__":
    main()