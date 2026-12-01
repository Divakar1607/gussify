"""Localhost web server for GUESSIFY using FastAPI with Green Gradient UI."""

from pathlib import Path
from typing import Optional
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import uvicorn

from modules.guessing_game import DIFFICULTY_RANGES, NumberGuessingGame
from modules.history_manager import HistoryManager
from modules.word_analyzer import analyze_text

BASE_DIR = Path(__file__).resolve().parent
VIDEO_PATH = BASE_DIR / "gemini_generated_video_7c1f0ebb_gwr_video_mvp.mp4"
SAMPLE_PATH = BASE_DIR / "sample_files" / "sample.txt"

app = FastAPI(title="GUESSIFY", description="Guess Smart. Count Smarter.")
history_manager = HistoryManager()
current_game = NumberGuessingGame(difficulty="Medium")
current_guesses: list[int] = []


class GuessPayload(BaseModel):
    guess: str


class DifficultyPayload(BaseModel):
    difficulty: str


class AnalyzePayload(BaseModel):
    text: str
    source_name: str = "Pasted Text"


@app.get("/video")
def get_video() -> FileResponse:
    if not VIDEO_PATH.exists():
        raise HTTPException(status_code=404, detail="Intro video not found")
    return FileResponse(VIDEO_PATH, media_type="video/mp4")


@app.get("/api/sample")
def get_sample_text() -> dict:
    if not SAMPLE_PATH.exists():
        raise HTTPException(status_code=404, detail="Sample file not found")
    return {"text": SAMPLE_PATH.read_text(encoding="utf-8"), "source_name": "sample.txt"}


@app.get("/api/state")
def get_state() -> dict:
    return {
        "stats": history_manager.get_stats(),
        "recent_activity": history_manager.get_recent_activity(limit=6),
        "games": history_manager.get_games(),
        "game": {
            "difficulty": current_game.difficulty,
            "min_num": current_game.min_num,
            "max_num": current_game.max_num,
            "attempts": current_game.attempts,
            "max_attempts": current_game.max_attempts,
            "score": current_game.score,
            "is_over": current_game.is_over,
            "guesses": current_guesses,
        },
        "has_video": VIDEO_PATH.exists(),
    }


@app.post("/api/game/reset")
def reset_game(payload: Optional[DifficultyPayload] = None) -> dict:
    diff = payload.difficulty if payload else current_game.difficulty
    if diff not in DIFFICULTY_RANGES:
        raise HTTPException(status_code=400, detail="Invalid difficulty")
    current_game.reset(diff)
    current_guesses.clear()
    return {
        "difficulty": current_game.difficulty,
        "min_num": current_game.min_num,
        "max_num": current_game.max_num,
        "attempts": current_game.attempts,
        "max_attempts": current_game.max_attempts,
        "score": current_game.score,
        "is_over": current_game.is_over,
        "guesses": current_guesses,
    }


@app.get("/api/game/hint")
def get_hint() -> dict:
    if current_game.is_over:
        return {"hint": "Game is over! Click RESTART to play a new round."}
    secret = current_game.secret_number
    parity = "EVEN" if secret % 2 == 0 else "ODD"
    low = max(current_game.min_num, secret - 10)
    high = min(current_game.max_num, secret + 10)
    return {"hint": f"Hint: The secret number is {parity} and lies between {low} and {high}."}


@app.post("/api/game/guess")
def make_guess(payload: GuessPayload) -> dict:
    result = current_game.make_guess(payload.guess)
    if result.status in ("low", "high", "won", "lost"):
        try:
            current_guesses.append(int(payload.guess.strip()))
        except ValueError:
            pass
    if result.is_game_over and result.status in ("won", "lost"):
        history_manager.add_game(
            difficulty=current_game.difficulty,
            attempts=result.attempts,
            score=result.score,
            won=(result.status == "won"),
        )
    return {
        "status": result.status,
        "message": result.message,
        "attempts": result.attempts,
        "max_attempts": result.max_attempts,
        "score": result.score,
        "is_game_over": result.is_game_over,
        "guesses": current_guesses,
    }


@app.post("/api/analyzer/text")
def analyze_raw_text(payload: AnalyzePayload) -> dict:
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    res = analyze_text(payload.text, source_name=payload.source_name)
    history_manager.record_analysis(res.source_name, res.total_words)
    return {
        "source_name": res.source_name,
        "total_words": res.total_words,
        "total_characters": res.total_characters,
        "characters_no_spaces": res.characters_no_spaces,
        "total_lines": res.total_lines,
        "unique_words": res.unique_words,
        "word_frequencies": res.word_frequencies[:50],
        "top_10": res.top_10,
    }


