import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS assessments (
 id INTEGER PRIMARY KEY AUTOINCREMENT, target TEXT NOT NULL, status TEXT NOT NULL,
 configuration TEXT NOT NULL, summary TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 completed_at TEXT
);
CREATE TABLE IF NOT EXISTS findings (
 id INTEGER PRIMARY KEY AUTOINCREMENT, assessment_id INTEGER NOT NULL,
 code TEXT NOT NULL, title TEXT NOT NULL, severity TEXT NOT NULL, owasp_category TEXT NOT NULL,
 evidence TEXT NOT NULL, remediation TEXT NOT NULL, status TEXT NOT NULL,
 FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS reports (
 id INTEGER PRIMARY KEY AUTOINCREMENT, assessment_id INTEGER NOT NULL, format TEXT NOT NULL,
 path TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);
"""


class Database:
    def __init__(self, path):
        self.path = path

    @contextmanager
    def connect(self):
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def initialize(self):
        with self.connect() as con:
            con.executescript(SCHEMA)

    def create_assessment(self, target, configuration):
        with self.connect() as con:
            cursor = con.execute("INSERT INTO assessments(target,status,configuration) VALUES(?,?,?)", (target, "running", json.dumps(configuration)))
            return cursor.lastrowid

    def complete_assessment(self, assessment_id, findings, summary):
        with self.connect() as con:
            con.executemany("INSERT INTO findings(assessment_id,code,title,severity,owasp_category,evidence,remediation,status) VALUES(?,?,?,?,?,?,?,?)", [
                (assessment_id, f["code"], f["title"], f["severity"], f["owasp_category"], f["evidence"], f["remediation"], f["status"]) for f in findings
            ])
            con.execute("UPDATE assessments SET status='completed', summary=?, completed_at=CURRENT_TIMESTAMP WHERE id=?", (json.dumps(summary), assessment_id))

    def fail_assessment(self, assessment_id):
        with self.connect() as con:
            con.execute("UPDATE assessments SET status='failed', completed_at=CURRENT_TIMESTAMP WHERE id=?", (assessment_id,))

    def list_assessments(self):
        with self.connect() as con:
            rows = con.execute("SELECT * FROM assessments ORDER BY id DESC").fetchall()
            return [self._assessment(con, row) for row in rows]

    def get_assessment(self, assessment_id):
        with self.connect() as con:
            row = con.execute("SELECT * FROM assessments WHERE id=?", (assessment_id,)).fetchone()
            return self._assessment(con, row) if row else None

    def add_report(self, assessment_id, format_name, path):
        with self.connect() as con:
            con.execute("INSERT INTO reports(assessment_id,format,path) VALUES(?,?,?)", (assessment_id, format_name, path))

    @staticmethod
    def _assessment(con, row):
        findings = [dict(x) for x in con.execute("SELECT code,title,severity,owasp_category,evidence,remediation,status FROM findings WHERE assessment_id=? ORDER BY id", (row["id"],))]
        reports = [dict(x) for x in con.execute("SELECT format,path,created_at FROM reports WHERE assessment_id=? ORDER BY id", (row["id"],))]
        return {"id": row["id"], "target": row["target"], "status": row["status"], "configuration": json.loads(row["configuration"]), "summary": json.loads(row["summary"]) if row["summary"] else None, "created_at": row["created_at"], "completed_at": row["completed_at"], "findings": findings, "reports": reports}

