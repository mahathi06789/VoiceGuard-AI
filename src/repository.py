import hashlib
import json
import sqlite3
from pathlib import Path

class AuditRepository:
    def __init__(self, db_path):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    payload_hash TEXT NOT NULL,
                    report_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=15, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def hash_payload(payload):
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()

    def save_once(self, call_id, payload, report):
        payload_hash = self.hash_payload(payload)
        report_json = json.dumps(report, sort_keys=True)
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT payload_hash, report_json FROM audits WHERE call_id=?", (call_id,)).fetchone()
            if row:
                if row["payload_hash"] != payload_hash:
                    conn.rollback()
                    return None, "conflict"
                conn.commit()
                return json.loads(row["report_json"]), "duplicate"
            conn.execute(
                "INSERT INTO audits(call_id, payload_hash, report_json) VALUES (?, ?, ?)",
                (call_id, payload_hash, report_json),
            )
            conn.commit()
            return report, "created"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get(self, call_id):
        with self._connect() as conn:
            row = conn.execute("SELECT report_json FROM audits WHERE call_id=?", (call_id,)).fetchone()
        return json.loads(row["report_json"]) if row else None
