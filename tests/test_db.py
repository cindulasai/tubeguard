import sqlite3

from tubeguard import db


def test_slot_usage_is_independent_but_daily_history_sums(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "STATE_DIR", tmp_path)
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "quota.db")
    db.init_db()

    db.add_seconds("192.168.1.10", "2026-06-15", 120, "morning")
    db.add_seconds("192.168.1.10", "2026-06-15", 60, "evening")

    assert db.get_seconds("192.168.1.10", "2026-06-15", "morning") == 120
    assert db.get_seconds("192.168.1.10", "2026-06-15", "evening") == 60
    assert db.get_seconds("192.168.1.10", "2026-06-15") == 180


def test_legacy_daily_schema_migrates_without_losing_history(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "STATE_DIR", tmp_path)
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "quota.db")
    tmp_path.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(tmp_path / "quota.db")
    conn.execute("CREATE TABLE daily_usage (ip TEXT NOT NULL, service_date TEXT NOT NULL, seconds REAL NOT NULL DEFAULT 0.0, PRIMARY KEY (ip, service_date))")
    conn.execute("INSERT INTO daily_usage(ip, service_date, seconds) VALUES (?, ?, ?)", ("192.168.1.10", "2026-06-15", 300))
    conn.commit(); conn.close()

    db.init_db()
    assert db.get_seconds("192.168.1.10", "2026-06-15") == 300
    db.add_seconds("192.168.1.10", "2026-06-15", 60, "morning")
    assert db.get_seconds("192.168.1.10", "2026-06-15", "morning") == 60
