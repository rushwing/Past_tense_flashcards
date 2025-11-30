# Data Persistence & Recovery - Technical Details

## ✅ Yes, Everything is Automatically Saved!

### What Gets Saved

Every time a user answers a question, the following is persisted to disk:

1. **Verb Database** (`verbs_table`)
   - All verbs (base form, past tense, type)
   - Regular, irregular, and custom verbs

2. **Progress Tracking** (`progress_table`)
   - `verb_id`: Which verb
   - `level`: SRS proficiency level (0-8)
   - `next_review`: When to show it again (Unix timestamp)
   - `last_reviewed`: When last answered

3. **Wrong Answers are Prioritized**
   - When answer is wrong: level resets to 0, `next_review` = now
   - Next quiz will prioritize this verb for immediate review
   - Implements Ebbinghaus forgetting curve

## Recovery on Restart

**User quits/interrupts app** → All progress is saved
**User restarts app** → Automatically loads from `verbs_data.json`
**Continues exactly where they left off** → No data loss!

## File Locations (Critical for Nuitka)

### Development Mode
```
./verbs_data.json           ← User progress (TinyDB)
./backend/config.json       ← Configuration (read-only)
./backend/data/            ← Word lists (read-only)
```

### Compiled Executable (Nuitka --onefile)

**User Data (Writable)**:
```
~/.past_tense_flashcards/verbs_data.json
```
Stored in home directory because:
- Executable is read-only
- macOS/Linux permissions
- User can delete to reset progress

**Bundled Resources (Read-only)**:
```
VerbMaster (executable)
  └── [temp extraction directory]
      ├── config.json
      ├── data/elementary_verbs.json
      └── static_dist/ (frontend)
```

Nuitka extracts these at runtime to temp directory.

## How It Works in Code

### 1. Database Initialization
```python
# database.py
def get_data_directory():
    if sys.frozen:  # Compiled executable
        return os.path.expanduser("~/.past_tense_flashcards")
    else:  # Development
        return os.getcwd()

db_path = os.path.join(get_data_directory(), 'verbs_data.json')
db = TinyDB(db_path)
```

### 2. Resource Loading
```python
def get_resource_path(relative_path):
    if sys.frozen:  # Compiled
        # Nuitka extracts bundled files here
        return os.path.join(os.path.dirname(sys.argv[0]), relative_path)
    else:  # Development
        return os.path.join(__file__, '..', relative_path)

config = load_json(get_resource_path('config.json'))
```

### 3. Progress Tracking
```python
def update_progress(verb_id, is_correct):
    # Calculate next review time using SRS
    next_time, new_level = calculate_next_review(current_level, is_correct)

    # Automatically persists to disk
    progress_table.upsert({
        'verb_id': verb_id,
        'level': new_level,
        'next_review': next_time,
        'last_reviewed': time.time()
    })
```

### 4. Recovery on Startup
```python
def get_next_question():
    # Prioritize words due for review (wrong answers)
    due_items = progress_table.search(Query().next_review <= now)

    if due_items:
        return due_items[0]  # Wrong answers first!
    else:
        return random.choice(all_verbs)  # New words
```

## Nuitka Build Configuration

```python
# backend_build.py
nuitka_cmd = (
    "nuitka "
    "--onefile "
    "--include-data-file=backend/config.json=config.json "
    "--include-data-dir=backend/data=data "
    "--include-data-dir=frontend/dist=static_dist "
    "src/main.py"
)
```

**Why this works**:
1. `--include-data-file` bundles config.json into executable
2. `--include-data-dir` bundles entire data/ directory
3. At runtime, Nuitka extracts these to temp directory
4. `get_resource_path()` finds them via `sys.argv[0]`
5. User data goes to `~/.past_tense_flashcards/` (writable)

## Testing Persistence

### Test 1: Answer some questions
```bash
./VerbMaster
# Answer 5 questions (2 wrong, 3 right)
# Quit app (Ctrl+C)
```

### Test 2: Restart and verify
```bash
./VerbMaster
# Should show the 2 wrong answers first!
# Check: cat ~/.past_tense_flashcards/verbs_data.json
```

### Test 3: Reset progress
```bash
rm ~/.past_tense_flashcards/verbs_data.json
./VerbMaster
# Fresh start with seed words from config.json
```

## Common Issues & Solutions

**Issue**: Database not found after restart
- **Cause**: Wrong path in compiled executable
- **Fix**: Check `get_data_directory()` returns writable location

**Issue**: Config not loaded
- **Cause**: Nuitka didn't bundle config.json
- **Fix**: Verify `--include-data-file` in build command

**Issue**: Progress lost
- **Cause**: Database in temp directory that gets cleaned
- **Fix**: Store in `~/.past_tense_flashcards/` (permanent)

## Best Practices

1. ✅ **User data** → Home directory (writable, persistent)
2. ✅ **App resources** → Bundled in executable (read-only)
3. ✅ **Auto-save every action** → No manual save button needed
4. ✅ **Graceful degradation** → Works even if config missing (defaults)
5. ✅ **Cross-platform paths** → `os.path.join()`, `expanduser()`

This matches industry standards for desktop applications!
