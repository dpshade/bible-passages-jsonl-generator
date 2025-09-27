#!/usr/bin/env python3
"""
Test the scraper on random chapters throughout the Bible to ensure
it works correctly across different book structures and commentary styles.
"""

import json
from scrape_enduring_word_v2 import EnduringWordScraper
from osis_mapping import BOOK_NAMES

def test_random_chapters():
    """Test scraper on a diverse set of Bible chapters."""

    # Diverse test chapters from different parts of the Bible
    test_chapters = [
        # Old Testament - Law
        ("exodus", 20),       # Ten Commandments
        ("leviticus", 16),    # Day of Atonement
        ("deuteronomy", 6),   # Shema

        # Old Testament - History
        ("joshua", 1),        # Joshua's commission
        ("1-samuel", 17),     # David and Goliath
        ("1-kings", 18),      # Elijah and prophets of Baal

        # Old Testament - Poetry/Wisdom
        ("job", 38),          # God speaks to Job
        ("psalm", 23),        # The Lord is my shepherd
        ("proverbs", 31),     # Virtuous woman
        ("ecclesiastes", 3),  # A time for everything

        # Old Testament - Prophets
        ("isaiah", 53),       # Suffering servant
        ("jeremiah", 31),     # New covenant
        ("ezekiel", 37),      # Valley of dry bones
        ("daniel", 3),        # Fiery furnace
        ("jonah", 2),         # Jonah's prayer

        # New Testament - Gospels
        ("luke", 15),         # Parables of the lost
        ("john", 14),         # Jesus comforts disciples

        # New Testament - Acts/Epistles
        ("acts", 2),          # Pentecost
        ("romans", 8),        # Life in the Spirit
        ("1-corinthians", 13), # Love chapter
        ("ephesians", 6),     # Armor of God
        ("philippians", 2),   # Christ's humility
        ("hebrews", 11),      # Faith hall of fame
        ("james", 1),         # Trials and temptations
        ("1-peter", 2),       # Living stones

        # New Testament - Revelation
        ("revelation", 21),   # New heaven and earth
    ]

    scraper = EnduringWordScraper()
    all_results = []

    print("TESTING RANDOM BIBLE CHAPTERS")
    print("=" * 80)
    print(f"Testing {len(test_chapters)} chapters across the Bible...")
    print()

    failed_chapters = []

    for i, (book_slug, chapter) in enumerate(test_chapters, 1):
        book_name = BOOK_NAMES.get(book_slug, book_slug)
        print(f"[{i:2d}/{len(test_chapters)}] Testing {book_name} {chapter}...")

        try:
            passages = scraper.process_chapter(book_slug, chapter)

            if not passages:
                print(f"  ❌ FAILED: No passages found")
                failed_chapters.append((book_slug, chapter, "No passages"))
                continue

            # Analyze the results
            verse_count = sum(1 for p in passages if p['type'] == 'verse')
            passage_count = sum(1 for p in passages if p['type'] == 'passage')
            chapter_count = sum(1 for p in passages if p['type'] == 'chapter')
            chunked_count = sum(1 for p in passages if 'chunk_info' in p)

            total_tokens = sum(scraper.chunker.count_tokens(p['text']) for p in passages)

            print(f"  ✅ SUCCESS: {len(passages)} entries")
            print(f"     Types: {verse_count} verses, {passage_count} passages, {chapter_count} chapters")
            if chunked_count > 0:
                print(f"     Chunked: {chunked_count} entries")
            print(f"     Tokens: {total_tokens:,} total")

            # Store results for detailed analysis
            all_results.append({
                'book': book_slug,
                'chapter': chapter,
                'passages': passages,
                'stats': {
                    'total_entries': len(passages),
                    'verses': verse_count,
                    'passages': passage_count,
                    'chapters': chapter_count,
                    'chunked': chunked_count,
                    'total_tokens': total_tokens
                }
            })

        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            failed_chapters.append((book_slug, chapter, str(e)))

    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    successful = len(all_results)
    total = len(test_chapters)

    print(f"Successful: {successful}/{total} ({successful/total*100:.1f}%)")

    if failed_chapters:
        print(f"\nFailed chapters:")
        for book, ch, error in failed_chapters:
            book_name = BOOK_NAMES.get(book, book)
            print(f"  - {book_name} {ch}: {error}")

    # Save detailed results
    output_file = "test_random_chapters.jsonl"
    with open(output_file, 'w', encoding='utf-8') as f:
        for result in all_results:
            for passage in result['passages']:
                f.write(json.dumps(passage, ensure_ascii=False) + '\n')

    print(f"\nDetailed results saved to: {output_file}")

    # Overall statistics
    if all_results:
        total_entries = sum(r['stats']['total_entries'] for r in all_results)
        total_tokens = sum(r['stats']['total_tokens'] for r in all_results)
        avg_tokens_per_entry = total_tokens / total_entries if total_entries > 0 else 0

        print(f"\nOverall Statistics:")
        print(f"  Total entries: {total_entries:,}")
        print(f"  Total tokens: {total_tokens:,}")
        print(f"  Average tokens per entry: {avg_tokens_per_entry:.1f}")

        # Check for any entries over token limit
        over_limit = []
        for result in all_results:
            for passage in result['passages']:
                tokens = scraper.chunker.count_tokens(passage['text'])
                if tokens > 1800:
                    over_limit.append((passage['id'], tokens))

        if over_limit:
            print(f"\n⚠️  WARNING: {len(over_limit)} entries exceed 1800 token limit:")
            for entry_id, tokens in over_limit[:5]:  # Show first 5
                print(f"    {entry_id}: {tokens} tokens")
        else:
            print(f"\n✅ All entries within 1800 token limit")

    return all_results, failed_chapters


