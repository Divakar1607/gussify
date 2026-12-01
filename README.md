# GUESSIFY
### Guess Smart. Count Smarter.
**Python Programming – Project 02**

GUESSIFY is a modern, SaaS-styled Python desktop application and terminal utility that combines an interactive **Number Guessing Game** with a **Text File Word Analyzer** featuring frequency tables, Matplotlib visualizations, and persistent JSON game history.

---

## Features
- **Intro Video Splash**: Plays the GUESSIFY intro video on startup with a **Skip Intro** option.
- **SaaS Dark-Navy Dashboard**: Live statistics cards (*Games Played*, *Games Won*, *Best Score*, *Files Analyzed*), quick-launch feature cards, and recent activity feed.
- **Number Guessing Game**:
  - Difficulty levels: **Easy (1–50)**, **Medium (1–100)**, **Hard (1–500)**
  - 10-attempt limit with progress bar, attempt counter, and scoring system (starts at 100, -10 per wrong guess, min 0)
  - Full input validation and persistent history
- **Word Analyzer**:
  - Upload `.txt` files or paste text directly
  - Calculates total words, total characters, characters without spaces, total lines, and unique words
  - Displays a sorted **Word | Frequency | Percentage** table and a **Top 10 Most Used Words** Matplotlib horizontal bar chart
  - Export reports to `.txt` or `.csv`
- **Terminal Version (`cli.py`)**: Complete interactive CLI menu for both modules.

---

## Screenshots
*(Add screenshots of the Dashboard, Number Guessing Game, Word Analyzer, and Game History here.)*

---

## Technologies Used
- **Python 3.11+**
- **CustomTkinter** (Modern dark-navy GUI)
- **Matplotlib** (Word frequency bar charts)
- **OpenCV & Pillow** (Intro video playback)
- **Collections, Pathlib, Regex, JSON, Random** (Built-in Python standard library)
- **Pytest** (Automated unit testing)

---

## Project Structure
```text
GUESSIFY/
├── main.py
├── cli.py
├── requirements.txt
├── README.md
├── .gitignore
├── gemini_generated_video_7c1f0ebb_gwr_video_mvp.mp4
├── modules/
│   ├── __init__.py
│   ├── guessing_game.py
│   ├── word_analyzer.py
│   └── history_manager.py
├── ui/
│   ├── __init__.py
│   ├── theme.py
│   ├── intro_player.py
│   ├── dashboard.py
│   ├── game_page.py
│   ├── analyzer_page.py
│   ├── history_page.py
│   └── about_page.py
├── data/
│   └── game_history.json
├── sample_files/
│   └── sample.txt
└── tests/
    ├── test_guessing_game.py
    └── test_word_analyzer.py
```

---

## Installation
Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Run
Run GUI:
```bash
python main.py
```

Run terminal version:
```bash
python cli.py
```

---

## Sample Output (Terminal)
```text
====================================
              GUESSIFY
     GUESS SMART. COUNT SMARTER.
====================================
1. Number Guessing Game
2. Word Counter
3. Exit
```

## Testing Instructions
Run all unit tests with:
```bash
pytest -v
```

---

## Learning Outcomes
- Applying Python fundamentals: `random`, loops, conditionals, functions, and exception handling
- Separating business logic (`modules/`) from presentation (`ui/` and `cli.py`)
- Persistent state management with JSON and file I/O

## Future Enhancements
- Sound effects and custom themes
- Stop-word filtering toggle in Word Analyzer
- Multi-player leaderboard
