# Past Tense Flashcards

A flashcard application for learning English verb past tenses with spaced repetition system (SRS) based on the Ebbinghaus forgetting curve.

## Features

- 📚 Interactive flashcard quiz interface
- 🧠 Spaced repetition algorithm for optimized learning
- 📊 Progress tracking with 9 proficiency levels
- ⏱️ Intelligent review scheduling (5 min to 15 days intervals)
- ➕ Custom verb addition support
- 📦 Standalone macOS executable

## Tech Stack

- **Backend**: FastAPI (Python 3.12+) + TinyDB
- **Frontend**: React 18 + Vite 5
- **Build**: Nuitka for standalone executable
- **Package Management**: `uv` (Python), `npm` (JavaScript)

## Quick Start

### 1. Environment Setup

```bash
# Install dependencies and create virtual environment
python scripts/setup_env.py
source .venv/bin/activate

# Set up pre-commit hooks (optional but recommended)
pre-commit install
```

### 2. Development

**Run Backend:**
```bash
cd backend
python -m uvicorn src.main:app --reload
```

**Run Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Visit: http://localhost:5173

### 3. Build Standalone Executable

**Important**: Activate the virtual environment first:

```bash
source .venv/bin/activate

# Incremental build (smart - skips frontend if already built)
python scripts/build.py

# Clean build (rebuild everything)
python scripts/build.py --clean

# Other options
python scripts/build.py --help
```

The executable will be created at `dist/VerbMaster`.

**Build Options:**
- Default: Incremental build (saves time)
- `--clean`: Rebuild everything from scratch
- `--rebuild-frontend`: Force rebuild frontend
- `--frontend-only` / `--backend-only`: Partial builds

## Project Structure

```
backend/src/
  ├── main.py       # FastAPI app
  ├── models.py     # Data models
  ├── database.py   # TinyDB operations
  └── srs_logic.py  # Spaced repetition algorithm

frontend/src/
  ├── App.jsx       # Main React component
  └── main.jsx      # Entry point

scripts/
  ├── setup_env.py       # Environment setup
  ├── build.py           # Main build script
  └── format_code.py     # Code formatting
```

## Code Quality

This project uses pre-commit hooks for code quality:

```bash
# Run all formatters
python scripts/format_code.py

# Or run pre-commit manually
pre-commit run --all-files
```

Tools: Black, isort, flake8

## Testing

```bash
pytest backend/tests/
```

## Documentation

See [CLAUDE.md](CLAUDE.md) for detailed architecture and development guide.

## License

MIT
