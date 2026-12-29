import sqlite3

# CONNECT TO DATABASE
conn = sqlite3.connect("rehab_glove.db")
cursor = conn.cursor()

# CREATE TABLE
cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id INTEGER PRIMARY KEY,
        session_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        score INTEGER,
        total_tiles INTEGER,
        index_hits INTEGER,
        index_total INTEGER,
        middle_hits INTEGER,
        middle_total INTEGER,
        longest_streak INTEGER
    )
""")

conn.commit()


# SAVE SESSION
def save_session(score, total_tiles, index_hits, index_total,
                 middle_hits, middle_total, longest_streak):

    cursor.execute("""
        INSERT INTO sessions (
            score, total_tiles,
            index_hits, index_total,
            middle_hits, middle_total,
            longest_streak
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        score, total_tiles,
        index_hits, index_total,
        middle_hits, middle_total,
        longest_streak
    ))

    conn.commit()

    print("Session saved!")

# GET PREVIOUS SESSION
def get_previous_session():

    cursor.execute("""
        SELECT score, total_tiles, index_hits, index_total, middle_hits, middle_total, longest_streak
        FROM sessions
        ORDER BY session_id DESC
        LIMIT 1
    """)

    return cursor.fetchone()


# GET ALL PREVIOUS SESSION ACCURACIES
def get_history():

    cursor.execute("""
        SELECT session_id,
               ROUND(100.0 * score / total_tiles, 1),
               ROUND(100.0 * index_hits / NULLIF(index_total, 0), 1),
               ROUND(100.0 * middle_hits / NULLIF(middle_total, 0), 1)
        FROM sessions
        WHERE total_tiles > 0
        ORDER BY session_id DESC
    """)

    return cursor.fetchall()