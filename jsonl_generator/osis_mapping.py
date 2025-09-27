#!/usr/bin/env python3
"""
OSIS (Open Scripture Information Standard) book abbreviation mappings
and utility functions for Bible references.
"""

# Standard OSIS book abbreviations
OSIS_BOOKS = {
    # Old Testament
    "genesis": "Gen",
    "exodus": "Exod",
    "leviticus": "Lev",
    "numbers": "Num",
    "deuteronomy": "Deut",
    "joshua": "Josh",
    "judges": "Judg",
    "ruth": "Ruth",
    "1-samuel": "1Sam",
    "2-samuel": "2Sam",
    "1-kings": "1Kgs",
    "2-kings": "2Kgs",
    "1-chronicles": "1Chr",
    "2-chronicles": "2Chr",
    "ezra": "Ezra",
    "nehemiah": "Neh",
    "esther": "Esth",
    "job": "Job",
    "psalm": "Ps",
    "psalms": "Ps",
    "proverbs": "Prov",
    "ecclesiastes": "Eccl",
    "song-of-solomon": "Song",
    "isaiah": "Isa",
    "jeremiah": "Jer",
    "lamentations": "Lam",
    "ezekiel": "Ezek",
    "daniel": "Dan",
    "hosea": "Hos",
    "joel": "Joel",
    "amos": "Amos",
    "obadiah": "Obad",
    "jonah": "Jonah",
    "micah": "Mic",
    "nahum": "Nah",
    "habakkuk": "Hab",
    "zephaniah": "Zeph",
    "haggai": "Hag",
    "zechariah": "Zech",
    "malachi": "Mal",

    # New Testament
    "matthew": "Matt",
    "mark": "Mark",
    "luke": "Luke",
    "john": "John",
    "acts": "Acts",
    "romans": "Rom",
    "1-corinthians": "1Cor",
    "2-corinthians": "2Cor",
    "galatians": "Gal",
    "ephesians": "Eph",
    "philippians": "Phil",
    "colossians": "Col",
    "1-thessalonians": "1Thess",
    "2-thessalonians": "2Thess",
    "1-timothy": "1Tim",
    "2-timothy": "2Tim",
    "titus": "Titus",
    "philemon": "Phlm",
    "hebrews": "Heb",
    "james": "Jas",
    "1-peter": "1Pet",
    "2-peter": "2Pet",
    "1-john": "1John",
    "2-john": "2John",
    "3-john": "3John",
    "jude": "Jude",
    "revelation": "Rev"
}

# Full book names for display
BOOK_NAMES = {
    "genesis": "Genesis",
    "exodus": "Exodus",
    "leviticus": "Leviticus",
    "numbers": "Numbers",
    "deuteronomy": "Deuteronomy",
    "joshua": "Joshua",
    "judges": "Judges",
    "ruth": "Ruth",
    "1-samuel": "1 Samuel",
    "2-samuel": "2 Samuel",
    "1-kings": "1 Kings",
    "2-kings": "2 Kings",
    "1-chronicles": "1 Chronicles",
    "2-chronicles": "2 Chronicles",
    "ezra": "Ezra",
    "nehemiah": "Nehemiah",
    "esther": "Esther",
    "job": "Job",
    "psalm": "Psalms",
    "psalms": "Psalms",
    "proverbs": "Proverbs",
    "ecclesiastes": "Ecclesiastes",
    "song-of-solomon": "Song of Solomon",
    "isaiah": "Isaiah",
    "jeremiah": "Jeremiah",
    "lamentations": "Lamentations",
    "ezekiel": "Ezekiel",
    "daniel": "Daniel",
    "hosea": "Hosea",
    "joel": "Joel",
    "amos": "Amos",
    "obadiah": "Obadiah",
    "jonah": "Jonah",
    "micah": "Micah",
    "nahum": "Nahum",
    "habakkuk": "Habakkuk",
    "zephaniah": "Zephaniah",
    "haggai": "Haggai",
    "zechariah": "Zechariah",
    "malachi": "Malachi",
    "matthew": "Matthew",
    "mark": "Mark",
    "luke": "Luke",
    "john": "John",
    "acts": "Acts",
    "romans": "Romans",
    "1-corinthians": "1 Corinthians",
    "2-corinthians": "2 Corinthians",
    "galatians": "Galatians",
    "ephesians": "Ephesians",
    "philippians": "Philippians",
    "colossians": "Colossians",
    "1-thessalonians": "1 Thessalonians",
    "2-thessalonians": "2 Thessalonians",
    "1-timothy": "1 Timothy",
    "2-timothy": "2 Timothy",
    "titus": "Titus",
    "philemon": "Philemon",
    "hebrews": "Hebrews",
    "james": "James",
    "1-peter": "1 Peter",
    "2-peter": "2 Peter",
    "1-john": "1 John",
    "2-john": "2 John",
    "3-john": "3 John",
    "jude": "Jude",
    "revelation": "Revelation"
}


