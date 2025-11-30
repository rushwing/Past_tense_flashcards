# Vocabulary Data Files

This directory contains extended vocabulary lists for the flashcard application.

## Files

### `elementary_verbs.json`
High-frequency regular verbs for elementary school students (grades 1-5).

**Source**: Common Core State Standards
**Total**: 80+ regular verbs
**Past tense generation**: Automatic using English grammar rules

## Adding More Words

### Option 1: Edit config.json (Recommended for parents/teachers)

Edit `backend/config.json` to add words that your kids are currently learning:

```json
{
  "seed_verbs": {
    "regular": [
      {"base": "jump", "past": "jumped"},
      {"base": "climb", "past": "climbed"}
    ],
    "irregular": [
      {"base": "run", "past": "ran"},
      {"base": "swim", "past": "swam"}
    ]
  }
}
```

After editing, delete `verbs_data.json` and restart the app.

### Option 2: Use the Import Feature

Set `auto_import_online: true` in `config.json` to automatically load all elementary verbs on first run.

### Option 3: Create Custom Data Files

Create new JSON files in this directory following the same format as `elementary_verbs.json`.

## Online Resources for Vocabulary

### Free APIs (No API key required)
- **Datamuse API**: https://www.datamuse.com/api/
  - Query verbs by topic, frequency, etc.
  - Example: `https://api.datamuse.com/words?rel_trg=verb&max=100`

### Curated Lists
- **GitHub - English Verbs**: Search for "english-verbs" repositories
- **Oxford 3000**: Most important words to learn (requires manual extraction)
- **Common Core Vocabulary**: Standards-based word lists

## Industry Standard Practice

Most educational apps use a **hybrid approach**:

1. **Local JSON** (Offline-first)
   - Core vocabulary bundled with app
   - Fast, works offline
   - Parent/teacher can customize

2. **Downloadable Packs** (On-demand)
   - Grade-level word packs
   - Topic-based (animals, food, etc.)
   - Downloaded once, cached locally

3. **Cloud Sync** (Optional, advanced)
   - Sync progress across devices
   - Teacher dashboards
   - Analytics and reporting

**For this app**: We use approach #1 (local JSON) with option to expand to #2 (downloadable packs).

## Regular Verb Grammar Rules

The app automatically generates past tense for regular verbs:

- **Rule 1**: Ends with 'e' → add 'd' (love → loved)
- **Rule 2**: Consonant + 'y' → change to 'ied' (study → studied)
- **Rule 3**: CVC pattern → double + 'ed' (stop → stopped)
- **Default**: Add 'ed' (play → played)

This means you only need to provide the base form for regular verbs!
