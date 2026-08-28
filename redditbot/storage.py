import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "redditbot.db"


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scanned_posts (
            post_id TEXT PRIMARY KEY,
            subreddit TEXT,
            title TEXT,
            url TEXT,
            reddit_score INTEGER,
            num_comments INTEGER,
            opportunity_score REAL,
            analysis_json TEXT,
            scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def is_already_scanned(conn: sqlite3.Connection, post_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM scanned_posts WHERE post_id = ?", (post_id,)
    ).fetchone()
    return row is not None


def save_result(
    conn: sqlite3.Connection,
    post_id: str,
    subreddit: str,
    title: str,
    url: str,
    reddit_score: int,
    num_comments: int,
    opportunity_score: float,
    analysis: dict,
) -> None:
    conn.execute(
        """
        INSERT OR REPLACE INTO scanned_posts
        (post_id, subreddit, title, url, reddit_score, num_comments, opportunity_score, analysis_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (post_id, subreddit, title, url, reddit_score, num_comments,
         opportunity_score, json.dumps(analysis)),
    )
    conn.commit()


def get_top_opportunities(conn: sqlite3.Connection, limit: int = 20) -> list[dict]:
    rows = conn.execute(
        """
        SELECT post_id, subreddit, title, url, reddit_score, num_comments,
               opportunity_score, analysis_json
        FROM scanned_posts
        WHERE opportunity_score > 0
        ORDER BY opportunity_score DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    results = []
    for row in rows:
        analysis = json.loads(row[7]) if row[7] else {}
        results.append({
            "post_id": row[0],
            "subreddit": row[1],
            "title": row[2],
            "url": row[3],
            "reddit_score": row[4],
            "num_comments": row[5],
            "opportunity_score": row[6],
            **analysis,
        })
    return results
