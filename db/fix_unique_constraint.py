#!/usr/bin/env python3
"""Fix UNIQUE constraint in compliance_controls_matrix"""
import sqlite3

db_path = "c:/dashboard/db/DORA.sql"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Backup current data
cursor.execute("SELECT * FROM compliance_controls_matrix")
backup_data = cursor.fetchall()
print(f"✅ Backed up {len(backup_data)} records")

# Drop and recreate without UNIQUE constraint
cursor.execute("DROP TABLE IF EXISTS compliance_controls_matrix")
print("✅ Dropped old table")

cursor.execute("""
CREATE TABLE compliance_controls_matrix (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dora_article INTEGER NOT NULL,
    pillar TEXT NOT NULL CHECK(pillar IN ('P1','P2','P3','P4','P5')),
    dsif_phase TEXT NOT NULL,
    dsif_layer TEXT NOT NULL,
    control_description TEXT NOT NULL,
    evidence_description TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)
""")
print("✅ Created new table (no UNIQUE constraint)")

# Re-insert
for row in backup_data:
    cursor.execute("""
        INSERT INTO compliance_controls_matrix
        (dora_article, pillar, dsif_phase, dsif_layer, control_description, evidence_description, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))

conn.commit()

# Verify
cursor.execute("SELECT COUNT(*) FROM compliance_controls_matrix")
total = cursor.fetchone()[0]
print(f"✅ Re-inserted {total} records\n")

# Show duplicates (now allowed)
cursor.execute("""
    SELECT dora_article, pillar, dsif_phase, dsif_layer, COUNT(*) as cnt
    FROM compliance_controls_matrix
    GROUP BY dora_article, pillar, dsif_phase, dsif_layer
    HAVING cnt > 1
    ORDER BY dora_article
""")

dups = cursor.fetchall()
if dups:
    print(f"📊 Multiple controls per (Article, Pillar, Phase, Layer):")
    for article, pillar, phase, layer, count in dups:
        print(f"  Art. {article} | {pillar} | {phase} | {layer}: {count} controls")

conn.close()
print("\n✅ Done!")
