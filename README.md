# Past Tense Flashcards

A flashcard application for learning English verb past tenses with spaced repetition system (SRS) based on the Ebbinghaus forgetting curve.

## Features

- 📚 Interactive flashcard quiz interface
- 🧠 Spaced repetition algorithm for optimized learning
- 📊 Progress tracking with 9 proficiency levels
- ⏱️ Intelligent review scheduling (5 min to 15 days intervals)
- ➕ Add custom words via GUI
- 📥 Import 80+ elementary verbs with one click
- 📦 Standalone macOS executable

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
python -m uvicorn src.main:app --reload --port 8089
# Or run directly (auto-opens browser):
python src/main.py
```

**Run Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Visit: http://localhost:5173 (dev) or http://localhost:8089 (backend direct)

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

## Adding Words

**Via GUI** (easiest):
- Click `➕ 添加单词` button
- Enter base form and past tense
- Click add!

**Import Elementary Verbs**:
- Click `📊 统计` button
- Click `📥 导入小学高频词 (80+)`
- One-click import!

**Edit Config** (for initial setup):
- Edit `backend/config.json`
- Delete `verbs_data.json`
- Restart app

## Documentation

- **[CLAUDE.md](CLAUDE.md)** - Complete development guide (for AI assistants)
- **[docs/README.md](docs/README.md)** - User guide and overview
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Data flow and initialization
- **[docs/PERSISTENCE.md](docs/PERSISTENCE.md)** - How progress is saved
- **[docs/VOCABULARY.md](docs/VOCABULARY.md)** - Managing word lists

## Tech Stack

- **Backend**: FastAPI (Python 3.12+) + TinyDB
- **Frontend**: React 18 + Vite 5
- **Build**: Nuitka for standalone executable
- **Package Management**: `uv` (Python), `npm` (JavaScript)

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

## File Locations

**Development:**
- Database: `./verbs_data.json`
- Config: `./backend/config.json`

**Compiled Executable:**
- Database: `~/.past_tense_flashcards/verbs_data.json`
- Config: Bundled in executable

## License

MIT
