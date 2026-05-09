import sqlite3


def init_db(db_path: str) -> None:
    con = sqlite3.connect(db_path)
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                pmid          TEXT PRIMARY KEY,
                pmcid         TEXT,
                pmc_available INTEGER NOT NULL DEFAULT 0,
                full_text     TEXT,
                title         TEXT,
                fetched_at    TEXT
            )
        """)
        con.commit()
    finally:
        con.close()


def get_article(pmid: str, db_path: str) -> dict | None:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        row = con.execute("SELECT * FROM articles WHERE pmid = ?", (pmid,)).fetchone()
        return dict(row) if row else None
    finally:
        con.close()


def upsert_article(pmid: str, db_path: str, **fields) -> None:
    allowed = {"pmcid", "pmc_available", "full_text", "title", "fetched_at"}
    fields = {k: v for k, v in fields.items() if k in allowed}
    if not fields:
        return
    cols = ", ".join(fields.keys())
    placeholders = ", ".join("?" * len(fields))
    updates = ", ".join(f"{k} = excluded.{k}" for k in fields)
    sql = (
        f"INSERT INTO articles (pmid, {cols}) VALUES (?, {placeholders}) "
        f"ON CONFLICT(pmid) DO UPDATE SET {updates}"
    )
    con = sqlite3.connect(db_path)
    try:
        con.execute(sql, (pmid, *fields.values()))
        con.commit()
    finally:
        con.close()


def list_articles(db_path: str) -> list[dict]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        rows = con.execute(
            "SELECT pmid, pmcid, pmc_available, title, fetched_at FROM articles ORDER BY fetched_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()
