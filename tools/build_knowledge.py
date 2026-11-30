#!/usr/bin/env python3
"""
QM5H Knowledge Base Builder
Converts qm5h_v1_knowledge.jsonl into two binary formats:

  1. qm5h_v1_knowledge.db   — SQLite FTS5 database (import into LangChain / LlamaIndex / Jan.ai)
  2. qm5h_v1_knowledge.qkb  — Custom binary format, on-brand with the .bin preset ecosystem
                               (QKB1 magic · zlib-compressed · CRC32 integrity)

Usage:
    cd knowledge/
    python ../tools/build_knowledge.py

Output files are written into the knowledge/ directory.
"""

from __future__ import annotations

import json
import sqlite3
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
KNOWLEDGE_DIR = HERE.parent / "knowledge"
JSONL_PATH    = KNOWLEDGE_DIR / "qm5h_v1_knowledge.jsonl"

# ─────────────────────────────────────────────────────────────────────────────
# 1.  SQLite FTS5 database
# ─────────────────────────────────────────────────────────────────────────────
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS entries (
    id          TEXT PRIMARY KEY,
    instruction TEXT NOT NULL,
    input       TEXT DEFAULT '',
    output      TEXT NOT NULL,
    source      TEXT DEFAULT '',
    tags        TEXT DEFAULT ''           -- JSON array as text
);

-- Full-Text Search virtual table (FTS5) over all readable columns
CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts5(
    id,
    instruction,
    output,
    source,
    tags,
    content='entries',
    content_rowid='rowid'
);

-- Keep FTS in sync with the main table
CREATE TRIGGER IF NOT EXISTS entries_ai AFTER INSERT ON entries BEGIN
    INSERT INTO entries_fts(rowid, id, instruction, output, source, tags)
    VALUES (new.rowid, new.id, new.instruction, new.output, new.source, new.tags);
