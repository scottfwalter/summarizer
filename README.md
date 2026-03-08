# Document Summarizer

A CLI tool that scans a directory for documents, generates AI summaries, and writes `.md` sidecar files mirroring the source folder structure.

## Supported Formats

| Format | Method |
|--------|--------|
| `.pdf` | Native API document block |
| `.docx`, `.doc` | python-docx / LibreOffice |
| `.pptx`, `.ppt` | python-pptx / LibreOffice |
| `.xlsx`, `.xls` | openpyxl / xlrd |
| `.csv`, `.txt`, `.rtf` | stdlib / striprtf |
| `.odt`, `.ods`, `.odp` | odfpy |
| `.key` | Best-effort ZIP/XML extraction |

`.doc` and `.ppt` require LibreOffice to be installed (see below).

---

## Installation

### macOS — Python Environment Setup

macOS ships with Python but it's best to use a dedicated environment.

**1. Install Python 3 via Homebrew (if not already installed)**

```bash
brew install python
```

Verify:

```bash
python3 --version
# Python 3.12.x
```

**2. Clone or download this project**

```bash
git clone <repo-url> summarizer
cd summarizer
```

**3. Create a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your prompt will change to show `(.venv)`. You'll need to run `source .venv/bin/activate` each time you open a new terminal session, or add it to your shell profile.

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. (Optional) Install LibreOffice for `.doc` / `.ppt` support**

```bash
brew install --cask libreoffice
```

---

## API Key Setup

Copy the example env file and add your key(s):

```bash
cp .env.example .env
```

Open `.env` and fill in the key(s) for the provider(s) you want to use:

```env
ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=AI...
```

You only need the key for the provider you intend to use. Keys are loaded automatically from `.env` at startup.

**Getting API keys:**
- Anthropic: https://console.anthropic.com/
- Google Gemini: https://aistudio.google.com/apikey

---

## Usage

```
python3 main.py <source_dir> <output_dir> [OPTIONS]
```

### Arguments

| Argument | Description |
|----------|-------------|
| `source_dir` | Directory to scan recursively for documents |
| `output_dir` | Where mirrored `.md` summary files are written |

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--force` | off | Overwrite existing `.md` files |
| `--model MODEL` | `claude-haiku-4-5-20251001` | AI model to use (see below) |
| `--help` | | Show usage |

---

## Examples

**Basic — summarize all documents in a folder:**

```bash
python3 main.py ./documents ./summaries
```

**Re-run and overwrite existing summaries:**

```bash
python3 main.py ./documents ./summaries --force
```

**Use a specific Anthropic model:**

```bash
python3 main.py ./documents ./summaries --model claude-opus-4-6
python3 main.py ./documents ./summaries --model claude-sonnet-4-6
python3 main.py ./documents ./summaries --model claude-haiku-4-5-20251001
```

**Use Google Gemini instead of Claude:**

```bash
python3 main.py ./documents ./summaries --model gemini-2.0-flash
python3 main.py ./documents ./summaries --model gemini-1.5-pro
```

The provider is selected automatically based on the model name — `gemini-*` uses Gemini, everything else uses Anthropic.

---

## Output Format

Each document gets a `.md` file at the same relative path in the output directory:

```
documents/
  reports/q1-2024.pdf          →  summaries/reports/q1-2024.md
  notes/meeting.docx           →  summaries/notes/meeting.md
```

Each `.md` file contains a YAML frontmatter block followed by the AI-generated summary:

```markdown
---
type: reference
format: pdf
path: reports/q1-2024.pdf
tags: []
---

This report covers Q1 2024 financial performance...
```

---

## Behaviour

- **Skip by default**: files that already have a summary are skipped. Use `--force` to regenerate.
- **Partial failures**: if summarization fails (e.g. no API key, rate limit), the `.md` file is still written with an empty body so the rest of the run is not blocked.
- **LibreOffice files**: `.doc` and `.ppt` files are skipped with a warning if LibreOffice is not installed.
- **Large documents**: text is truncated at 100,000 characters before sending to the API.
