"""Convert crates.csv from a crates.io DB dump into a SQLite database.

Usage: python crates2db.py <path-to-data-dir> <output.db>

The data dir is expected to contain data/crates.csv (i.e. the extracted
top-level directory from db-dump.tar.gz).
"""

import csv
import sqlite3
import sys
from pathlib import Path

# Columns to import from the upstream CSV.
COLUMNS = [
    "id",
    "name",
    "description",
    "documentation",
    "homepage",
    "repository",
    "max_upload_size",
    "max_features",
    "created_at",
    "updated_at",
    "trustpub_only",
]

# Columns we know about but intentionally skip (e.g. too large).
SKIP_COLUMNS = [
    "readme",
]

KNOWN_COLUMNS = COLUMNS + SKIP_COLUMNS

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS crates (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    documentation TEXT,
    homepage TEXT,
    repository TEXT,
    max_upload_size INTEGER,
    max_features INTEGER,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    trustpub_only TEXT
);
"""

INSERT = f"INSERT INTO crates ({', '.join(COLUMNS)}) VALUES ({', '.join('?' for _ in COLUMNS)})"


def convert(csv_path: Path, db_path: Path) -> None:
    csv.field_size_limit(sys.maxsize)
    db_path.unlink(missing_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(CREATE_TABLE)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        actual = set(reader.fieldnames or [])
        known = set(KNOWN_COLUMNS)
        missing = known - actual
        unexpected = actual - known
        if missing or unexpected:
            parts = []
            if missing:
                parts.append(f"  missing columns:    {', '.join(sorted(missing))}")
            if unexpected:
                parts.append(f"  unexpected columns: {', '.join(sorted(unexpected))}")
            print(
                "error: crates.csv schema mismatch\n"
                + "\n".join(parts)
                + f"\n  expected: {sorted(known)}\n"
                f"  actual:   {sorted(actual)}\n"
                f"The upstream dump schema may have changed.",
                file=sys.stderr,
            )
            sys.exit(1)

        batch = []
        for row in reader:
            values = []
            for col in COLUMNS:
                v = row[col]
                if col in ("id", "max_upload_size", "max_features"):
                    values.append(int(v) if v else None)
                else:
                    values.append(v if v else None)
            batch.append(values)

            if len(batch) >= 50_000:
                conn.executemany(INSERT, batch)
                batch.clear()

        if batch:
            conn.executemany(INSERT, batch)

    conn.execute("CREATE INDEX IF NOT EXISTS idx_crates_name ON crates (name)")
    conn.commit()
    conn.close()


def main() -> None:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <data-dir> <output.db>", file=sys.stderr)
        sys.exit(1)

    data_dir = Path(sys.argv[1])
    csv_path = data_dir / "data" / "crates.csv"
    if not csv_path.exists():
        print(f"error: {csv_path} not found", file=sys.stderr)
        sys.exit(1)

    db_path = Path(sys.argv[2])
    convert(csv_path, db_path)
    print(f"wrote {db_path} ({db_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
