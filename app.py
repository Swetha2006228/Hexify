import os

from flask import Flask, render_template, request, jsonify
import mysql.connector
import random
import colorsys

app = Flask(__name__)

from config import DB_CONFIG

# ── DB Connection ─────────────────────────────
def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# ── Create DB + Tables if not exist ──────────
def init_db():
    conn = mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    cursor = conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS hexify_db")
    cursor.execute("USE hexify_db")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS best_score (
            id         INT PRIMARY KEY DEFAULT 1,
            score      INT DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS game_history (
            id          INT PRIMARY KEY AUTO_INCREMENT,
            player_name VARCHAR(50) NOT NULL DEFAULT 'Anonymous',
            score       INT NOT NULL,
            correct     INT NOT NULL,
            best_streak INT NOT NULL,
            avg_speed   FLOAT NOT NULL,
            played_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        INSERT IGNORE INTO best_score (id, score) VALUES (1, 0)
    ''')

    conn.commit()
    cursor.close()
    conn.close()
    print("MySQL database 'hexify_db' ready!")

# ── Color Generation ──────────────────────────
def generate_palette(mode="random", base_hex=None):
    def hex_to_hsv(h):
        h = h.lstrip('#')
        r, g, b = tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
        return colorsys.rgb_to_hsv(r, g, b)

    def hsv_to_hex(h, s, v):
        r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
        return '#{:02X}{:02X}{:02X}'.format(int(r*255), int(g*255), int(b*255))

    if base_hex:
        bh, bs, bv = hex_to_hsv(base_hex)
    else:
        bh, bs, bv = random.random(), random.uniform(0.5, 0.9), random.uniform(0.6, 0.95)

    if mode == "analogous":
        colors = [hsv_to_hex(bh + i * 0.05, bs, bv) for i in range(-2, 3)]
    elif mode == "complementary":
        colors = [hsv_to_hex(bh, bs, bv),
                  hsv_to_hex(bh + 0.05, bs * 0.8, bv),
                  hsv_to_hex(bh + 0.5, bs, bv),
                  hsv_to_hex(bh + 0.5, bs * 0.7, bv * 1.1),
                  hsv_to_hex(bh + 0.5, bs * 0.5, bv * 1.2)]
    elif mode == "triadic":
        colors = [hsv_to_hex(bh + i/3, bs, bv) for i in range(3)] + \
                 [hsv_to_hex(bh, bs * 0.6, bv * 1.1),
                  hsv_to_hex(bh + 1/3, bs * 0.6, bv * 1.1)]
    elif mode == "monochrome":
        colors = [hsv_to_hex(bh, bs * (0.4 + i * 0.15), bv * (0.5 + i * 0.12)) for i in range(5)]
    else:
        colors = [hsv_to_hex(random.random(), random.uniform(0.5, 0.9), random.uniform(0.6, 0.95)) for _ in range(5)]

    return colors

# ── Routes ────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# Generate palette
@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json
    mode = data.get('mode', 'random')
    base = data.get('base', None)
    colors = generate_palette(mode, base)
    return jsonify({'colors': colors})

# Get best score
@app.route('/api/best-score', methods=['GET'])
def get_best_score():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT score FROM best_score WHERE id = 1")
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify({'best_score': row['score'] if row else 0})


@app.route('/api/save-game', methods=['POST'])
def save_game():
    data = request.json
    score       = data.get('score', 0)
    correct     = data.get('correct', 0)
    best_streak = data.get('best_streak', 0)
    avg_speed   = data.get('avg_speed', 0.0)
    player_name = data.get('player_name', '').strip() or 'Anonymous'

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute('''
        INSERT INTO game_history (player_name, score, correct, best_streak, avg_speed)
        VALUES (%s, %s, %s, %s, %s)
    ''', (player_name, score, correct, best_streak, avg_speed))

    cursor.execute("SELECT score FROM best_score WHERE id = 1")
    row = cursor.fetchone()
    current_best = row['score'] if row else 0

    if score > current_best:
        cursor.execute("UPDATE best_score SET score = %s WHERE id = 1", (score,))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        'success': True,
        'new_best': score > current_best,
        'best_score': max(score, current_best)
    })

# Get last 5 games
@app.route('/api/history', methods=['GET'])
def get_history():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT player_name, score, correct, best_streak, avg_speed, played_at
        FROM game_history
        ORDER BY played_at DESC
        LIMIT 5
    ''')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for r in rows:
        r['played_at'] = str(r['played_at'])
    return jsonify(rows)

# History page
@app.route('/history')
def history():
    return render_template('history.html')

# Get last 5 games for history page 
@app.route('/api/history-all', methods=['GET'])
def get_history_all():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT player_name, score, correct, best_streak, avg_speed, played_at
        FROM game_history
        ORDER BY played_at DESC
        LIMIT 5
    ''')
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for r in rows:
        r['played_at'] = str(r['played_at'])
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    if __name__ == '__main__':
        port = int(os.environ.get('PORT', 5000))
        app.run(host='0.0.0.0', port=port, debug=False)