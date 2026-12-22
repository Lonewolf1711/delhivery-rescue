import json, os, sqlite3
db = sqlite3.connect(os.getenv("DB_PATH", "rescue.db"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS conv (id TEXT PRIMARY KEY, data TEXT)")

def save(c):
    db.execute("INSERT OR REPLACE INTO conv VALUES (?,?)", (c["id"], json.dumps(c))); db.commit()

def get(cid):
    row = db.execute("SELECT data FROM conv WHERE id=?", (cid,)).fetchone()
    return json.loads(row[0]) if row else None

def all_():
    return [json.loads(r[0]) for r in db.execute("SELECT data FROM conv")]