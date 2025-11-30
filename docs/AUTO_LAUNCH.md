# Auto-Launch Browser Feature

## Overview

When you double-click `VerbMaster.app`, it automatically:
1. ✅ Starts server on `http://localhost:8089`
2. ✅ Opens your default browser to the app
3. ✅ Shows startup progress in terminal (if visible)

## How It Works

### Code Implementation

```python
# backend/src/main.py
if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading
    import time

    PORT = 8089
    HOST = "127.0.0.1"
    URL = f"http://{HOST}:{PORT}"

    def open_browser():
        """Open browser after server is ready."""
        time.sleep(1.5)  # Wait for server to start
        webbrowser.open(URL)

    # Start browser in background thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()

    # Start server (blocks main thread)
    uvicorn.run(app, host=HOST, port=PORT)
```

### Flow Diagram

```
User double-clicks VerbMaster.app
         ↓
main.py __main__ executes
         ↓
    ┌────┴────┐
    │         │
Thread 1   Thread 2
(Main)     (Browser)
    │         │
    │    Sleep 1.5s
    │         ↓
Start     webbrowser.open()
Server        ↓
    │    Browser opens
    │    to localhost:8089
    ↓         │
Server    Thread exits
Running   (daemon)
    │
  Ctrl+C
    ↓
  Exits
```

## User Experience

### Desktop Experience
1. Double-click `VerbMaster.app` in Finder
2. App icon appears in Dock
3. Browser window opens automatically
4. Start learning!

### Console Output
```
============================================================
  🌟 Past Tense Flashcards - Starting Server
============================================================
  📡 Server starting at: http://127.0.0.1:8089
  🚀 Browser will open automatically...
  ⏹  Press Ctrl+C to stop
============================================================
  🌐 Opening browser...
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://127.0.0.1:8089
```

## Port Selection: Why 8089?

**Chosen:** `8089`

**Reasons:**
- ✅ Not commonly used (avoids conflicts)
- ✅ Above 8000 (common dev ports)
- ✅ Easy to remember (8089)
- ✅ Not system/privileged port (< 1024)

**Common ports to avoid:**
- `8000` - Django, FastAPI dev default
- `8080` - HTTP proxy, Jenkins
- `8888` - Jupyter Notebook
- `3000` - React, Node.js dev servers
- `5000` - Flask default

## Browser Selection

Uses Python's `webbrowser` module which:
- Opens system default browser
- Works on macOS, Windows, Linux
- Handles different browsers automatically

**Priority order (macOS):**
1. Safari (if default)
2. Chrome (if default)
3. Firefox (if default)
4. System default browser

## Customization

### Change Port

Edit `backend/src/main.py`:
```python
PORT = 9000  # Change to your preferred port
```

Then rebuild:
```bash
python scripts/build.py --clean
```

### Disable Auto-Launch

Edit `backend/src/main.py`:
```python
# Comment out browser launch
# browser_thread = threading.Thread(target=open_browser, daemon=True)
# browser_thread.start()
```

### Change Browser Behavior

```python
# Open in new window
webbrowser.open_new(URL)

# Open in new tab (if browser already running)
webbrowser.open_new_tab(URL)

# Use specific browser
chrome = webbrowser.get('chrome')
chrome.open(URL)
```

## Development vs Production

### Development Mode
```bash
# Manual control - no auto-launch
cd backend
python -m uvicorn src.main:app --reload --port 8089
```

### Production Mode (Compiled App)
```bash
# Auto-launch enabled
open dist/VerbMaster.app
# Browser opens automatically to localhost:8089
```

## Troubleshooting

### Browser doesn't open
**Cause:** Server takes longer than 1.5s to start
**Solution:** Increase delay in `open_browser()`:
```python
time.sleep(3.0)  # Wait longer
```

### Port already in use
**Error:** `OSError: [Errno 48] Address already in use`
**Solution:**
```bash
# Find and kill process using port 8089
lsof -ti:8089 | xargs kill -9

# Or change port in main.py
```

### Browser opens but shows error
**Cause:** Static files not bundled correctly
**Solution:**
```bash
# Rebuild with clean flag
python scripts/build.py --clean
```

### Multiple browser windows open
**Cause:** App launched multiple times
**Solution:** Check if app is already running in Dock

## Security Considerations

### Why 127.0.0.1 (localhost)?
- ✅ Only accessible from your computer
- ✅ Not exposed to network
- ✅ Safe for local use

**Don't use:**
- ❌ `0.0.0.0` - Exposes to all network interfaces
- ❌ Public IP - Security risk

### CORS Settings
Current settings allow all origins (development):
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ⚠️ Development only
)
```

For production, restrict to localhost:
```python
allow_origins=["http://127.0.0.1:8089"],
```

## Best Practices

1. ✅ **Use localhost (127.0.0.1)** for security
2. ✅ **Non-common port** to avoid conflicts
3. ✅ **Daemon thread** for browser (exits with main)
4. ✅ **Delay before opening** (ensure server ready)
5. ✅ **Clear user feedback** (console messages)

## Industry Examples

Similar auto-launch behavior:
- **Jupyter Notebook** - Opens browser on `jupyter notebook`
- **Streamlit** - Auto-opens on `streamlit run`
- **TensorBoard** - Opens browser on start
- **Local dev servers** - Common pattern for desktop apps

This provides a **professional, user-friendly experience** for non-technical users!
