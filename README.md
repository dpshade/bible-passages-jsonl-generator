# Bible Passages JSONL Generator

A focused tool for creating structured JSONL datasets from Bible passages and commentary, designed for machine learning and embedding models.

## Project Structure

```
BiblePassages/
├── jsonl_generator/        # Core generation code
│   ├── scraper.py         # Main scraping engine
│   ├── bible_scraper.py   # Full Bible scraper with checkpoints
│   ├── osis_mapping.py    # OSIS reference utilities
│   ├── chunker.py         # Token chunking for embedding models
│   └── tests/             # Validation and test scripts
├── output/                # Generated JSONL files
│   ├── books/            # Individual book JSONL files (checkpoints)
│   ├── bible_complete.jsonl  # Combined complete dataset
│   └── scrape_summary.json   # Generation statistics
├── samples/               # Sample outputs and test data
├── generate_jsonl.py      # Main entry point script
└── .venv/                # Python virtual environment
```

## Features

- **OSIS References**: Standard biblical reference format (`Gen.1.1`, `Matt.1.18-25`)
- **Smart Passage Detection**: Automatically identifies verses, passage ranges, and chapters
- **Automatic Chunking**: Handles 2k token limits for embedding models
- **Checkpoint System**: Saves each book separately for recovery
- **Comprehensive Commentary**: Combines verse text with detailed commentary
- **Embedding Ready**: Optimized format with ` | ` separators

## Quick Start

1. **Setup Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   pip install requests beautifulsoup4 tiktoken
   ```

2. **Generate Complete JSONL Dataset**:
   ```bash
   python generate_jsonl.py
   ```

3. **Custom Output Location**:
   ```bash
   python generate_jsonl.py my_output_dir/ 2000
   ```

4. **View Available Options**:
   ```bash
   python generate_jsonl.py --help
   ```

## Output Format

Each passage entry contains:

```json
{
  "id": "Gen.1.1",
  "type": "verse",
  "text": "PASSAGE: In the beginning... | COMMENTARY: This summary statement...",
  "verse_text": "In the beginning God created the heavens and the earth.",
  "meta": {
    "book": "Genesis",
    "chapter": 1,
    "verses": {"start": 1, "end": 1},
    "reference": "Genesis 1:1"
  }
}
```

## Token Management

- **Target**: 1800 tokens per chunk (buffer for embedding models)
- **Automatic chunking** at semantic boundaries
- **Chunk tracking** with `.chunk1`, `.chunk2` suffixes

## Recovery & Checkpoints

Individual book files in `output/books/` serve as checkpoints:
- `genesis.jsonl` - All Genesis passages
- `matthew.jsonl` - All Matthew passages
- etc.

Resume by deleting failed book files and re-running.

## Testing & Validation

```bash
# Test random chapters
cd jsonl_generator/tests
python test_random_chapters.py

# Verify completeness
python verify_completeness.py

# Validate Bible chapters
python validate_bible_chapters.py
```

## Statistics

Typical output for complete Bible:
- **~30,000+ passages** (verses, ranges, chapters)
- **~25M tokens** total
- **All entries ≤ 1800 tokens**
- **66 book checkpoint files**