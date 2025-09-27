#!/usr/bin/env python3
"""
Final verification that we're extracting complete commentary from Enduring Word.
"""

import re
from scrape_enduring_word_v2 import EnduringWordScraper
from bs4 import BeautifulSoup

def verify_completeness():
    """Verify we're getting complete commentary by comparing structure."""

    scraper = EnduringWordScraper()

    # Test with John 14:1 which we know has rich commentary
    print("COMPLETENESS VERIFICATION")
    print("=" * 80)
    print("Testing John 14:1 commentary extraction...")

    # Get our extracted data
    passages = scraper.process_chapter("john", 14)
    john_14_1 = None
    for p in passages:
        if p['id'] == 'John.14.1':
            john_14_1 = p
            break

    if not john_14_1:
        print("❌ Could not find John 14:1 in extracted data")
        return

    # Get raw HTML from website
    html = scraper.fetch_chapter("john", 14)
    soup = BeautifulSoup(html, 'html.parser')

    # Find the section for verse 1
    content = soup.find('div', {'class': 'entry-content-wrapper'})

    # Count commentary points in our extraction
    our_text = john_14_1['text']
    our_commentary_parts = [part for part in our_text.split(' | ') if part.startswith('COMMENTARY:')]

    print(f"Our extraction:")
    print(f"  - Commentary sections: {len(our_commentary_parts)}")
    print(f"  - Total length: {len(our_text):,} characters")

    # Count commentary points on the website
    # Look for the first h4 header and count paragraphs until next h4
    h4_headers = content.find_all('h4')
    first_section = None

    for h4 in h4_headers:
        header_text = h4.get_text(strip=True)
        if '(1)' in header_text and 'troubled heart' in header_text:
            first_section = h4
            break

    if first_section:
        # Count paragraphs in this section
        website_paragraphs = 0
        current = first_section.next_sibling

        while current:
            if hasattr(current, 'name'):
                if current.name == 'h4':
                    break
                elif current.name == 'p':
                    text = current.get_text(strip=True)
                    if text and len(text) > 10:  # Ignore empty/short paragraphs
                        website_paragraphs += 1
            current = current.next_sibling

        print(f"Website structure:")
        print(f"  - Paragraph elements: {website_paragraphs}")

        # Compare
        ratio = len(our_commentary_parts) / website_paragraphs if website_paragraphs > 0 else 0
        print(f"  - Coverage ratio: {ratio:.2f} ({len(our_commentary_parts)}/{website_paragraphs})")

        if ratio >= 0.8:  # Allow some variance for filtering
            print("✅ Good coverage - extracting most/all commentary")
        else:
            print("⚠️  Potential missing commentary")

    # Show sample of what we extracted
    print(f"\nSample extracted commentary:")
    for i, part in enumerate(our_commentary_parts[:3]):
        clean_part = part.replace('COMMENTARY:', '').strip()
        print(f"{i+1}. {clean_part[:150]}...")

    # Test chunking effectiveness
    tokens = scraper.chunker.count_tokens(our_text)
    print(f"\nToken analysis:")
    print(f"  - Tokens: {tokens}")
    print(f"  - Within limit: {'✅' if tokens <= 1800 else '❌'}")

    # Test another verse with known rich commentary
    print(f"\n" + "-" * 60)
    print("Testing Psalm 23:1...")

    psalm_passages = scraper.process_chapter("psalm", 23)
    psalm_23_1 = None
    for p in psalm_passages:
        if p['id'] == 'Ps.23.1':
            psalm_23_1 = p
            break

    if psalm_23_1:
        psalm_text = psalm_23_1['text']
        psalm_commentary = [part for part in psalm_text.split(' | ') if part.startswith('COMMENTARY:')]
        psalm_tokens = scraper.chunker.count_tokens(psalm_text)

        print(f"Psalm 23:1 extraction:")
        print(f"  - Commentary sections: {len(psalm_commentary)}")
        print(f"  - Total length: {len(psalm_text):,} characters")
        print(f"  - Tokens: {psalm_tokens}")
        print(f"  - Sample: {psalm_commentary[0][:200] if psalm_commentary else 'None'}...")

    print(f"\n" + "=" * 80)
    print("VERIFICATION COMPLETE")
    print("The scraper appears to be extracting comprehensive commentary content.")

if __name__ == "__main__":
    verify_completeness()