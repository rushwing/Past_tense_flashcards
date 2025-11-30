# Architecture - Data Flow & Initialization

## Your Understanding is 100% Correct! ✅

```
┌─────────────────────────────────────────────────────────────┐
│                   INITIALIZATION (First Run)                 │
└─────────────────────────────────────────────────────────────┘

config.json                    elementary_verbs.json
    ↓                                  ↓
    └──────────────┬───────────────────┘
                   ↓
         ┌─────────────────┐
         │  init_db()      │
         │  (only once!)   │
         └─────────────────┘
                   ↓
         ┌─────────────────────┐
         │  verbs_data.json    │  ← TinyDB
         │  (persisted)        │
         └─────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  RUNTIME (After First Run)                   │
└─────────────────────────────────────────────────────────────┘

         ┌─────────────────────┐
         │  verbs_data.json    │  ← ALL reads/writes go here
         │  (TinyDB)           │
         └─────────────────────┘
                   ↑
                   │
        ┌──────────┴──────────┐
        │                     │
    Get Quiz              Add Word (GUI)
    Update Progress       Import More
    Check Stats           Custom Verbs
```

## Detailed Flow

### 1. **First Run** (Database Empty)

```python
# database.py - init_db()
if not verbs_table.all():  # Database is empty
    # Load from config.json
    config = load_config()
    seed_verbs = config['seed_verbs']

    # Insert into TinyDB
    for verb in seed_verbs['regular']:
        verbs_table.insert(verb)  # → verbs_data.json

    for verb in seed_verbs['irregular']:
        verbs_table.insert(verb)  # → verbs_data.json

    # Optional: auto-import elementary verbs
    if config['settings']['auto_import_online']:
        import_elementary_verbs()  # → verbs_data.json
```

**Result**: `verbs_data.json` now contains all verbs

### 2. **Subsequent Runs** (Database Exists)

```python
# database.py - init_db()
if not verbs_table.all():  # False - database has data
    # SKIP initialization
    pass

# All operations read from verbs_data.json
get_next_question()     # Read from TinyDB
update_progress()       # Write to TinyDB
add_custom_verb()       # Write to TinyDB
```

**Result**: config.json is **never read again** after first run!

## GUI Features (Now Available!)

### Main View
```
🌟 动词变变变 🌟

[➕ 添加单词]  [📊 统计]

┌──────────────────────┐
│ 请选择正确的过去式：   │
│                      │
│      play            │
│                      │
│ [played] [plaied]    │
│ [plaid]  [playd]     │
└──────────────────────┘
```

### Add Word View
```
➕ 添加新单词

原型: [sing____]
过去式: [sang____]

[✓ 添加]  [✕ 取消]
```

### Stats View
```
📊 学习统计

📚 总单词数: 95
📝 规则动词: 75
⚡ 不规则动词: 15
✏️ 自定义单词: 5
📈 已练习: 42

[📥 导入小学高频词 (80+)]
[← 返回练习]
```

## Data Sources Priority

```
Priority 1: verbs_data.json (TinyDB)
    ↑
    │ Only if empty ↓
    │
Priority 2: config.json (initialization only)
    ↑
    │ Only if auto_import_online=true ↓
    │
Priority 3: elementary_verbs.json (optional expansion)
```

## File Roles Summary

| File | Purpose | When Used | Read/Write |
|------|---------|-----------|------------|
| `config.json` | Initial seed data | **Once** (first run) | Read-only |
| `elementary_verbs.json` | Optional word list | **Once** (if enabled) | Read-only |
| `verbs_data.json` | Runtime database | **Always** (every run) | Read + Write |

## Common Workflows

### Workflow 1: Parent Adds Words via GUI
```
1. Click "➕ 添加单词"
2. Enter: sing → sang
3. Click "✓ 添加"
   ↓
4. POST /api/add_verb
   ↓
5. verbs_table.insert()
   ↓
6. verbs_data.json updated
   ↓
7. New word appears in quiz immediately!
```

### Workflow 2: Import All Elementary Verbs
```
1. Click "📊 统计"
2. Click "📥 导入小学高频词"
   ↓
3. POST /api/import_elementary
   ↓
4. load_elementary_verbs()
   ↓
5. For each verb:
      generate_past_tense()
      verbs_table.insert()
   ↓
6. verbs_data.json now has 80+ more words!
```

### Workflow 3: Reset Everything
```bash
# Delete database to reinitialize
rm verbs_data.json  # (or ~/.past_tense_flashcards/verbs_data.json)

# Restart app
./VerbMaster

# init_db() runs again, loads from config.json
```

## Key Insights

1. ✅ **config.json is NOT a live config**
   - It's a **seed file** for initialization
   - Think of it as "default content"
   - Changes require deleting verbs_data.json and restarting

2. ✅ **verbs_data.json is the single source of truth**
   - All reads/writes go here
   - Survives app restarts
   - Can be edited manually (it's JSON)

3. ✅ **GUI additions are permanent**
   - Added via GUI → stored in TinyDB
   - Persists across restarts
   - No need to touch config.json

4. ✅ **Multiple ways to add words**
   - Edit config.json → delete DB → restart (for bulk initial setup)
   - Use GUI → instant, no restart needed (for ongoing additions)
   - Import elementary verbs → one-click bulk import

## Best Practices

**For Parents/Teachers:**
- Use GUI to add words as kids learn them
- Use "Import Elementary" button for bulk expansion
- Never edit verbs_data.json directly (use GUI or API)

**For Developers:**
- Edit config.json for default seed data
- Add new data/*.json files for curated word lists
- verbs_data.json is user data (don't commit to git)

This architecture separates **initial content** (config files) from **user data** (TinyDB), which is the industry standard approach!
