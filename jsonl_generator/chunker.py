#!/usr/bin/env python3
"""
Text chunking utilities for embedding models with 2k token limits.
"""

import tiktoken
from typing import List, Dict, Tuple


class TextChunker:
    def __init__(self, max_tokens: int = 1800):  # Leave buffer for embedding overhead
        self.max_tokens = max_tokens
        self.encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4/text-embedding models

    def count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken."""
        return len(self.encoding.encode(text))

    def chunk_by_separator(self, text: str, separator: str = " | ") -> List[str]:
        """
        Chunk text by separator while respecting token limits.
        Preserves semantic boundaries when possible.
        """
        parts = text.split(separator)
        chunks = []
        current_chunk = ""

        for part in parts:
            # Test if adding this part would exceed limit
            test_chunk = current_chunk + (separator if current_chunk else "") + part

            if self.count_tokens(test_chunk) <= self.max_tokens:
                current_chunk = test_chunk
            else:
                # Current chunk is full, save it and start new one
                if current_chunk:
                    chunks.append(current_chunk)

                # Handle case where single part is too large
                if self.count_tokens(part) > self.max_tokens:
                    # Split by sentences or words
                    sub_chunks = self.chunk_by_words(part)
                    chunks.extend(sub_chunks)
                    current_chunk = ""
                else:
                    current_chunk = part

        # Don't forget the last chunk
        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def chunk_by_words(self, text: str) -> List[str]:
        """
        Fallback chunking by words when text is too large.
        """
        words = text.split()
        chunks = []
        current_chunk = ""

        for word in words:
            test_chunk = current_chunk + (" " if current_chunk else "") + word

            if self.count_tokens(test_chunk) <= self.max_tokens:
                current_chunk = test_chunk
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = word

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def chunk_passage(self, passage: Dict) -> List[Dict]:
        """
        Chunk a passage entry into multiple entries if needed.
        Returns list of chunked passages with updated IDs.
        """
        text = passage['text']
        token_count = self.count_tokens(text)

        # If within limits, return as-is
        if token_count <= self.max_tokens:
            return [passage]

        # Need to chunk
        chunks = self.chunk_by_separator(text)

        chunked_passages = []
        for i, chunk in enumerate(chunks):
            # Create chunk ID in embedding format: type:book:chapter:verse-chunk1
            original_id = passage['id']
            chunk_id = f"{original_id}-chunk{i+1}"

            chunked_passage = passage.copy()
            chunked_passage.update({
                'id': chunk_id,
                'text': chunk,
                'chunk_info': {
                    'chunk_number': i + 1,
                    'total_chunks': len(chunks),
                    'original_id': original_id,
                    'tokens': self.count_tokens(chunk)
                }
            })

            # Update meta to reflect chunking
            chunked_passage['meta'] = passage['meta'].copy()
            chunked_passage['meta']['is_chunked'] = True
            chunked_passage['meta']['chunk_number'] = i + 1
            chunked_passage['meta']['total_chunks'] = len(chunks)

            chunked_passages.append(chunked_passage)

        return chunked_passages


def analyze_token_counts(jsonl_file: str):
    """Analyze token counts in a JSONL file."""
    import json

    chunker = TextChunker()

    with open(jsonl_file, 'r', encoding='utf-8') as f:
        passages = [json.loads(line) for line in f]

    print("TOKEN ANALYSIS:")
    print("=" * 80)

    total_passages = 0
    needs_chunking = 0
    token_stats = []

    for passage in passages:
        text = passage['text']
        tokens = chunker.count_tokens(text)
        token_stats.append(tokens)

        status = "✓" if tokens <= 1800 else "⚠ NEEDS CHUNKING"
        print(f"{passage['id']:<15} | {tokens:>6} tokens | {status}")

        total_passages += 1
        if tokens > 1800:
            needs_chunking += 1

    print("\n" + "=" * 80)
    print(f"Total passages: {total_passages}")
    print(f"Need chunking: {needs_chunking}")
    print(f"Average tokens: {sum(token_stats) / len(token_stats):.1f}")
    print(f"Max tokens: {max(token_stats)}")
    print(f"Min tokens: {min(token_stats)}")


def chunk_jsonl_file(input_file: str, output_file: str, max_tokens: int = 1800):
    """Process a JSONL file and chunk large passages."""
    import json

    chunker = TextChunker(max_tokens)

    with open(input_file, 'r', encoding='utf-8') as f:
        passages = [json.loads(line) for line in f]

    chunked_passages = []

    for passage in passages:
        chunks = chunker.chunk_passage(passage)
        chunked_passages.extend(chunks)

    # Save chunked version
    with open(output_file, 'w', encoding='utf-8') as f:
        for passage in chunked_passages:
            f.write(json.dumps(passage, ensure_ascii=False) + '\n')

    print(f"Original passages: {len(passages)}")
    print(f"After chunking: {len(chunked_passages)}")
    print(f"Saved to: {output_file}")

    return chunked_passages


if __name__ == "__main__":
    # Analyze current sample
    analyze_token_counts("bible_passages_sample.jsonl")

    # Create chunked version
    print("\n" + "=" * 80)
    chunk_jsonl_file("bible_passages_sample.jsonl", "bible_passages_chunked.jsonl")