@app.post("/api/analyzer/upload")
async def analyze_uploaded_file(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Please upload a .txt file")
    raw = await file.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    if not text.strip():
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    res = analyze_text(text, source_name=file.filename)
    history_manager.record_analysis(res.source_name, res.total_words)
    return {
        "source_name": res.source_name,
        "total_words": res.total_words,
        "total_characters": res.total_characters,
        "characters_no_spaces": res.characters_no_spaces,
        "total_lines": res.total_lines,
        "unique_words": res.unique_words,
        "word_frequencies": res.word_frequencies[:50],
        "top_10": res.top_10,
    }


@app.post("/api/history/clear")
def clear_history() -> dict:
    history_manager.clear_history()
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GUESSIFY – Guess Smart. Count Smarter.</title>
  <style>
    :root {
      --bg: linear-gradient(135deg, #030F09 0%, #071F14 50%, #04140D 100%);
      --sidebar: linear-gradient(180deg, #05170E 0%, #092618 100%);
      --topbar: rgba(7, 30, 19, 0.92);
      --card: linear-gradient(145deg, rgba(12, 43, 28, 0.92), rgba(7, 27, 18, 0.96));
      --border: #1C543A;
      --primary: linear-gradient(135deg, #059669, #10B981);
      --primary-solid: #10B981;
      --mint: #34D399;
      --lime: #84CC16;
      --teal: #14B8A6;
      --success: #22C55E;
      --warning: #F59E0B;
      --danger: #F43F5E;
      --text: #ECFDF5;
      --muted: #A7F3D0;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
    body { background: var(--bg); color: var(--text); height: 100vh; overflow: hidden; }
    #intro-overlay {
      position: fixed; inset: 0; background: #030D08; z-index: 100;
      display: flex; align-items: center; justify-content: center;
    }
    #intro-overlay video { max-width: 100%; max-height: 100%; }
    #skip-btn {
      position: fixed; right: 28px; bottom: 28px; z-index: 101;
      background: var(--primary); color: #03120A; border: none;
      padding: 10px 18px; border-radius: 10px; font-weight: 700; cursor: pointer;
    }
    .app { display: flex; height: 100vh; }
    .sidebar {
      width: 245px; background: var(--sidebar); border-right: 1px solid var(--border);
      padding: 24px 14px; display: flex; flex-direction: column;
    }
    .brand h1 {
      background: linear-gradient(90deg, #34D399, #A3E635);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      font-size: 26px; font-weight: 800;
    }
    .brand p { color: var(--muted); font-size: 12px; margin-bottom: 24px; opacity: 0.85; }
    .nav-btn {
      background: transparent; border: none; color: var(--muted); text-align: left;
      padding: 12px 14px; border-radius: 10px; font-weight: 600; cursor: pointer;
      margin-bottom: 6px; font-size: 14px; transition: 0.2s;
    }
    .nav-btn.active, .nav-btn:hover {
      background: var(--primary); color: #03120A; font-weight: 700;
    }
    .main { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
    .topbar {
      height: 60px; background: var(--topbar); border-bottom: 1px solid var(--border);
      display: flex; align-items: center; justify-content: space-between; padding: 0 24px;
    }
    .content { flex: 1; overflow-y: auto; padding: 20px 24px; }
    .page { display: none; }
    .page.active { display: block; }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 16px; padding: 22px; margin-bottom: 18px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
    }
    .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 18px; }
    .grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin-bottom: 18px; }
    .stat-val { font-size: 28px; font-weight: 800; margin-top: 6px; color: var(--mint); }
    .btn {
      background: var(--primary); color: #03120A; border: none; padding: 10px 18px;
      border-radius: 10px; font-weight: 700; cursor: pointer; transition: 0.2s;
    }
    .btn:hover { filter: brightness(1.12); transform: translateY(-1px); }
    .btn.teal { background: linear-gradient(135deg, #0D9488, #2DD4BF); color: #03120A; }
    .btn.outline { background: transparent; border: 1px solid var(--border); color: var(--mint); }
    .btn.danger { background: var(--danger); color: #fff; }
    input, textarea, select {
      background: #04130C; color: var(--text); border: 1px solid var(--border);
      border-radius: 10px; padding: 10px 14px; font-size: 14px;
    }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid var(--border); font-size: 13px; }
    th { color: var(--mint); }
    .pill {
      display: inline-block; padding: 4px 10px; border-radius: 999px;
      background: rgba(16, 185, 129, 0.16); border: 1px solid var(--border);
      color: var(--mint); font-size: 12px; font-weight: 700; margin: 3px;
    }
    .bar-row { display: flex; align-items: center; gap: 10px; margin: 7px 0; font-size: 13px; }
    .bar-label { width: 110px; color: var(--text); text-overflow: ellipsis; overflow: hidden; white-space: nowrap; }
    .bar-track { flex: 1; background: #04130C; height: 14px; border-radius: 7px; overflow: hidden; border: 1px solid var(--border); }
    .bar-fill { height: 100%; background: linear-gradient(90deg, #059669, #34D399, #A3E635); border-radius: 7px; }
  </style>
</head>
<body>
  <div id="intro-overlay">
    <video id="intro-video" autoplay muted playsinline src="/video"></video>
    <button id="skip-btn" onclick="endIntro()">Skip Intro ▶</button>
  </div>

  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <h1>GUESSIFY</h1>
        <p>Guess Smart. Count Smarter.</p>
      </div>
      <button class="nav-btn active" onclick="showPage('dashboard', this)">🏠 Dashboard</button>
      <button class="nav-btn" onclick="showPage('game', this)">🎯 Number Guessing Game</button>
      <button class="nav-btn" onclick="showPage('analyzer', this)">📊 Word Analyzer</button>
      <button class="nav-btn" onclick="showPage('history', this)">📜 Game History</button>
      <button class="nav-btn" onclick="showPage('about', this)">ℹ️ About Project</button>
    </aside>

    <div class="main">
      <header class="topbar">
        <h2 id="page-title">Dashboard</h2>
        <span style="color: var(--mint); font-size: 13px;">🌿 Emerald Edition • Python Playground</span>
      </header>

      <div class="content">
        <section id="page-dashboard" class="page active">
          <div class="card">
            <h1 style="color: var(--mint); font-size: 30px;">GUESSIFY</h1>
            <p style="color: var(--lime); font-weight: 600; margin: 4px 0 8px;">Guess Smart. Count Smarter.</p>
            <p style="color: var(--muted);">Welcome to GUESSIFY – Your Interactive Python Playground.</p>
          </div>
          <div class="grid-4">
            <div class="card"><div>GAMES PLAYED</div><div class="stat-val" id="st-played">0</div></div>
            <div class="card"><div>GAMES WON</div><div class="stat-val" id="st-won" style="color:var(--success)">0</div></div>
            <div class="card"><div>BEST SCORE</div><div class="stat-val" id="st-best" style="color:var(--lime)">0</div></div>
            <div class="card"><div>FILES ANALYZED</div><div class="stat-val" id="st-files" style="color:var(--teal)">0</div></div>
          </div>
          <div class="grid-2">
            <div class="card">
              <h3>🎯 NUMBER GUESSING GAME</h3>
              <p style="color:var(--muted); margin: 10px 0 16px;">Challenge yourself by guessing a randomly generated number with smart hints.</p>
              <button class="btn" onclick="showPage('game')">PLAY NOW →</button>
            </div>
            <div class="card">
              <h3>📊 WORD ANALYZER</h3>
              <p style="color:var(--muted); margin: 10px 0 16px;">Analyze text files, visualize top words, and export reports.</p>
              <button class="btn teal" onclick="showPage('analyzer')">ANALYZE TEXT →</button>
            </div>
          </div>
          <div class="card">
            <h3>🕒 RECENT ACTIVITY</h3>
            <div id="recent-list" style="margin-top: 12px; color: var(--muted);">No recent activity yet.</div>
          </div>
        </section>

        <section id="page-game" class="page">
          <div class="card">
            <h2>🎯 NUMBER GUESSING GAME</h2>
            <p style="color:var(--muted); margin-top:6px;">Guess the secret number within 10 attempts. Start with 100 points (-10 per wrong guess).</p>
            <div style="margin-top: 16px; display:flex; gap:12px; align-items:center; flex-wrap:wrap;">
              <label>Difficulty:</label>
              <select id="diff-select" onchange="resetGame(this.value)">
                <option value="Easy">Easy (1–50)</option>
                <option value="Medium" selected>Medium (1–100)</option>
                <option value="Hard">Hard (1–500)</option>
              </select>
              <span id="game-range" style="color:var(--mint); font-weight:600;">Range: 1 – 100</span>
            </div>
          </div>
          <div class="card" style="text-align:center;">
            <h3 id="game-feedback" style="color:var(--mint); margin-bottom:16px;">Enter your first guess below!</h3>
            <input id="guess-input" type="text" placeholder="Enter number..." style="width:220px; text-align:center; font-size:20px;" onkeydown="if(event.key==='Enter')submitGuess()" />
            <div style="margin-top:16px; display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
              <button class="btn" onclick="submitGuess()">GUESS</button>
              <button class="btn outline" onclick="getHint()">💡 SMART HINT</button>
              <button class="btn teal" onclick="resetGame()">RESTART</button>
            </div>
            <p id="game-metrics" style="margin-top:18px; color:var(--muted);">Attempts: 0 / 10 | Current Score: 100</p>
            <div id="guess-pills" style="margin-top:12px;"></div>
          </div>
        </section>

        <section id="page-analyzer" class="page">
          <div class="card">
            <h2>📊 WORD ANALYZER</h2>
            <p style="color:var(--muted); margin:6px 0 14px;">Upload a .txt file, load the sample text, or paste text below.</p>
            <textarea id="analyzer-text" rows="5" style="width:100%;" placeholder="Paste text here..."></textarea>
            <div style="margin-top:12px; display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
              <input type="file" id="file-upload" accept=".txt" onchange="uploadFile(this)" />
              <button class="btn outline" onclick="loadSample()">📄 LOAD SAMPLE</button>
              <button class="btn" onclick="analyzePasted()">⚡ ANALYZE TEXT</button>
              <button class="btn teal" onclick="exportCSV()">💾 EXPORT CSV</button>
            </div>
          </div>
          <div class="grid-4">
            <div class="card"><div>TOTAL WORDS</div><div class="stat-val" id="an-words">0</div></div>
            <div class="card"><div>TOTAL CHARS</div><div class="stat-val" id="an-chars">0</div></div>
            <div class="card"><div>UNIQUE WORDS</div><div class="stat-val" id="an-unique" style="color:var(--lime)">0</div></div>
            <div class="card"><div>TOTAL LINES</div><div class="stat-val" id="an-lines" style="color:var(--teal)">0</div></div>
          </div>
          <div class="grid-2">
            <div class="card">
              <h3>WORD FREQUENCY TABLE</h3>
              <table>
                <thead><tr><th>WORD</th><th>FREQ</th><th>%</th></tr></thead>
                <tbody id="freq-body"></tbody>
              </table>
            </div>
            <div class="card">
              <h3>TOP 10 MOST USED WORDS</h3>
              <div id="bar-chart" style="margin-top:14px; color:var(--muted);">Analyze text to view chart.</div>
            </div>
          </div>
        </section>

        <section id="page-history" class="page">
          <div class="card" style="display:flex; justify-content:space-between; align-items:center;">
            <h2>📜 GAME HISTORY</h2>
            <button class="btn danger" onclick="clearHistory()">🗑 CLEAR HISTORY</button>
          </div>
          <div class="card">
            <table>
              <thead><tr><th>#</th><th>Difficulty</th><th>Attempts</th><th>Score</th><th>Result</th><th>Date & Time</th></tr></thead>
              <tbody id="history-body"></tbody>
            </table>
          </div>
        </section>

        <section id="page-about" class="page">
          <div class="card">
            <h1 style="color:var(--mint);">GUESSIFY</h1>
            <p style="margin:6px 0 12px; font-weight:600; color:var(--lime);">Guess Smart. Count Smarter.</p>
            <p style="color:var(--muted);">GUESSIFY is an interactive Python application combining a Number Guessing Game and a Text File Word Analyzer.</p>
            <p style="margin-top:16px; color:var(--mint); font-weight:700;">PROJECT 02 | GUESSIFY | POWERED BY PYTHON</p>
          </div>
        </section>
      </div>
    </div>
  </div>

  <script>
    let lastAnalysis = null;
    const video = document.getElementById('intro-video');
    video.onended = endIntro;
    function endIntro() {
      document.getElementById('intro-overlay').style.display = 'none';
      video.pause();
    }
    function showPage(name, btn) {
      document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
      document.getElementById('page-' + name).classList.add('active');
      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      if (btn) btn.classList.add('active');
      const titles = {dashboard:'Dashboard', game:'Number Guessing Game', analyzer:'Word Analyzer', history:'Game History', about:'About Project'};
      document.getElementById('page-title').innerText = titles[name] || 'GUESSIFY';
      refreshState();
    }
    async function refreshState() {
      const res = await fetch('/api/state');
      const data = await res.json();
      document.getElementById('st-played').innerText = data.stats.games_played;
      document.getElementById('st-won').innerText = data.stats.games_won;
      document.getElementById('st-best').innerText = data.stats.best_score;
      document.getElementById('st-files').innerText = data.stats.files_analyzed;
      const rl = document.getElementById('recent-list');
      rl.innerHTML = data.recent_activity.length
        ? data.recent_activity.map(a => `<div style="padding:6px 0; border-bottom:1px solid var(--border)">${a.description} <span style="float:right;color:var(--muted)">${a.timestamp}</span></div>`).join('')
        : 'No recent activity yet.';
      document.getElementById('history-body').innerHTML = data.games.map(g =>
        `<tr><td>${g.game_number}</td><td>${g.difficulty}</td><td>${g.attempts}</td><td>${g.score}</td><td>${g.result}</td><td>${g.timestamp}</td></tr>`
      ).join('');
      renderGuessPills(data.game.guesses || []);
    }
    function renderGuessPills(guesses) {
      document.getElementById('guess-pills').innerHTML = guesses.map(g => `<span class="pill">${g}</span>`).join('');
    }
    async function resetGame(diff) {
      const d = diff || document.getElementById('diff-select').value;
      const res = await fetch('/api/game/reset', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({difficulty:d})});
      const g = await res.json();
      document.getElementById('game-range').innerText = `Range: ${g.min_num} – ${g.max_num}`;
      document.getElementById('game-feedback').innerText = 'New game started! Enter your guess.';
      document.getElementById('game-metrics').innerText = `Attempts: ${g.attempts} / ${g.max_attempts} | Current Score: ${g.score}`;
      renderGuessPills([]);
    }
    async function getHint() {
      const res = await fetch('/api/game/hint');
      const data = await res.json();
      document.getElementById('game-feedback').innerText = data.hint;
    }
    async function submitGuess() {
      const inp = document.getElementById('guess-input');
      const res = await fetch('/api/game/guess', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({guess: inp.value})});
      const r = await res.json();
      inp.value = '';
      document.getElementById('game-feedback').innerText = r.message;
      document.getElementById('game-metrics').innerText = `Attempts: ${r.attempts} / ${r.max_attempts} | Current Score: ${r.score}`;
      renderGuessPills(r.guesses || []);
      refreshState();
    }
    async function loadSample() {
      const res = await fetch('/api/sample');
      const data = await res.json();
      document.getElementById('analyzer-text').value = data.text;
      analyzePasted();
    }
    async function analyzePasted() {
      const text = document.getElementById('analyzer-text').value;
      const res = await fetch('/api/analyzer/text', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text})});
      if (!res.ok) return alert('Please enter some text first.');
      renderAnalysis(await res.json());
    }
    async function uploadFile(input) {
      if (!input.files.length) return;
      const fd = new FormData();
      fd.append('file', input.files[0]);
      const res = await fetch('/api/analyzer/upload', {method:'POST', body:fd});
      if (!res.ok) return alert('Invalid .txt file.');
      renderAnalysis(await res.json());
    }
    function renderAnalysis(d) {
      lastAnalysis = d;
      document.getElementById('an-words').innerText = d.total_words;
      document.getElementById('an-chars').innerText = d.total_characters;
      document.getElementById('an-unique').innerText = d.unique_words;
      document.getElementById('an-lines').innerText = d.total_lines;
      document.getElementById('freq-body').innerHTML = d.word_frequencies.slice(0, 15).map(
        ([w, c, p]) => `<tr><td>${w}</td><td>${c}</td><td>${p.toFixed(2)}%</td></tr>`
      ).join('');
      const maxCount = d.top_10.length ? d.top_10[0][1] : 1;
      document.getElementById('bar-chart').innerHTML = d.top_10.map(([w, c]) => `
        <div class="bar-row">
          <div class="bar-label">${w}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${(c / maxCount) * 100}%"></div></div>
          <div style="width:32px;text-align:right;color:var(--mint)">${c}</div>
        </div>
      `).join('');
      refreshState();
    }
    function exportCSV() {
      if (!lastAnalysis) return alert('Analyze some text first!');
      const rows = [['Word','Frequency','Percentage'], ...lastAnalysis.word_frequencies.map(([w,c,p]) => [w, c, p.toFixed(2)+'%'])];
      const csv = rows.map(r => r.join(',')).join('\\n');
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([csv], {type:'text/csv'}));
      a.download = 'guessify_word_report.csv';
      a.click();
    }
    async function clearHistory() {
      if (!confirm('Clear all game history?')) return;
      await fetch('/api/history/clear', {method:'POST'});
      refreshState();
    }
    refreshState();
  </script>
</body>
</html>"""


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