def get_osis_id(book_slug: str, chapter: int, verse: int = None, end_verse: int = None) -> str:
    """
    Generate an embedding-compatible reference ID.

    Args:
        book_slug: URL slug for the book (e.g., "genesis", "1-samuel")
        chapter: Chapter number
        verse: Verse number (optional)
        end_verse: End verse for a range (optional)

    Returns:
        Embedding formatted reference (e.g., "chapter:Genesis:1", "verse:Genesis:1:1", "passage:Genesis:1:1-3")
    """
    book_name = BOOK_NAMES.get(book_slug.lower())
    if not book_name:
        raise ValueError(f"Unknown book: {book_slug}")

    if verse is None:
        # Chapter reference
        return f"chapter:{book_name}:{chapter}"
    elif end_verse is None:
        # Single verse reference
        return f"verse:{book_name}:{chapter}:{verse}"
    else:
        # Verse range reference (passage)
        return f"passage:{book_name}:{chapter}:{verse}-{end_verse}"


def get_display_reference(book_slug: str, chapter: int, verse: int = None, end_verse: int = None) -> str:
    """
    Generate a human-readable reference.

    Args:
        book_slug: URL slug for the book
        chapter: Chapter number
        verse: Verse number (optional)
        end_verse: End verse for a range (optional)

    Returns:
        Human-readable reference (e.g., "Genesis 1:1", "Genesis 1:1-3", "Genesis 1")
    """
    book_name = BOOK_NAMES.get(book_slug.lower(), book_slug)

    if verse is None:
        return f"{book_name} {chapter}"
    elif end_verse is None:
        return f"{book_name} {chapter}:{verse}"
    else:
        return f"{book_name} {chapter}:{verse}-{end_verse}"


def parse_verse_reference(text: str) -> dict:
    """
    Parse a verse reference from text.

    Args:
        text: Text that may contain a verse reference

    Returns:
        Dictionary with parsed reference information or None
    """
    import re

    # Pattern for verse references like "1:2", "1:2-3", "verses 1-3"
    patterns = [
        r'(\d+):(\d+)-(\d+)',  # Chapter:verse-verse
        r'(\d+):(\d+)',         # Chapter:verse
        r'verses?\s+(\d+)-(\d+)',  # verses X-Y
        r'verse\s+(\d+)',       # verse X
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            groups = match.groups()
            if len(groups) == 3:  # Chapter:verse-verse
                return {
                    'chapter': int(groups[0]),
                    'start_verse': int(groups[1]),
                    'end_verse': int(groups[2])
                }
            elif len(groups) == 2:
                if ':' in pattern:  # Chapter:verse
                    return {
                        'chapter': int(groups[0]),
                        'start_verse': int(groups[1]),
                        'end_verse': int(groups[1])
                    }
                else:  # verses X-Y
                    return {
                        'start_verse': int(groups[0]),
                        'end_verse': int(groups[1])
                    }
            elif len(groups) == 1:  # verse X
                return {
                    'start_verse': int(groups[0]),
                    'end_verse': int(groups[0])
                }

    return None


def get_all_books():
    """Return a list of all book slugs in canonical order."""
    return [
        # Old Testament
        "genesis", "exodus", "leviticus", "numbers", "deuteronomy",
        "joshua", "judges", "ruth", "1-samuel", "2-samuel",
        "1-kings", "2-kings", "1-chronicles", "2-chronicles",
        "ezra", "nehemiah", "esther", "job", "psalm", "proverbs",
        "ecclesiastes", "song-of-solomon", "isaiah", "jeremiah",
        "lamentations", "ezekiel", "daniel", "hosea", "joel",
        "amos", "obadiah", "jonah", "micah", "nahum",
        "habakkuk", "zephaniah", "haggai", "zechariah", "malachi",
        # New Testament
        "matthew", "mark", "luke", "john", "acts", "romans",
        "1-corinthians", "2-corinthians", "galatians", "ephesians",
        "philippians", "colossians", "1-thessalonians", "2-thessalonians",
        "1-timothy", "2-timothy", "titus", "philemon", "hebrews",
        "james", "1-peter", "2-peter", "1-john", "2-john",
        "3-john", "jude", "revelation"
    ]