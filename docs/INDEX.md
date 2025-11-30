# Documentation

Welcome to the Past Tense Flashcards documentation!

## For Users

- **[User Guide](#user-guide)** - How to use the app
- **[Adding Words](VOCABULARY.md)** - Different ways to add vocabulary
- **[FAQ](#faq)** - Common questions

## For Developers

- **[../CLAUDE.md](../CLAUDE.md)** - Complete development guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Data flow and system design
- **[PERSISTENCE.md](PERSISTENCE.md)** - How data is saved and recovered

## User Guide

### Getting Started

1. **First Launch**: App initializes with 15-30 seed words from `config.json`
2. **Answer Questions**: Choose the correct past tense
3. **Track Progress**: Wrong answers are prioritized for review
4. **Add More Words**: Use the GUI or import elementary verbs

### Using the App

#### Main Quiz Screen
- Shows a verb in base form
- Choose from 4 past tense options
- Immediate feedback (green = correct, red = wrong)
- Automatic progression to next word

#### Adding Words
1. Click `➕ 添加单词` button
2. Enter base form (e.g., "sing")
3. Enter past tense (e.g., "sang")
4. Click `✓ 添加`

#### Viewing Stats
1. Click `📊 统计` button
2. See total words, types, and progress
3. Option to import 80+ elementary verbs

### Spaced Repetition System (SRS)

The app uses the **Ebbinghaus forgetting curve**:

| Level | Next Review | When Used |
|-------|-------------|-----------|
| 0 | Immediate | Wrong answer or new word |
| 1 | 5 minutes | First correct |
| 2 | 30 minutes | Second correct |
| 3 | 12 hours | Third correct |
| 4 | 1 day | Getting better |
| 5 | 2 days | Pretty good |
| 6 | 4 days | Good mastery |
| 7 | 7 days | Strong retention |
| 8 | 15 days | Mastered! |

**How it works:**
- ✅ Answer correctly → Level increases → Review interval gets longer
- ❌ Answer wrong → Level resets to 0 → Review immediately

### Data Persistence

**Everything is automatically saved!**
- Progress saved after each answer
- Can quit anytime and resume exactly where you left off
- Database stored at:
  - Development: `./verbs_data.json`
  - Executable: `~/.past_tense_flashcards/verbs_data.json`

### Resetting Progress

**To start fresh:**
```bash
# For executable
rm ~/.past_tense_flashcards/verbs_data.json

# For development
rm verbs_data.json

# Then restart the app
```

## FAQ

### Q: Where are my words stored?
**A**: In `verbs_data.json` - for the executable, it's in `~/.past_tense_flashcards/`

### Q: Can I add words while using the app?
**A**: Yes! Click `➕ 添加单词` - words are added immediately, no restart needed.

### Q: How do I add many words at once?
**A**: Use the `📥 导入小学高频词` button in the stats screen to import 80+ elementary verbs.

### Q: What's the difference between config.json and the database?
**A**:
- `config.json` = Initial seed data (used only on first run)
- `verbs_data.json` = Live database (all reads/writes go here)

See [ARCHITECTURE.md](ARCHITECTURE.md) for details.

### Q: Can I use this offline?
**A**: Yes! Once the executable is built, everything works offline. All word lists are bundled.

### Q: How do I update the word list in the executable?
**A**:
1. Edit `backend/config.json` to add new seed words
2. Rebuild: `python scripts/build.py --clean`
3. Users can also add words via the GUI without rebuilding

### Q: Is my progress backed up?
**A**: Progress is stored in `~/.past_tense_flashcards/verbs_data.json`. You can back up this file manually.

### Q: Can I share my word list with others?
**A**: Yes! Share your `verbs_data.json` file or export it. (Export feature coming soon!)

## Getting Help

- **Bug Reports**: [GitHub Issues](https://github.com/anthropics/claude-code/issues)
- **Documentation**: See files in this `docs/` folder
- **Development Guide**: See [../CLAUDE.md](../CLAUDE.md)

## Contributing

See [../CLAUDE.md](../CLAUDE.md) for:
- Code structure
- Build process
- Testing
- Code quality standards
