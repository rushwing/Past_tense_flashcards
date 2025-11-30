from tinydb import TinyDB, Query
import random
import time
import json
import os
import sys

# VerbItem not actually used in this file - removed unused import


def get_data_directory():
    """
    Get the directory where user data (database) should be stored.
    For compiled executable: use user's home directory
    For development: use current directory
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled executable - store in user's home directory
        home = os.path.expanduser("~")
        data_dir = os.path.join(home, ".past_tense_flashcards")
        os.makedirs(data_dir, exist_ok=True)
        return data_dir
    else:
        # Running in development - use current directory
        return os.getcwd()


# Initialize database with appropriate path
db_path = os.path.join(get_data_directory(), 'verbs_data.json')
print(f"Database location: {db_path}")

db = TinyDB(db_path)
verbs_table = db.table('verbs')
progress_table = db.table('progress')


def get_resource_path(relative_path):
    """
    Get absolute path to resource, works for dev and for Nuitka compiled exe.
    For Nuitka onefile, bundled files are extracted to a temp directory.
    """
    # Detect if running as Nuitka compiled binary
    is_nuitka_compiled = (
        getattr(sys, 'frozen', False) or
        '__compiled__' in globals() or
        'var/folders' in os.path.abspath(__file__) or  # macOS temp pattern
        'AppData/Local/Temp' in os.path.abspath(__file__)  # Windows temp pattern
    )

    if is_nuitka_compiled:
        # Running as compiled executable
        # Nuitka onefile extracts to temp directory - use __file__ to find it
        base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, relative_path)
    else:
        # Running in development
        base_path = os.path.dirname(__file__)
        return os.path.join(base_path, '..', relative_path)


def load_config():
    """Load configuration from config.json file."""
    config_path = get_resource_path('config.json')

    if os.path.exists(config_path):
        print(f"Loading config from: {config_path}")
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        print(f"Warning: config.json not found at {config_path}, using defaults")
        return get_default_config()


def get_default_config():
    """Default configuration if config.json is not found."""
    return {
        "seed_verbs": {
            "regular": [
                {"base": "play", "past": "played"},
                {"base": "watch", "past": "watched"},
                {"base": "clean", "past": "cleaned"},
            ],
            "irregular": [
                {"base": "go", "past": "went"},
                {"base": "eat", "past": "ate"},
            ]
        },
        "settings": {
            "auto_import_online": False,
            "max_words": 500
        }
    }


def load_elementary_verbs():
    """Load expanded elementary verb list from data file."""
    data_path = get_resource_path(os.path.join('data', 'elementary_verbs.json'))

    if not os.path.exists(data_path):
        print(f"Elementary verbs not found at: {data_path}")
        return []

    try:
        print(f"Loading elementary verbs from: {data_path}")
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('regular_verbs', [])
    except Exception as e:
        print(f"Warning: Could not load elementary_verbs.json: {e}")
        return []


def generate_regular_past_tense(base_form):
    """
    Generate past tense for regular verbs following English rules.
    This is a simplified version - handles most common cases.
    """
    # Rule 1: Ends with 'e' -> add 'd'
    if base_form.endswith('e'):
        return base_form + 'd'

    # Rule 2: Ends with consonant + 'y' -> change 'y' to 'ied'
    if len(base_form) >= 2 and base_form[-1] == 'y' and base_form[-2] not in 'aeiou':
        return base_form[:-1] + 'ied'

    # Rule 3: Short verb ending in consonant-vowel-consonant -> double last letter + 'ed'
    # (e.g., stop -> stopped, but NOT 'open' -> 'openned')
    if len(base_form) >= 3:
        if (base_form[-1] not in 'aeiouwxy' and
            base_form[-2] in 'aeiou' and
            base_form[-3] not in 'aeiou'):
            # Common short verbs that double
            if base_form in ['stop', 'plan', 'prefer', 'occur', 'drop', 'shop']:
                return base_form + base_form[-1] + 'ed'

    # Default rule: add 'ed'
    return base_form + 'ed'


def migrate_add_source_tags():
    """
    Migration: Add 'source' tag to existing verbs that don't have it.
    This ensures backward compatibility with old databases.
    """
    all_verbs = verbs_table.all()
    migrated = 0

    for verb in all_verbs:
        if 'source' not in verb:
            # Assume old verbs without source tag are built-in
            verbs_table.update({'source': 'built-in'}, doc_ids=[verb.doc_id])
            migrated += 1

    if migrated > 0:
        print(f"  Migrated {migrated} verbs: added 'source' tag")


def init_db():
    """Initialize database with verbs from config.json."""
    if not verbs_table.all():
        print("Initializing Database from config.json...")

        # Load config
        config = load_config()
        seed_verbs = config.get('seed_verbs', {})

        # Insert regular verbs from config
        regular_verbs = seed_verbs.get('regular', [])
        for verb in regular_verbs:
            verbs_table.insert({
                "base_form": verb['base'],
                "past_tense": verb['past'],
                "type": "regular",
                "source": "built-in"  # Add source tag
            })
        print(f"  Loaded {len(regular_verbs)} regular verbs from config")

        # Insert irregular verbs from config
        irregular_verbs = seed_verbs.get('irregular', [])
        for verb in irregular_verbs:
            verbs_table.insert({
                "base_form": verb['base'],
                "past_tense": verb['past'],
                "type": "irregular",
                "source": "built-in"  # Add source tag
            })
        print(f"  Loaded {len(irregular_verbs)} irregular verbs from config")

        # Optionally load additional elementary verbs
        if config.get('settings', {}).get('auto_import_online', False):
            import_elementary_verbs()
    else:
        # Run migration for existing databases
        migrate_add_source_tags()


def import_elementary_verbs():
    """Import additional regular verbs from elementary_verbs.json."""
    print("Importing elementary verbs...")

    elementary = load_elementary_verbs()
    imported = 0

    for base_form in elementary:
        # Check if already exists
        existing = verbs_table.search(Query().base_form == base_form)
        if not existing:
            past_tense = generate_regular_past_tense(base_form)
            verbs_table.insert({
                "base_form": base_form,
                "past_tense": past_tense,
                "type": "regular",
                "source": "built-in"  # Add source tag
            })
            imported += 1

    print(f"  Imported {imported} additional regular verbs")
    return imported


def get_next_question():
    """
    获取下一题：优先获取复习时间已到的错题/旧题，否则随机获取新题
    """
    import wrong_answers_gen

    UserQ = Query()
    now = time.time()

    # 1. 查找需要复习的词 (next_review <= now)
    # Only return verbs that are actually due (not in the future)
    due_items = progress_table.search(UserQ.next_review <= now)

    target_verb = None

    if due_items:
        # 有到期复习的词，取第一个
        record = due_items[0]
        target_verb = verbs_table.get(doc_id=record['verb_id'])
    else:
        # 没有需要复习的，随机抽取一个未练习或练习过的新词
        all_verbs = verbs_table.all()

        # Prefer verbs that haven't been practiced yet
        practiced_ids = {p['verb_id'] for p in progress_table.all()}
        unpracticed = [v for v in all_verbs if v.doc_id not in practiced_ids]

        if unpracticed:
            target_verb = random.choice(unpracticed)
        else:
            # All verbs have been practiced, pick any
            target_verb = random.choice(all_verbs)

    # Generate smart distractors using wrong answer patterns
    # This makes the quiz more challenging and educational
    distractors = wrong_answers_gen.generate_wrong_answers(
        target_verb['base_form'],
        target_verb['past_tense'],
        count=3
    )

    # Build options list
    options = distractors + [target_verb['past_tense']]
    random.shuffle(options)

    return {
        "verb_id": target_verb.doc_id,
        "base_form": target_verb['base_form'],
        "options": options,
        "correct_option": target_verb['past_tense']
    }


def update_progress(verb_id: int, is_correct: bool):
    # Use absolute import only to avoid issues with Nuitka compilation
    import srs_logic

    UserQ = Query()
    record = progress_table.get(UserQ.verb_id == verb_id)

    current_level = record['level'] if record else 0

    next_time, new_level = srs_logic.calculate_next_review(current_level, is_correct)

    progress_table.upsert({
        'verb_id': verb_id,
        'level': new_level,
        'next_review': next_time,
        'last_reviewed': time.time()
    }, UserQ.verb_id == verb_id)


def add_custom_verb(base: str, past: str, verb_type: str = "irregular"):
    """
    Add a custom verb to the database.

    Args:
        base: Base form of the verb
        past: Past tense form
        verb_type: Either "regular" or "irregular" (default: "irregular")
    """
    # Check if already exists
    existing = verbs_table.search(Query().base_form == base)
    if existing:
        return {"status": "exists", "message": f"Verb '{base}' already exists"}

    verbs_table.insert({
        "base_form": base,
        "past_tense": past,
        "type": verb_type,
        "source": "custom"  # Tag to distinguish user-added vs built-in
    })
    return {"status": "added"}


def get_stats():
    """Get statistics about the verb database."""
    all_verbs = verbs_table.all()
    regular = len([v for v in all_verbs if v.get('type') == 'regular'])
    irregular = len([v for v in all_verbs if v.get('type') == 'irregular'])
    custom_count = len([v for v in all_verbs if v.get('source') == 'custom'])
    builtin_count = len(all_verbs) - custom_count

    # Count progress by level
    all_progress = progress_table.all()
    level_counts = {}
    for p in all_progress:
        level = p.get('level', 0)
        level_counts[level] = level_counts.get(level, 0) + 1

    # Count how many are due for review now
    now = time.time()
    due_count = len([p for p in all_progress if p.get('next_review', 0) <= now])

    # Count unique practiced words (words that have progress records)
    practiced_count = len(all_progress)

    # Count unpracticed words
    practiced_ids = {p['verb_id'] for p in all_progress}
    unpracticed_count = len(all_verbs) - practiced_count

    return {
        "total_verbs": len(all_verbs),
        "regular": regular,
        "irregular": irregular,
        "custom": custom_count,
        "builtin": builtin_count,
        "practiced": practiced_count,  # Unique words with at least 1 attempt
        "unpracticed": unpracticed_count,  # Never practiced
        "due_for_review": due_count,  # Due now
        "level_distribution": level_counts
    }


def get_all_verbs():
    """Get all verbs in the database, sorted alphabetically."""
    all_verbs = verbs_table.all()
    # Sort by base_form alphabetically
    sorted_verbs = sorted(all_verbs, key=lambda v: v.get('base_form', ''))
    return {
        "verbs": [
            {
                "id": v.doc_id,  # Include doc_id for edit/delete operations
                "base_form": v['base_form'],
                "past_tense": v['past_tense'],
                "type": v.get('type', 'unknown'),
                "source": v.get('source', 'built-in')  # custom or built-in
            }
            for v in sorted_verbs
        ]
    }


def delete_custom_verb(verb_id: int):
    """
    Delete a custom verb and all its progress records.
    Only custom verbs can be deleted.

    Args:
        verb_id: The doc_id of the verb to delete

    Returns:
        dict with status and message
    """
    # Check if verb exists and is custom
    verb = verbs_table.get(doc_id=verb_id)
    if not verb:
        return {"status": "error", "message": "Verb not found"}

    if verb.get('source') != 'custom':
        return {"status": "error", "message": "Cannot delete built-in verbs"}

    # Delete associated progress records
    UserQ = Query()
    progress_table.remove(UserQ.verb_id == verb_id)

    # Delete the verb itself
    verbs_table.remove(doc_ids=[verb_id])

    return {"status": "success", "message": f"Deleted '{verb['base_form']}'"}


def update_custom_verb(verb_id: int, base_form: str, past_tense: str, verb_type: str):
    """
    Update a custom verb and reset all its progress records.
    Only custom verbs can be updated.

    Args:
        verb_id: The doc_id of the verb to update
        base_form: New base form
        past_tense: New past tense
        verb_type: "regular" or "irregular"

    Returns:
        dict with status and message
    """
    # Check if verb exists and is custom
    verb = verbs_table.get(doc_id=verb_id)
    if not verb:
        return {"status": "error", "message": "Verb not found"}

    if verb.get('source') != 'custom':
        return {"status": "error", "message": "Cannot edit built-in verbs"}

    # Check if new base_form conflicts with existing verb (excluding current one)
    UserQ = Query()
    existing = verbs_table.search((UserQ.base_form == base_form) & (UserQ.base_form != verb['base_form']))
    if existing:
        return {"status": "error", "message": f"Verb '{base_form}' already exists"}

    # Delete associated progress records (reset learning progress)
    progress_table.remove(UserQ.verb_id == verb_id)

    # Update the verb
    verbs_table.update({
        'base_form': base_form,
        'past_tense': past_tense,
        'type': verb_type,
        'source': 'custom'
    }, doc_ids=[verb_id])

    return {"status": "success", "message": f"Updated '{base_form}'"}


def reset_learning_history():
    """
    Reset all learning progress but keep vocabulary.
    Clears all records from the progress table.

    Returns:
        dict with status and count of cleared records
    """
    count = len(progress_table.all())
    progress_table.truncate()
    return {"status": "success", "message": f"Cleared {count} progress records", "count": count}


def factory_reset():
    """
    Complete factory reset: Delete all words and progress, then reinitialize.

    Returns:
        dict with status and counts
    """
    verb_count = len(verbs_table.all())
    progress_count = len(progress_table.all())

    # Clear all tables
    verbs_table.truncate()
    progress_table.truncate()

    # Reinitialize with default config data
    print("Reinitializing database after factory reset...")
    config = load_config()
    seed_verbs = config.get('seed_verbs', {})

    # Insert regular verbs from config
    regular_verbs = seed_verbs.get('regular', [])
    for verb in regular_verbs:
        verbs_table.insert({
            "base_form": verb['base'],
            "past_tense": verb['past'],
            "type": "regular",
            "source": "built-in"
        })

    # Insert irregular verbs from config
    irregular_verbs = seed_verbs.get('irregular', [])
    for verb in irregular_verbs:
        verbs_table.insert({
            "base_form": verb['base'],
            "past_tense": verb['past'],
            "type": "irregular",
            "source": "built-in"
        })

    new_count = len(regular_verbs) + len(irregular_verbs)

    return {
        "status": "success",
        "message": f"Factory reset complete: Deleted {verb_count} verbs, reloaded {new_count} default verbs",
        "verbs_deleted": verb_count,
        "progress_deleted": progress_count,
        "verbs_reloaded": new_count
    }
