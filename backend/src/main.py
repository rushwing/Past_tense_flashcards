from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import sys

# Use absolute imports only to avoid issues with Nuitka compilation
# This works in both development and compiled modes
import database
import models

app = FastAPI()

# 允许跨域 (开发环境用)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
database.init_db()

@app.get("/api/quiz", response_model=models.QuizResponse)
def get_quiz():
    return database.get_next_question()

@app.post("/api/submit")
def submit_answer(req: models.QuizRequest):
    database.update_progress(req.verb_id, req.is_correct)
    return {"status": "success"}

@app.post("/api/add_verb")
def add_verb(item: models.VerbItem):
    return database.add_custom_verb(item.base_form, item.past_tense, item.type)

@app.post("/api/import_elementary")
def import_elementary():
    """Manually trigger import of elementary verbs from data file."""
    count = database.import_elementary_verbs()
    return {"status": "success", "imported": count}

@app.get("/api/stats")
def get_stats():
    """Get statistics about the verb database."""
    return database.get_stats()

@app.get("/api/verbs")
def get_all_verbs():
    """Get all verbs in the database (for autocomplete and viewing)."""
    return database.get_all_verbs()

@app.delete("/api/verb/{verb_id}")
def delete_verb(verb_id: int):
    """Delete a custom verb and all its progress records."""
    return database.delete_custom_verb(verb_id)

@app.put("/api/verb/{verb_id}")
def update_verb(verb_id: int, item: models.VerbItem):
    """Update a custom verb and reset its progress."""
    return database.update_custom_verb(verb_id, item.base_form, item.past_tense, item.type)

@app.post("/api/reset_history")
def reset_learning_history():
    """Reset all learning progress but keep vocabulary."""
    return database.reset_learning_history()

@app.post("/api/factory_reset")
def factory_reset():
    """Complete factory reset: delete all words and progress."""
    return database.factory_reset()

# 挂载前端静态文件 (生产环境用)
# 确保在打包前运行了 npm run build，并将 dist 文件夹放在正确位置

# Determine the static files directory
# Detect if running as Nuitka compiled binary
# Nuitka sets __compiled__ module attribute or runs from temp extraction dir
is_nuitka_compiled = (
    getattr(sys, 'frozen', False) or
    '__compiled__' in globals() or
    'var/folders' in os.path.abspath(__file__) or  # macOS temp pattern
    'AppData/Local/Temp' in os.path.abspath(__file__)  # Windows temp pattern
)

if is_nuitka_compiled:
    # Running as compiled executable
    # Nuitka onefile extracts to temp dir and __file__ points to extracted location
    # Use __file__ to find the extracted resources directory
    base_path = os.path.dirname(os.path.abspath(__file__))
    static_dir = os.path.join(base_path, "static_dist")
    print(f"[Nuitka] Detected compiled mode")
    print(f"[Nuitka] __file__: {__file__}")
    print(f"[Nuitka] Base path: {base_path}")
    print(f"[Nuitka] Looking for static_dist at: {static_dir}")
else:
    # Running in development mode
    # Get the project root (two levels up from backend/src/)
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    static_dir = os.path.join(project_root, "frontend", "dist")
    print(f"[Dev] Project root: {project_root}")
    print(f"[Dev] Static dir: {static_dir}")

if os.path.exists(static_dir):
    print(f"Mounting static files from: {static_dir}")
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    print(f"Warning: Static files directory not found: {static_dir}")


# Main entry point for compiled executable
if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading
    import time

    PORT = 8089
    HOST = "127.0.0.1"
    URL = f"http://{HOST}:{PORT}"

    def open_browser():
        """Open browser after a short delay to ensure server is ready."""
        time.sleep(1.5)  # Wait for server to start
        print(f"  🌐 Opening browser...")
        webbrowser.open(URL)

    print("=" * 60)
    print("  🌟 Past Tense Flashcards - Starting Server")
    print("=" * 60)
    print(f"  📡 Server starting at: {URL}")
    print(f"  🚀 Browser will open automatically...")
    print(f"  ⏹  Press Ctrl+C to stop")
    print("=" * 60)

    # Start browser in a separate thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()

    # Start server
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")
