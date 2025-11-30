# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Documentation Structure

- **CLAUDE.md** (this file) - Complete development guide for AI assistants
- **README.md** - Quick start guide for users
- **docs/** - Detailed documentation:
  - **docs/INDEX.md** - User guide and FAQ
  - **docs/ARCHITECTURE.md** - System design and data flow
  - **docs/PERSISTENCE.md** - Data persistence details
  - **docs/VOCABULARY.md** - Managing word lists

## Project Overview

This is a flashcard application for learning English verb past tenses, targeting elementary school students. It uses a spaced repetition system (SRS) based on the Ebbinghaus forgetting curve to optimize learning.

**Tech Stack:**
- Backend: FastAPI (Python 3.12+) with TinyDB for data persistence
- Frontend: React 18 with Vite 5
- Build: Nuitka compilation for standalone executable distribution
- Package Management: `uv` for Python, `npm` for JavaScript

## Project Structure

```
.
├── backend/
│   ├── src/
│   │   ├── main.py          # FastAPI app entry point
│   │   ├── models.py        # Pydantic models
│   │   ├── database.py      # TinyDB operations & quiz logic
│   │   └── srs_logic.py     # Spaced repetition algorithm
│   ├── tests/
│   │   └── test_api.py      # API tests
│   └── static_dist/         # Frontend build output (created during build)
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── App.css          # Styles
│   │   └── main.jsx         # React entry point
│   ├── index.html           # HTML template
│   ├── vite.config.js       # Vite configuration
│   └── package.json         # NPM dependencies
├── res/                     # Resources
│   └── icons/
│       ├── VerbMaster.icns  # macOS app icon
│       └── *.png            # Icon sources
├── scripts/
│   ├── setup_env.py         # Environment setup with uv
│   ├── frontend_build.py    # Frontend build script
│   ├── backend_build.py     # Backend build script
│   ├── build.py             # Main build orchestrator
│   └── format_code.py       # Code formatting & linting script
├── docs/                    # Documentation
│   ├── INDEX.md             # User guide and FAQ
│   ├── ARCHITECTURE.md      # System design
│   ├── PERSISTENCE.md       # Data persistence
│   ├── VOCABULARY.md        # Word list management
│   └── README.md            # Old README (kept for reference)
├── .pre-commit-config.yaml  # Pre-commit hooks configuration
├── .gitignore               # Git ignore patterns
├── CLAUDE.md                # This file - AI assistant guide
├── README.md                # Quick start guide
├── pyproject.toml           # Python dependencies & project config
└── dist/                    # Build output (created during build)
    └── VerbMaster           # Standalone executable
```

## Development Commands

### Environment Setup

First-time setup using `uv` package manager with Python 3.12:
```bash
python scripts/setup_env.py
```

This script will:
1. Check if `uv` is installed (and install it if needed)
2. Create a virtual environment with Python 3.12
3. Install all dependencies from `pyproject.toml`

Activate the virtual environment:
```bash
source .venv/bin/activate
```

### Code Quality & Pre-commit Hooks

Install and set up pre-commit hooks (run after environment setup):
```bash
pre-commit install
```

This will automatically run before each commit:
- **black**: Code formatting (line length 100)
- **isort**: Import sorting
- **flake8**: Linting and style checking
- **General checks**: Trailing whitespace, file endings, YAML/JSON validation

Run hooks manually on all files:
```bash
pre-commit run --all-files
```

Run all formatters at once (recommended):
```bash
python scripts/format_code.py
```

Or run individual formatters:
```bash
# Format code with black
black backend/ scripts/

# Sort imports with isort
isort backend/ scripts/

# Check linting with flake8
flake8 backend/ scripts/
```

### Backend (FastAPI)

Run the backend server:
```bash
cd backend
python -m uvicorn src.main:app --reload --port 8089
```

Or run the main.py directly (auto-opens browser):
```bash
cd backend
python src/main.py
```

Run tests:
```bash
pytest backend/tests/
```

Run a single test:
```bash
pytest backend/tests/test_api.py::test_get_quiz -v
```

### Frontend (React + Vite)

Install dependencies:
```bash
cd frontend
npm install
```

Run development server (with API proxy to localhost:8000):
```bash
cd frontend
npm run dev
```

Build for production:
```bash
cd frontend
npm run build
# or use the build script:
python scripts/frontend_build.py
```

### Building Standalone Executable

**Important**: Make sure the virtual environment is activated before building:
```bash
source .venv/bin/activate
```

#### Main Build Script (Recommended)

The `build.py` script is the main orchestrator with smart build modes:

**Incremental build** (default - skips frontend if already built):
```bash
python scripts/build.py
```

**Clean build** (rebuild everything from scratch):
```bash
python scripts/build.py --clean
```

**Force rebuild frontend** (rebuild frontend even if exists):
```bash
python scripts/build.py --rebuild-frontend
```

**Partial builds**:
```bash
python scripts/build.py --frontend-only  # Build frontend only
python scripts/build.py --backend-only   # Build backend only (requires frontend)
python scripts/build.py --skip-frontend  # Skip frontend build
```

**View all options**:
```bash
python scripts/build.py --help
```

#### Individual Build Scripts

You can also run the build scripts directly:

**Build frontend only:**
```bash
python scripts/frontend_build.py
```

**Build backend only (requires frontend to be built first):**
```bash
python scripts/backend_build.py
```

#### Build Process

The complete build process:
1. Builds the React frontend with Vite (skipped if already built in incremental mode)
2. Copies static assets to `backend/static_dist/`
3. Compiles everything with Nuitka into a macOS `.app` bundle with custom icon
4. Outputs to `dist/VerbMaster.app`

The resulting app bundle:
- Native macOS application with custom icon
- Double-click to run in Finder
- Or run: `open dist/VerbMaster.app`

**Notes**:
- The backend build script checks if you're in a virtual environment and if Nuitka is installed
- Incremental builds save time during development by skipping unchanged components
- Use `--clean` for release builds to ensure everything is fresh

## Architecture

### Spaced Repetition System (SRS)

The core learning algorithm is implemented in `backend/src/srs_logic.py`:

- **Proficiency Levels**: 0-8 representing mastery stages
- **Review Intervals**: Follows Ebbinghaus curve with intervals from immediate (0s) to 15 days (1296000s)
- **Answer Handling**:
  - Incorrect answer: Level resets to 0, immediate review
  - Correct answer: Level increases by 1, next review scheduled based on new level

### Data Flow

1. **Quiz Generation** (`database.get_next_question()`):
   - Prioritizes items due for review (based on `next_review` timestamp)
   - Falls back to random selection if no items are due
   - Generates 3 distractor options from other verbs' past tenses
   - Returns 4 shuffled options with the correct answer

2. **Progress Tracking** (`database.update_progress()`):
   - Records each answer with timestamp
   - Calculates next review time using SRS logic
   - Upserts progress record in TinyDB

3. **Frontend Interaction**:
   - Fetches quiz via `GET /api/quiz`
   - Displays verb base form with 4 options
   - Submits answer via `POST /api/submit` with `verb_id` and `is_correct`
   - Shows visual feedback (green for correct, red for incorrect)
   - Auto-advances to next question after 1.5s delay

### Database Schema (TinyDB)

**verbs table:**
- `base_form`: string (e.g., "go")
- `past_tense`: string (e.g., "went")
- `type`: "regular" | "irregular"

**progress table:**
- `verb_id`: document ID reference to verbs table
- `level`: integer (0-8) representing SRS proficiency
- `next_review`: Unix timestamp
- `last_reviewed`: Unix timestamp

### CORS Configuration

The backend allows all origins (`allow_origins=["*"]`) for development. This is noted in the code as development-only configuration.

### Static File Serving

In production mode, FastAPI serves the React frontend from `../frontend/dist` if that directory exists. The build script handles copying these files to the correct location for the Nuitka executable.

## Dependency Management

### Python Dependencies

All Python dependencies are managed in `pyproject.toml` with three groups:
- **Main dependencies**: FastAPI, uvicorn, tinydb, pydantic
- **Dev dependencies** (`[dev]`): pytest, httpx (for testing)
- **Build dependencies** (`[build]`): nuitka (for compilation)

Use `uv` for fast, reliable package management:
```bash
# Install all dependency groups
uv pip install -e '.[dev,build]'

# Add a new dependency
uv pip install <package-name>
# Then manually add to pyproject.toml
```

### Frontend Dependencies

Frontend dependencies are in `frontend/package.json`:
- **Dependencies**: react, react-dom
- **Dev dependencies**: vite, @vitejs/plugin-react, eslint plugins

## Data Persistence & Recovery

### How Progress is Saved

**TinyDB Auto-Persistence**: Every answer is automatically saved to disk
- **Database location (dev)**: `./verbs_data.json`
- **Database location (compiled)**: `~/.past_tense_flashcards/verbs_data.json`
- **What's saved**:
  - All verbs and their types
  - Progress for each verb (SRS level, next review time)
  - When last reviewed

**Recovery on Restart**:
- App automatically loads from saved database
- Continues exactly where user left off
- Wrong answers are prioritized for review (SRS algorithm)

### File Locations

**Development Mode:**
```
project_root/
├── verbs_data.json           # User progress (auto-created)
├── backend/
│   ├── config.json           # Configuration (edit this!)
│   └── data/
│       └── elementary_verbs.json  # Word lists
```

**Compiled Executable:**
```
~/.past_tense_flashcards/
└── verbs_data.json           # User progress (auto-created)

VerbMaster.app (bundled resources):
├── config.json               # Configuration (bundled)
└── data/
    └── elementary_verbs.json # Word lists (bundled)
```

## Vocabulary Management

### Configuration Files

**`backend/config.json`** - Main configuration:
- Seed verbs (regular and irregular) loaded on first run
- Settings for auto-import and difficulty level
- Easy to update as kids learn new words
- **Bundled into executable** for portability

**`backend/data/elementary_verbs.json`** - Extended word list:
- 80+ high-frequency regular verbs for elementary students
- Auto-generates past tense using English grammar rules
- Can be imported via API or config setting
- **Bundled into executable** for offline use

### Adding New Words

**Method 1: Edit config.json**
```json
{
  "seed_verbs": {
    "regular": [
      {"base": "run", "past": "ran"},  // Add here
    ]
  }
}
```
Then delete `verbs_data.json` and restart to reinitialize.

**Method 2: Use API endpoint**
```bash
curl -X POST http://localhost:8000/api/add_verb \
  -H "Content-Type: application/json" \
  -d '{"base_form": "sing", "past_tense": "sang", "type": "irregular"}'
```

**Method 3: Import elementary verbs**
```bash
# Set in config.json
"auto_import_online": true

# Or trigger manually via API
curl -X POST http://localhost:8000/api/import_elementary
```

### API Endpoints

- `GET /api/quiz` - Get next quiz question
- `POST /api/submit` - Submit answer and update SRS
- `POST /api/add_verb` - Add custom verb
- `POST /api/import_elementary` - Import elementary verbs
- `GET /api/stats` - Get database statistics

## Important Notes

- The database file `verbs_data.json` is created automatically on first run via `init_db()`
- Seed data is loaded from `backend/config.json` (easy to update!)
- Regular verbs automatically generate past tense using grammar rules
- Custom verbs can be added via API or config file
- Chinese comments indicate this is designed for Chinese-speaking students learning English
- All build scripts are executable and located in `scripts/` directory
- The project requires Python 3.12+ (enforced in `pyproject.toml`)
- Default port: 8089 (both development and production)
- Vite dev server proxies `/api/*` requests to `localhost:8089` for development
- Double-clicking the app automatically opens browser
