import sqlite3

def init_db():
    conn = sqlite3.connect("resume_results.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            score REAL,
            skills_found TEXT,
            skills_missing TEXT
        )
    """)
    conn.commit()
    conn.close()

def insert_result(filename, score, found, missing):
    conn = sqlite3.connect("resume_results.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO results (filename, score, skills_found, skills_missing) VALUES (?, ?, ?, ?)",
                   (filename, score, found, missing))
    conn.commit()
    conn.close()
