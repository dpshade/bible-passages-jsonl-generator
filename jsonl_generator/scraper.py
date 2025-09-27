#!/usr/bin/env python3
"""
Main Bible passage scraper with book-by-book checkpoint saving.
"""

import json
import re
import time
from typing import Dict, List, Optional, Tuple
import requests
from bs4 import BeautifulSoup, NavigableString
from osis_mapping import get_osis_id, get_display_reference, BOOK_NAMES
from chunker import TextChunker


class EnduringWordScraper:
    def __init__(self, max_tokens: int = 1800):
        self.base_url = "https://enduringword.com/bible-commentary/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; BiblePassageScraper/1.0)'
        })
        self.chunker = TextChunker(max_tokens)

    def fetch_chapter(self, book_slug: str, chapter: int) -> str:
        """Fetch HTML content for a specific chapter."""
        url = f"{self.base_url}{book_slug}-{chapter}/"
        response = self.session.get(url)
        response.raise_for_status()
        return response.text

    def parse_verse_range_from_header(self, header_text: str) -> Optional[Tuple[int, int]]:
        """Extract verse range from section headers like "7. (3-5) The first day of creation"."""
        match = re.search(r'\d+\.\s*\((\d+)(?:-(\d+))?\)', header_text)
        if match:
            start_verse = int(match.group(1))
            end_verse = int(match.group(2)) if match.group(2) else start_verse
            return (start_verse, end_verse)
        return None

    def extract_passages(self, html: str, book_slug: str, chapter: int) -> List[Dict]:
        """Extract passages with their commentary from chapter HTML."""
        soup = BeautifulSoup(html, 'html.parser')
        passages = []

        content = soup.find('div', {'class': 'entry-content-wrapper'})
        if not content:
            return passages

        # Find all h4 headers and their following content
        h4_headers = content.find_all('h4')

        for h4 in h4_headers:
            header_text = h4.get_text(separator=' ', strip=True)
            verse_range = self.parse_verse_range_from_header(header_text)

            if not verse_range:
                continue

            start_verse, end_verse = verse_range
            verse_text = ""
            all_content_parts = []

            # Get the next sibling elements until we hit another h4 or run out
            current = h4.next_sibling
            while current:
                if isinstance(current, NavigableString):
                    current = current.next_sibling
                    continue

                if current.name == 'h4':
                    break

                if current.name == 'p':
                    text = current.get_text(separator=' ', strip=True)
                    if not text:
                        current = current.next_sibling
                        continue

                    bold_elements = current.find_all(['b', 'strong'])
                    if bold_elements and not verse_text and len(text) > 30:
                        verse_text = text
                        all_content_parts.append(f"PASSAGE: {text}")
                    else:
                        if text and len(text) > 5:
                            style = current.get('style', '')
                            if 'padding-left: 60px' in style:
                                formatted_text = '    • ' + text
                            elif 'padding-left: 30px' in style:
                                formatted_text = '  • ' + text
                            else:
                                formatted_text = text
                            all_content_parts.append(f"COMMENTARY: {formatted_text}")

                current = current.next_sibling

            # Create passage entry if we found verse text
            if verse_text:
                osis_id = get_osis_id(book_slug, chapter, start_verse,
                                     end_verse if end_verse != start_verse else None)

                combined_text = ' | '.join(all_content_parts)

                passage = {
                    'id': osis_id,
                    'type': 'passage' if start_verse != end_verse else 'verse',
                    'text': combined_text,
                    'verse_text': verse_text,
                    'meta': {
                        'book': BOOK_NAMES.get(book_slug, book_slug),
                        'chapter': chapter,
                        'verses': {
                            'start': start_verse,
                            'end': end_verse
                        },
                        'reference': get_display_reference(book_slug, chapter, start_verse,
                                                          end_verse if end_verse != start_verse else None)
                    }
                }
                passages.append(passage)

        # Create chapter-level entry combining all passages
        if passages:
            all_texts = []
            for p in passages:
                all_texts.append(f"[{p['meta']['reference']}] {p['text']}")

            chapter_entry = {
                'id': get_osis_id(book_slug, chapter),
                'type': 'chapter',
                'text': ' || '.join(all_texts),
                'meta': {
                    'book': BOOK_NAMES.get(book_slug, book_slug),
                    'chapter': chapter,
                    'total_passages': len(passages),
                    'reference': get_display_reference(book_slug, chapter)
                }
            }
            passages.append(chapter_entry)

        # Chunk all passages if they exceed token limits
        chunked_passages = []
        for passage in passages:
            chunks = self.chunker.chunk_passage(passage)
            chunked_passages.extend(chunks)

        return chunked_passages

    def process_chapter(self, book_slug: str, chapter: int) -> List[Dict]:
        """Process a single chapter and return passages."""
        try:
            html = self.fetch_chapter(book_slug, chapter)
            passages = self.extract_passages(html, book_slug, chapter)
            time.sleep(0.5)  # Basic rate limiting within chapter processing
            return passages
        except Exception as e:
            print(f"    Error processing {book_slug} {chapter}: {e}")
            return []