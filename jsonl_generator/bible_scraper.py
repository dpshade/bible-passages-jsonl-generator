#!/usr/bin/env python3
"""
Full Bible scraper with book-by-book checkpoint saving.
Creates separate JSONL files for each book as checkpoints.
"""

import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
from scraper import EnduringWordScraper
from osis_mapping import get_all_books, BOOK_NAMES


class BibleScraper:
    def __init__(self, output_dir: str = "output", max_tokens: int = 1800):
        self.scraper = EnduringWordScraper(max_tokens)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.books_dir = self.output_dir / "books"
        self.books_dir.mkdir(exist_ok=True)

    def scrape_book(self, book_slug: str) -> Dict:
        """Scrape all chapters of a single book."""
        book_name = BOOK_NAMES.get(book_slug, book_slug)
        print(f"\nScraping {book_name}...")

        book_passages = []
        chapter = 1
        failed_chapters = 0

        while True:
            try:
                print(f"  Chapter {chapter}...", end=" ")
                passages = self.scraper.process_chapter(book_slug, chapter)

                if not passages:
                    print("(no content)")
                    failed_chapters += 1
                    if failed_chapters >= 3:  # Stop after 3 consecutive failures
                        break
                    chapter += 1
                    continue

                failed_chapters = 0  # Reset counter on success
                book_passages.extend(passages)
                print(f"({len(passages)} entries)")
                chapter += 1

                # Rate limiting - be respectful to the server
                time.sleep(1.0)  # 1 second between chapter requests

            except Exception as e:
                print(f"(error: {e})")
                if "404" in str(e) or "Not Found" in str(e):
                    break
                failed_chapters += 1
                if failed_chapters >= 3:
                    break
                chapter += 1

        # Save book to separate JSONL file
        book_file = self.books_dir / f"{book_slug}.jsonl"
        with open(book_file, 'w', encoding='utf-8') as f:
            for passage in book_passages:
                f.write(json.dumps(passage, ensure_ascii=False) + '\n')

        # Calculate statistics
        stats = {
            'book': book_slug,
            'name': book_name,
            'chapters': chapter - 1,
            'total_entries': len(book_passages),
            'file': str(book_file),
            'timestamp': datetime.now().isoformat()
        }

        # Count by type
        stats['verses'] = sum(1 for p in book_passages if p['type'] == 'verse')
        stats['passages'] = sum(1 for p in book_passages if p['type'] == 'passage')
        stats['chapters_summary'] = sum(1 for p in book_passages if p['type'] == 'chapter')
        stats['chunks'] = sum(1 for p in book_passages if 'chunk_info' in p)

        # Token statistics
        total_tokens = sum(self.scraper.chunker.count_tokens(p['text']) for p in book_passages)
        stats['total_tokens'] = total_tokens
        stats['avg_tokens'] = total_tokens / len(book_passages) if book_passages else 0

        print(f"  ✅ {book_name}: {len(book_passages)} entries in {chapter-1} chapters")
        print(f"     Saved to: {book_file}")

        return stats

    def scrape_all_books(self) -> Dict:
        """Scrape all 66 books of the Bible."""
        books = get_all_books()
        start_time = datetime.now()

        print("BIBLE PASSAGE SCRAPER")
        print("=" * 80)
        print(f"Starting full Bible scrape at {start_time}")
        print(f"Target: {len(books)} books")
        print(f"Output directory: {self.output_dir}")
        print(f"Book checkpoints: {self.books_dir}")
        print("=" * 80)

        all_stats = []
        failed_books = []

        for i, book_slug in enumerate(books, 1):
            try:
                print(f"[{i:2d}/{len(books)}]", end=" ")
                stats = self.scrape_book(book_slug)
                all_stats.append(stats)

                # Progress update
                elapsed = datetime.now() - start_time
                avg_time_per_book = elapsed.total_seconds() / i
                estimated_total = avg_time_per_book * len(books)
                remaining_time = estimated_total - elapsed.total_seconds()

                print(f"     Progress: {i}/{len(books)} ({i/len(books)*100:.1f}%)")
                print(f"     Elapsed: {str(elapsed).split('.')[0]} | Est. remaining: {str(timedelta(seconds=int(remaining_time))).split('.')[0]}")

            except Exception as e:
                print(f"❌ Failed to scrape {BOOK_NAMES.get(book_slug, book_slug)}: {e}")
                failed_books.append((book_slug, str(e)))

        # Create combined file from individual books
        self.combine_books()

        # Save summary statistics
        self.save_summary(all_stats, failed_books, start_time)

        return {
            'stats': all_stats,
            'failed': failed_books,
            'total_time': datetime.now() - start_time
        }

    def combine_books(self):
        """Combine all individual book files into a single JSONL."""
        combined_file = self.output_dir / "bible_complete.jsonl"
        print(f"\nCombining all books into {combined_file}...")

        total_entries = 0
        with open(combined_file, 'w', encoding='utf-8') as outfile:
            for book_file in sorted(self.books_dir.glob("*.jsonl")):
                book_entries = 0
                with open(book_file, 'r', encoding='utf-8') as infile:
                    for line in infile:
                        outfile.write(line)
                        book_entries += 1
                        total_entries += 1

                print(f"  Added {book_file.stem}: {book_entries} entries")

        print(f"✅ Combined file created: {total_entries:,} total entries")

    def save_summary(self, all_stats: List[Dict], failed_books: List, start_time: datetime):
        """Save summary statistics."""
        end_time = datetime.now()
        total_time = end_time - start_time

        summary = {
            'scrape_info': {
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'total_time': str(total_time),
                'books_attempted': len(all_stats) + len(failed_books),
                'books_successful': len(all_stats),
                'books_failed': len(failed_books)
            },
            'overall_stats': {
                'total_entries': sum(s['total_entries'] for s in all_stats),
                'total_verses': sum(s['verses'] for s in all_stats),
                'total_passages': sum(s['passages'] for s in all_stats),
                'total_chapters': sum(s['chapters_summary'] for s in all_stats),
                'total_chunks': sum(s['chunks'] for s in all_stats),
                'total_tokens': sum(s['total_tokens'] for s in all_stats)
            },
            'book_stats': all_stats,
            'failed_books': failed_books
        }

        summary_file = self.output_dir / "scrape_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        print(f"\n" + "=" * 80)
        print("SCRAPING COMPLETE!")
        print("=" * 80)
        print(f"Total time: {total_time}")
        print(f"Successful books: {len(all_stats)}/66")
        print(f"Total entries: {summary['overall_stats']['total_entries']:,}")
        print(f"Total tokens: {summary['overall_stats']['total_tokens']:,}")
        print(f"Summary saved to: {summary_file}")

        if failed_books:
            print(f"\nFailed books ({len(failed_books)}):")
            for book, error in failed_books:
                print(f"  - {BOOK_NAMES.get(book, book)}: {error}")


def main():
    """Main entry point."""
    import sys

    output_dir = "output"
    max_tokens = 1800

    if len(sys.argv) > 1:
        output_dir = sys.argv[1]
    if len(sys.argv) > 2:
        max_tokens = int(sys.argv[2])

    scraper = BibleScraper(output_dir, max_tokens)
    results = scraper.scrape_all_books()

    return results


if __name__ == "__main__":
    main()