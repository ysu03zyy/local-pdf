# local-pdf

`local-pdf` is a lightweight CLI that only supports **adding** AI-generated pages to an existing PDF.

It does **not** edit existing pages. Flow:
1. Generate image from text prompt via OpenAI-compatible Images API
2. Convert image to a single-page PDF (with OCR text layer)
3. Insert that page into your PDF at a chosen position

## Requirements

- Python 3.10+
- System dependencies:
  - macOS: `brew install poppler tesseract`
  - Ubuntu/Debian: `sudo apt-get install poppler-utils tesseract-ocr`

## Install (local development)

```bash
cd local-pdf
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configure

Copy `.env.example` to `.env` and set values:

```bash
cp .env.example .env
```

Required env vars:

- `LOCAL_PDF_API_KEY`
- `LOCAL_PDF_BASE_URL` (OpenAI-compatible endpoint)
- `LOCAL_PDF_MODEL` (image generation model id)

## Usage

```bash
# insert new generated page after page 2
local-pdf add ./deck.pdf 2 "Create a summary slide with 3 bullet points" --resolution 2K

# insert at beginning
local-pdf add ./deck.pdf 0 "Cover slide: 2026 Planning" --output ./deck_with_cover.pdf
```

## CLI help

```bash
local-pdf --help
local-pdf add --help
```