END;
"""

def build_sqlite(entries: list[dict], out_path: Path) -> None:
    """Write all entries to a SQLite database with FTS5 full-text search."""
    if out_path.exists():
        out_path.unlink()

    con = sqlite3.connect(out_path)
    con.executescript(SCHEMA_SQL)

    for e in entries:
        con.execute(
            "INSERT INTO entries (id, instruction, input, output, source, tags) VALUES (?,?,?,?,?,?)",
            (
                e.get("id", ""),
                e.get("instruction", ""),
                e.get("input", ""),
                e.get("output", ""),
                e.get("source", ""),
                json.dumps(e.get("tags", []), ensure_ascii=False),
            ),
        )

    con.commit()

    # Metadata table
    con.execute("""
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
    """)
    con.execute("INSERT OR REPLACE INTO meta VALUES ('version',   '1.0')")
    con.execute("INSERT OR REPLACE INTO meta VALUES ('system',    'QM5H v1.0')")
    con.execute("INSERT OR REPLACE INTO meta VALUES ('entries',   ?)", (str(len(entries)),))
    con.execute("INSERT OR REPLACE INTO meta VALUES ('created',   datetime('now'))")
    con.execute("INSERT OR REPLACE INTO meta VALUES ('fts_ready', '1')")
    con.commit()
    con.close()

    size = out_path.stat().st_size
    print(f"[SQLite]  {out_path.name}  —  {len(entries)} entries, {size:,} bytes")
    print(f"          Import via LangChain:   SQLiteVectorStore / SQLDatabase")
    print(f"          Import via LlamaIndex:  SQLiteReader")
    print(f"          Import via Jan.ai RAG:  drag-and-drop .db file")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# 2.  QKB1 binary knowledge base  (on-brand with .bin / .qbc)
#
#  Frame layout (little-endian):
#  ┌────────────┬──────────┬───────────┬──────────────┬────────────────────────┐
#  │ magic[4]   │ ver u16  │ count u16 │ payload_len  │ crc32 u32              │
#  │ "QKB1"     │ 0x0100   │ N entries │ u32          │ of compressed payload  │
#  ├────────────┴──────────┴───────────┴──────────────┴────────────────────────┤
#  │ zlib-compressed JSON array (UTF-8)                                         │
#  └───────────────────────────────────────────────────────────────────────────┘
#
#  Total header = 4+2+2+4+4 = 16 bytes  |  then N bytes compressed payload
# ─────────────────────────────────────────────────────────────────────────────
MAGIC_QKB   = b"QKB1"
VERSION_QKB = 0x0100

def crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF

def build_qkb(entries: list[dict], out_path: Path) -> None:
    """Serialise entries into a compact QKB1 binary knowledge base file."""
    # Serialize to JSON then compress with zlib level-9
    raw_json = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw_json, level=9)
    checksum   = crc32(compressed)

    header = struct.pack(
        "<4sHHII",
        MAGIC_QKB,
        VERSION_QKB,
        len(entries),     # count u16
        len(compressed),  # payload_len u32
        checksum,         # crc32 u32  (over compressed payload)
    )  # 16 bytes

    with open(out_path, "wb") as f:
        f.write(header)
        f.write(compressed)

    ratio = len(raw_json) / (16 + len(compressed)) * 100
    print(f"[QKB1]    {out_path.name}  —  {len(entries)} entries")
    print(f"          Raw JSON  : {len(raw_json):>8,} bytes")
    print(f"          Compressed: {len(compressed):>8,} bytes  ({100-ratio:.1f}% reduction)")
    print(f"          CRC32     : 0x{checksum:08X}")
    print(f"          Header    : {MAGIC_QKB.decode()} v{VERSION_QKB>>8}.{VERSION_QKB&0xFF}")
    print()


def load_qkb(path: Path) -> list[dict]:
    """Load and verify a QKB1 binary knowledge base. Returns list of entry dicts."""
    data = path.read_bytes()
    if len(data) < 16:
        raise ValueError("File too short to be a valid QKB1")

    magic, version, count, payload_len, stored_crc = struct.unpack_from("<4sHHII", data, 0)
    if magic != MAGIC_QKB:
        raise ValueError(f"Bad magic: expected b'QKB1', got {magic!r}")

    compressed = data[16: 16 + payload_len]
    computed_crc = crc32(compressed)
    if stored_crc != computed_crc:
        raise ValueError(f"CRC32 mismatch: stored 0x{stored_crc:08X} != computed 0x{computed_crc:08X}")

    raw_json = zlib.decompress(compressed)
    entries  = json.loads(raw_json.decode("utf-8"))
    if len(entries) != count:
        raise ValueError(f"Entry count mismatch: header says {count}, decoded {len(entries)}")

    return entries


# ─────────────────────────────────────────────────────────────────────────────
# 3.  Verification helper
# ─────────────────────────────────────────────────────────────────────────────
def verify_all(entries: list[dict], db_path: Path, qkb_path: Path) -> None:
    print("=" * 60)
    print("VERIFICATION")
    print("=" * 60)

    # Verify SQLite
    con = sqlite3.connect(db_path)
    db_count = con.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    sample = con.execute(
        "SELECT id, instruction FROM entries LIMIT 1"
    ).fetchone()
    fts_result = con.execute(
        "SELECT id FROM entries_fts WHERE entries_fts MATCH 'Kalman' LIMIT 3"
    ).fetchall()
    con.close()

    print(f"\n[SQLite]  entries in DB: {db_count}")
    print(f"          Sample entry:  {sample[0]} — {sample[1][:60]}…")
    print(f"          FTS('Kalman'): {[r[0] for r in fts_result]}")

    # Verify QKB
    loaded = load_qkb(qkb_path)
    print(f"\n[QKB1]    Loaded & CRC verified: {len(loaded)} entries")
    print(f"          First entry id: {loaded[0]['id']}")
    print(f"          Last  entry id: {loaded[-1]['id']}")
    print()


# ─────────────────────────────────────────────────────────────────────────────
# main
# ─────────────────────────────────────────────────────────────────────────────
def main() -> None:
    print("QM5H Knowledge Base Builder")
    print("=" * 60)

    if not JSONL_PATH.exists():
        raise FileNotFoundError(f"Source not found: {JSONL_PATH}")

    entries = []
    with open(JSONL_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))

    print(f"Loaded {len(entries)} entries from {JSONL_PATH.name}\n")

    db_path  = KNOWLEDGE_DIR / "qm5h_v1_knowledge.db"
    qkb_path = KNOWLEDGE_DIR / "qm5h_v1_knowledge.qkb"

    build_sqlite(entries, db_path)
    build_qkb(entries, qkb_path)
    verify_all(entries, db_path, qkb_path)

    print("=" * 60)
    print("Files written:")
    print(f"  {JSONL_PATH.name:<35} — plain JSONL, human-readable")
    print(f"  {db_path.name:<35} — SQLite FTS5, import into AI tools")
    print(f"  {qkb_path.name:<35} — QKB1 binary, CRC32 verified")
    print()
    print("Import guide:")
    print("  LangChain  → SQLDatabase.from_uri('sqlite:///qm5h_v1_knowledge.db')")
    print("  LlamaIndex → SQLiteReader('qm5h_v1_knowledge.db')")
    print("  Jan.ai     → Settings → Knowledge → Add File (.db or .jsonl)")
    print("  Python     → load_qkb('qm5h_v1_knowledge.qkb')  (this script)")


if __name__ == "__main__":
    main()
