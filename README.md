# 🎨 Hexify

A color palette generator and HEX color-matching game built with **Flask** and **MySQL**.

---

## ✨ Features

- **Palette Generator** — Generate 5-color palettes in Random, Analogous, Complementary, Triadic, or Monochrome modes. Click any swatch or chip to copy the HEX code.
- **Color Match Game** — 10 rounds, 8 seconds each. Identify the correct HEX code for a displayed color from 4 choices. Speed bonuses reward fast answers.
- **Player Names** — Enter your name before each game; it's saved alongside your score.
- **Game History** — A dedicated `/history` page shows all-time stats, best score, and a full table of past games with player names, scores, streaks, and speeds.
- **Pause & Resume** — Pause the game mid-round; the timer freezes until you resume.
- **Hint Guide** — An in-game cheat sheet explaining HEX color patterns.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3 + Flask |
| Database | MySQL |
| Frontend | Vanilla HTML / CSS / JS |
| Fonts | Google Fonts (Playfair Display, DM Mono, DM Sans) |

---

## 📁 Project Structure

```
hexify/
├── app.py                  # Flask backend + MySQL logic
├── config.py               # DB credentials (gitignored)
├── config.example.py       # Template — copy this to config.py
├── requirements.txt        # Python dependencies
├── .gitignore
└── templates/
    ├── index.html          # Main page (palette generator + game)
    └── history.html        # Game history page
```

---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/hexify.git
cd hexify
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the database

```bash
cp config.example.py config.py
# Now open config.py and fill in your MySQL password
```

> ⚠️ `config.py` is in `.gitignore` — never commit it!

### 4. Run

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

The database `hexify_db` and all tables are **created automatically** on first run — no manual SQL needed.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/generate` | Generate a color palette |
| `GET` | `/api/best-score` | Get the all-time best score |
| `POST` | `/api/save-game` | Save a completed game result |
| `GET` | `/api/history` | Get the last 5 games |
| `GET` | `/api/history-all` | Get all games (used by /history page) |

---

## 🧮 Scoring

- **+100 pts** for each correct answer
- **+0–50 pts** speed bonus based on time remaining (faster = more points)
- Max possible score: **1500 pts** (10 correct + max speed bonus every round)

---

## 🗄️ Database Schema

**`best_score`** — Single row tracking the global best score.

**`game_history`** — One row per completed game:

| Column | Type | Description |
|--------|------|-------------|
| `player_name` | VARCHAR(50) | Entered at game start (default: Anonymous) |
| `score` | INT | Final score |
| `correct` | INT | Correct answers out of 10 |
| `best_streak` | INT | Longest streak in the game |
| `avg_speed` | FLOAT | Average answer time in seconds |
| `played_at` | TIMESTAMP | When the game was played |

---

## 🔒 Security Notes

- Database credentials are stored in `config.py` (gitignored).
- `config.example.py` is safe to commit — it contains no real credentials.
- `debug=True` is set in `app.py` — disable this before deploying to production.

---

## 👩‍💻 Author

Built as a Python Full Stack learning project — 2026.