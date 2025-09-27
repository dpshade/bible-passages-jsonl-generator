#!/usr/bin/env python3
"""
Resume Bible scraping from where it left off.
Checks existing book files and skips completed books.
"""

import os
from pathlib import Path
import sys
sys.path.append('src')
from src.bible_scraper import BibleScraper
from src.osis_mapping import get_all_books, BOOK_NAMES


def get_completed_books():
    """Get list of already completed books."""
    books_dir = Path("output/books")
    if not books_dir.exists():
        return []

    completed = []
    for book_file in books_dir.glob("*.jsonl"):
        book_slug = book_file.stem
        if book_file.stat().st_size > 1000:  # At least 1KB indicates real content
            completed.append(book_slug)

    return completed


def resume_scraping():
    """Resume scraping from where we left off."""
    all_books = get_all_books()
    completed_books = get_completed_books()

    print("📋 BIBLE SCRAPING RESUME")
    print("=" * 50)
    print(f"Total books: {len(all_books)}")
    print(f"Completed: {len(completed_books)}")
    print(f"Remaining: {len(all_books) - len(completed_books)}")

    if completed_books:
        print(f"\n✅ Already completed:")
        for book in completed_books:
            print(f"   - {BOOK_NAMES.get(book, book)}")

    remaining_books = [book for book in all_books if book not in completed_books]

    if not remaining_books:
        print(f"\n🎉 All books completed! Running combine step...")
        scraper = BibleScraper()
        scraper.combine_books()
        return

    print(f"\n🎯 Resuming with {len(remaining_books)} remaining books...")
    print(f"Starting with: {BOOK_NAMES.get(remaining_books[0], remaining_books[0])}")

    # Start scraping remaining books
    scraper = BibleScraper()

    failed_books = []
    for i, book_slug in enumerate(remaining_books, 1):
        try:
            print(f"\n[{len(completed_books) + i:2d}/{len(all_books)}] ", end="")
            stats = scraper.scrape_book(book_slug)

            progress = (len(completed_books) + i) / len(all_books) * 100
            print(f"     Overall progress: {len(completed_books) + i}/{len(all_books)} ({progress:.1f}%)")

        except KeyboardInterrupt:
            print(f"\n⏸️  Interrupted. Progress saved up to {BOOK_NAMES.get(book_slug, book_slug)}")
            print(f"Run this script again to resume from where you left off.")
            return
        except Exception as e:
            print(f"❌ Failed to scrape {BOOK_NAMES.get(book_slug, book_slug)}: {e}")
            failed_books.append((book_slug, str(e)))

    # Create combined file
    print(f"\n🔄 Creating combined file...")
    scraper.combine_books()

    # Show final results
    final_completed = get_completed_books()
    print(f"\n🎉 SCRAPING COMPLETE!")
    print(f"   Total books processed: {len(final_completed)}/66")
    print(f"   Failed books: {len(failed_books)}")

    if failed_books:
        print(f"\n❌ Failed books:")
        for book, error in failed_books:
            print(f"   - {BOOK_NAMES.get(book, book)}: {error}")


if __name__ == "__main__":
    resume_scraping()