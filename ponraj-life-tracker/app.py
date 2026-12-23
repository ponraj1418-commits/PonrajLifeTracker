from flask import Flask, render_template, request, jsonify, send_file
import sqlite3, json, io
from datetime import date, datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / 'life_tracker.db'
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS attendance (
            day TEXT PRIMARY KEY, status TEXT NOT NULL CHECK(status IN ('Present','Absent','Exam','Leave')),
            note TEXT DEFAULT '', updated_at TEXT NOT NULL)''')
        con.execute('''CREATE TABLE IF NOT EXISTS savings (
            id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0), note TEXT DEFAULT '', created_at TEXT NOT NULL)''')
        con.execute('''CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value TEXT NOT NULL)''')
        defaults = {'goal':'100000','profile':'PONRAJ .P','quote':'Dream Big... Work Hard... Make it Happen...'}
        for k, v in defaults.items():
            con.execute('INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)', (k, v))


@app.get('/')
def home():
    return render_template('index.html')


@app.get('/api/state')
def state():
    with db() as con:
        attendance = [dict(r) for r in con.execute('SELECT day,status,note,updated_at FROM attendance ORDER BY day DESC')]
        savings = [dict(r) for r in con.execute('SELECT id,day,amount,note,created_at FROM savings ORDER BY day DESC,id DESC')]
        settings = {r['key']: r['value'] for r in con.execute('SELECT key,value FROM settings')}
    return jsonify({'attendance': attendance, 'savings': savings, 'settings': settings})


@app.post('/api/attendance')
def save_attendance():
    data = request.get_json(force=True)
    day, status = data.get('day',''), data.get('status','')
    try:
        datetime.strptime(day, '%Y-%m-%d')
    except ValueError:
        return jsonify(error='Invalid date'), 400
    if not day.startswith('2027-'):
        return jsonify(error='Choose a date in 2027.'), 400
    if status not in {'Present','Absent','Exam','Leave'}:
        return jsonify(error='Invalid status'), 400
    note = str(data.get('note',''))[:300]
    with db() as con:
        con.execute('''INSERT INTO attendance(day,status,note,updated_at) VALUES(?,?,?,?)
            ON CONFLICT(day) DO UPDATE SET status=excluded.status,note=excluded.note,updated_at=excluded.updated_at''',
            (day,status,note,datetime.now().isoformat(timespec='seconds')))
    return jsonify(ok=True, day=day, status=status)


@app.post('/api/savings')
def add_savings():
    data = request.get_json(force=True)
    day, note = data.get('day',''), str(data.get('note',''))[:300]
    try:
        amount = float(data.get('amount', 0))
        datetime.strptime(day, '%Y-%m-%d')
    except (ValueError, TypeError):
        return jsonify(error='Enter a valid date and amount.'), 400
    if not day.startswith('2027-') or amount <= 0 or amount > 100000000:
        return jsonify(error='Use a 2027 date and an amount greater than ₹0.'), 400
    if datetime.strptime(day, '%Y-%m-%d').weekday() != 5:
        return jsonify(error='Weekly savings can only be recorded on a Saturday.'), 400
    with db() as con:
        cur = con.execute('INSERT INTO savings(day,amount,note,created_at) VALUES(?,?,?,?)',
                          (day, amount, note, datetime.now().isoformat(timespec='seconds')))
        item = dict(con.execute('SELECT id,day,amount,note,created_at FROM savings WHERE id=?',(cur.lastrowid,)).fetchone())
    return jsonify(ok=True, item=item)


@app.post('/api/settings')
def update_settings():
    data = request.get_json(force=True)
    allowed = {'goal','profile','quote'}
    with db() as con:
        for key, value in data.items():
            if key in allowed:
                value = str(value).strip()[:120]
                if key == 'goal':
                    try:
                        if float(value) <= 0: raise ValueError()
                    except ValueError:
                        return jsonify(error='Goal must be greater than zero.'), 400
                con.execute('INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(key,value))
    return jsonify(ok=True)


@app.get('/api/export')
def export_data():
    with db() as con:
        payload = {
            'product':'Ponraj 2027 Life Tracker',
            'exported_at':datetime.now().isoformat(timespec='seconds'),
            'attendance':[dict(r) for r in con.execute('SELECT * FROM attendance ORDER BY day')],
            'savings':[dict(r) for r in con.execute('SELECT * FROM savings ORDER BY day,id')],
            'settings':{r['key']:r['value'] for r in con.execute('SELECT * FROM settings')}
        }
    raw = io.BytesIO(json.dumps(payload, indent=2, ensure_ascii=False).encode('utf-8'))
    return send_file(raw, mimetype='application/json', as_attachment=True, download_name='ponraj-life-tracker-backup.json')


init_db()
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
