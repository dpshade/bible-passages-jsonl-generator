#!/usr/bin/env python3
import requests
import time
from typing import List, Dict

def get_bible_books() -> List[Dict[str, str]]:
    """Returns all 66 books of the Bible with their URL-friendly names."""
    books = [
        # Old Testament (39 books)
        {"name": "Genesis", "url_name": "genesis"},
        {"name": "Exodus", "url_name": "exodus"},
        {"name": "Leviticus", "url_name": "leviticus"},
        {"name": "Numbers", "url_name": "numbers"},
        {"name": "Deuteronomy", "url_name": "deuteronomy"},
        {"name": "Joshua", "url_name": "joshua"},
        {"name": "Judges", "url_name": "judges"},
        {"name": "Ruth", "url_name": "ruth"},
        {"name": "1 Samuel", "url_name": "1-samuel"},
        {"name": "2 Samuel", "url_name": "2-samuel"},
        {"name": "1 Kings", "url_name": "1-kings"},
        {"name": "2 Kings", "url_name": "2-kings"},
        {"name": "1 Chronicles", "url_name": "1-chronicles"},
        {"name": "2 Chronicles", "url_name": "2-chronicles"},
        {"name": "Ezra", "url_name": "ezra"},
        {"name": "Nehemiah", "url_name": "nehemiah"},
        {"name": "Esther", "url_name": "esther"},
        {"name": "Job", "url_name": "job"},
        {"name": "Psalms", "url_name": "psalm"},
        {"name": "Proverbs", "url_name": "proverbs"},
        {"name": "Ecclesiastes", "url_name": "ecclesiastes"},
        {"name": "Song of Solomon", "url_name": "song-of-solomon"},
        {"name": "Isaiah", "url_name": "isaiah"},
        {"name": "Jeremiah", "url_name": "jeremiah"},
        {"name": "Lamentations", "url_name": "lamentations"},
        {"name": "Ezekiel", "url_name": "ezekiel"},
        {"name": "Daniel", "url_name": "daniel"},
        {"name": "Hosea", "url_name": "hosea"},
        {"name": "Joel", "url_name": "joel"},
        {"name": "Amos", "url_name": "amos"},
        {"name": "Obadiah", "url_name": "obadiah"},
        {"name": "Jonah", "url_name": "jonah"},
        {"name": "Micah", "url_name": "micah"},
        {"name": "Nahum", "url_name": "nahum"},
        {"name": "Habakkuk", "url_name": "habakkuk"},
        {"name": "Zephaniah", "url_name": "zephaniah"},
        {"name": "Haggai", "url_name": "haggai"},
        {"name": "Zechariah", "url_name": "zechariah"},
        {"name": "Malachi", "url_name": "malachi"},

        # New Testament (27 books)
        {"name": "Matthew", "url_name": "matthew"},
        {"name": "Mark", "url_name": "mark"},
        {"name": "Luke", "url_name": "luke"},
        {"name": "John", "url_name": "john"},
        {"name": "Acts", "url_name": "acts"},
        {"name": "Romans", "url_name": "romans"},
        {"name": "1 Corinthians", "url_name": "1-corinthians"},
        {"name": "2 Corinthians", "url_name": "2-corinthians"},
        {"name": "Galatians", "url_name": "galatians"},
        {"name": "Ephesians", "url_name": "ephesians"},
        {"name": "Philippians", "url_name": "philippians"},
        {"name": "Colossians", "url_name": "colossians"},
        {"name": "1 Thessalonians", "url_name": "1-thessalonians"},
        {"name": "2 Thessalonians", "url_name": "2-thessalonians"},
        {"name": "1 Timothy", "url_name": "1-timothy"},
        {"name": "2 Timothy", "url_name": "2-timothy"},
        {"name": "Titus", "url_name": "titus"},
        {"name": "Philemon", "url_name": "philemon"},
        {"name": "Hebrews", "url_name": "hebrews"},
        {"name": "James", "url_name": "james"},
        {"name": "1 Peter", "url_name": "1-peter"},
        {"name": "2 Peter", "url_name": "2-peter"},
        {"name": "1 John", "url_name": "1-john"},
        {"name": "2 John", "url_name": "2-john"},
        {"name": "3 John", "url_name": "3-john"},
        {"name": "Jude", "url_name": "jude"},
        {"name": "Revelation", "url_name": "revelation"}
    ]
    return books

def validate_url(url: str) -> bool:
    """Check if a URL exists and returns a 200 status code."""
    try:
        response = requests.head(url, allow_redirects=True, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"Error checking {url}: {e}")
        return False

def main():
    base_url = "https://enduringword.com/bible-commentary/"
    books = get_bible_books()

    valid_chapters = []
    invalid_chapters = []

    print(f"Validating chapter URLs for {len(books)} books of the Bible...")
    print("-" * 60)

    for i, book in enumerate(books, 1):
        # For each book, we'll validate chapter 1
        chapter_url = f"{base_url}{book['url_name']}-1/"

        print(f"[{i:02d}/{len(books)}] Checking {book['name']}...")

        # Add small delay to avoid overwhelming the server
        time.sleep(0.5)

        if validate_url(chapter_url):
            valid_chapters.append({
                "book": book['name'],
                "chapter": 1,
                "url": chapter_url
            })
            print(f"  ✓ Valid: {chapter_url}")
        else:
            invalid_chapters.append({
                "book": book['name'],
                "chapter": 1,
                "url": chapter_url
            })
            print(f"  ✗ Invalid: {chapter_url}")

    # Print summary
    print("\n" + "=" * 60)
    print(f"VALIDATION COMPLETE")
    print(f"Valid URLs: {len(valid_chapters)}/{len(books)}")
    print(f"Invalid URLs: {len(invalid_chapters)}/{len(books)}")

    # Save results to file
    with open("bible_chapter_links.txt", "w") as f:
        f.write("ENDURING WORD BIBLE COMMENTARY - CHAPTER LINKS\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Books: {len(books)}\n")
        f.write(f"Valid Links: {len(valid_chapters)}\n")
        f.write(f"Invalid Links: {len(invalid_chapters)}\n\n")

        f.write("VALID CHAPTER LINKS:\n")
        f.write("-" * 60 + "\n")
        for item in valid_chapters:
            f.write(f"{item['book']} - Chapter {item['chapter']}\n")
            f.write(f"  {item['url']}\n\n")

        if invalid_chapters:
            f.write("\nINVALID/FAILED LINKS:\n")
            f.write("-" * 60 + "\n")
            for item in invalid_chapters:
                f.write(f"{item['book']} - Chapter {item['chapter']}\n")
                f.write(f"  {item['url']}\n\n")

    print(f"\nResults saved to: bible_chapter_links.txt")

if __name__ == "__main__":
    main()