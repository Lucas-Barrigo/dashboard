#!/usr/bin/env python3
"""Migrate compliance_controls_matrix to checklist_questions for frontend display"""
import sqlite3

db_path = "c:/dashboard/db/DORA.sql"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Map DSIF phases to old fase names for compatibility
phase_mapping = {
    "Requisitos e Planeamento": "Planeamento",
    "Design e Arquitetura": "Design",
    "Implementação": "Codificação",  # or "Construção" - choosing Codificação
    "Testes": "Teste",
    "Deployment e Operações": "Deploy"
}

print("Migrating compliance_controls_matrix → checklist_questions...")

# Clear old checklist_questions
cursor.execute("DELETE FROM checklist_questions")
print("✅ Cleared old checklist_questions")

# Copy from compliance_controls_matrix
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

    # Format topic_title as "Art.X | Pillar | Layer"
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
            article * 100       # sort_order (by article)
        ))
        inserted += 1
    except Exception as e:
        print(f"❌ Error inserting Art.{article}: {e}")

conn.commit()

# Verify
cursor.execute("SELECT COUNT(*) FROM checklist_questions")
total = cursor.fetchone()[0]

print(f"\n✅ Migrated {inserted} controls")
print(f"✅ Total in checklist_questions: {total}")

# Summary
cursor.execute("""
    SELECT fase, pillar, COUNT(*) FROM checklist_questions
    GROUP BY fase, pillar ORDER BY fase, pillar
""")

print("\nBy Fase & Pillar:")
for fase, pillar, count in cursor.fetchall():
    print(f"  {fase:20} | {pillar}: {count}")

conn.close()
print("\n✅ Migration complete! Frontend will now show new controls & evidence.")
