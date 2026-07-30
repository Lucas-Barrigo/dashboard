#!/usr/bin/env python3
"""Create checklist_questions table and populate from compliance_controls_matrix"""
import sqlite3

db_path = "c:/dashboard/db/DORA.sql"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Phase mapping: DSIF → Old fase names (for compatibility with frontend)
phase_mapping = {
    "Requisitos e Planeamento": "Planeamento",
    "Design e Arquitetura": "Design",
    "Implementação": "Codificação",
    "Testes": "Teste",
    "Deployment e Operações": "Deploy"
}

print("Creating checklist_questions table...")

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS checklist_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fase TEXT NOT NULL,
    pillar TEXT NOT NULL,
    dora_article TEXT NOT NULL,
    topic_title TEXT NOT NULL,
    control_description TEXT NOT NULL,
    question_text TEXT NOT NULL,
    sort_order INTEGER NOT NULL
)
""")
print("✅ Table created")

# Clear existing data
cursor.execute("DELETE FROM checklist_questions")
print("✅ Cleared old data")

# Populate from compliance_controls_matrix
cursor.execute("""
    SELECT dora_article, pillar, dsif_phase, dsif_layer, control_description, evidence_description
    FROM compliance_controls_matrix
    ORDER BY dora_article, pillar, dsif_phase, dsif_layer
""")

rows = cursor.fetchall()
inserted = 0

for article, pillar, dsif_phase, layer, control, evidence in rows:
    # Map DSIF phase to old fase
    old_fase = phase_mapping.get(dsif_phase, dsif_phase)

    # Format topic_title
    topic_title = f"Art.{article} | {pillar} | {layer}"

    try:
        cursor.execute("""
            INSERT INTO checklist_questions
            (fase, pillar, dora_article, topic_title, control_description, question_text, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            old_fase,           # fase
            pillar,             # pillar
            str(article),       # dora_article
            topic_title,        # topic_title
            control,            # control_description
            evidence,           # question_text (evidence)
            article * 100       # sort_order
        ))
        inserted += 1
    except Exception as e:
        print(f"❌ Error: {e}")

conn.commit()

# Verify
cursor.execute("SELECT COUNT(*) FROM checklist_questions")
total = cursor.fetchone()[0]

print(f"\n✅ Inserted {inserted} controls")
print(f"✅ Total in checklist_questions: {total}")

# Summary by fase
cursor.execute("""
    SELECT fase, COUNT(*) FROM checklist_questions
    GROUP BY fase ORDER BY fase
""")

print("\nBy Fase:")
for fase, count in cursor.fetchall():
    print(f"  {fase:20} : {count}")

conn.close()
print("\n✅ Done! Frontend will now show new controls & evidence.")