def detailed_content_check():
    """Check a few specific passages to ensure we're getting complete commentary."""

    print("\n" + "=" * 80)
    print("DETAILED CONTENT VERIFICATION")
    print("=" * 80)

    # Test some well-known passages with rich commentary
    test_cases = [
        ("psalm", 23),      # Psalm 23 - should have rich commentary
        ("john", 3),        # John 3 - includes John 3:16
        ("romans", 8),      # Romans 8 - dense theological content
    ]

    scraper = EnduringWordScraper()

    for book_slug, chapter in test_cases:
        book_name = BOOK_NAMES.get(book_slug, book_slug)
        print(f"\nDETAILED CHECK: {book_name} {chapter}")
        print("-" * 60)

        passages = scraper.process_chapter(book_slug, chapter)

        if not passages:
            print("❌ No passages found")
            continue

        # Show first passage in detail
        first_passage = passages[0]
        print(f"Sample passage: {first_passage['id']}")
        print(f"Type: {first_passage['type']}")
        print(f"Tokens: {scraper.chunker.count_tokens(first_passage['text'])}")

        if 'verse_text' in first_passage:
            print(f"\nVerse text ({len(first_passage['verse_text'])} chars):")
            print(first_passage['verse_text'][:200] + "..." if len(first_passage['verse_text']) > 200 else first_passage['verse_text'])

        print(f"\nFull content preview ({len(first_passage['text'])} chars):")
        print(first_passage['text'][:500] + "..." if len(first_passage['text']) > 500 else first_passage['text'])

        # Check if we have commentary vs just verse text
        text_parts = first_passage['text'].split(' | ')
        passage_parts = [p for p in text_parts if p.startswith('PASSAGE:')]
        commentary_parts = [p for p in text_parts if p.startswith('COMMENTARY:')]

        print(f"\nContent analysis:")
        print(f"  - Passage sections: {len(passage_parts)}")
        print(f"  - Commentary sections: {len(commentary_parts)}")

        if len(commentary_parts) == 0:
            print("  ⚠️  WARNING: No commentary sections found!")
        else:
            print(f"  ✅ Commentary sections found")


if __name__ == "__main__":
    results, failures = test_random_chapters()
    detailed_content_check()