#!/usr/bin/env python3
"""
Import DORA Controls Matrix from markdown table.
Reads table.md and imports to compliance_controls_matrix table.
"""
import sqlite3
import re
from pathlib import Path

def parse_markdown_table(filepath):
    """Parse markdown table file into control records"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    records = []
    lines = content.split('\n')

    for line in lines:
        # Skip headers and separators
        if not line.startswith('|') or '---' in line or 'Artigo DORA' in line:
            continue

        # Split by pipe and clean
        cells = [cell.strip() for cell in line.split('|')]
        cells = [c for c in cells if c]  # Remove empty

        # Table has: Article | Pillar | Phase | Layer | Control | Evidence | (extra empty cols)
        if len(cells) >= 6:
            article_str = cells[0]
            pillar = cells[1]
            phase = cells[2]
            layer = cells[3]
            control = cells[4]
            evidence = cells[5]

            # Validate article is numeric
            if article_str and article_str.isdigit():
                # Clean HTML line breaks
                evidence = evidence.replace('<br>', ' | ').replace('&nbsp;', ' ')

                records.append({
                    'article': int(article_str),
                    'pillar': pillar.strip(),
                    'phase': phase.strip(),
                    'layer': layer.strip(),
                    'control': control.strip(),
                    'evidence': evidence.strip()
                })

    return records

# Paths
table_file = Path(__file__).parent / '..' / 'table.md'
db_file = Path(__file__).parent / 'DORA.sql'

print(f"📂 Looking for table at: {table_file.resolve()}")
print(f"📂 Database at: {db_file.resolve()}")

# Try to read table
if not table_file.exists():
    # If table.md doesn't exist, use hardcoded sample
    print("⚠️  table.md not found, using inline data...")
    records = [
        {
            'article': 5, 'pillar': 'P1', 'phase': 'Requisitos e Planeamento',
            'layer': 'Governança',
            'control': 'Definir e aprovar, pelo órgão de gestão do projeto, os papéis do SDoE e a matriz RACI do projeto',
            'evidence': 'Registo da matriz RACI e dos papéis do SDoE numa ferramenta de gestão do projeto com histórico de versões | Comentário ou aprovação explícita do responsável do projeto registada na mesma ferramenta'
        },
        # Add more as needed
    ]
else:
    print(f"✅ Found table.md, parsing...")
    records = parse_markdown_table(str(table_file))

print(f"✅ Parsed {len(records)} control records\n")

if len(records) == 0:
    print("❌ No records parsed! Check table.md format.")
    exit(1)

# Connect and import
db_path = str(db_file.resolve())
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Clear existing
cursor.execute("DELETE FROM compliance_controls_matrix")
print("✅ Cleared existing controls")

# Insert
inserted = 0
errors = 0
for rec in records:
    try:
        cursor.execute("""
            INSERT INTO compliance_controls_matrix
            (dora_article, pillar, dsif_phase, dsif_layer, control_description, evidence_description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            rec['article'],
            rec['pillar'],
            rec['phase'],
            rec['layer'],
            rec['control'],
            rec['evidence']
        ))
        inserted += 1
    except Exception as e:
        errors += 1
        print(f"❌ Error Art. {rec['article']}: {str(e)[:80]}")

conn.commit()

# Stats
cursor.execute("SELECT COUNT(*) FROM compliance_controls_matrix")
total = cursor.fetchone()[0]

print(f"\n✅ Inserted: {inserted}")
print(f"❌ Errors: {errors}")
print(f"📊 Total in DB: {total}")

# Summary
cursor.execute("""
    SELECT pillar, COUNT(*) FROM compliance_controls_matrix
    GROUP BY pillar ORDER BY pillar
""")
print("\nBy Pillar:")
for pillar, count in cursor.fetchall():
    print(f"  {pillar}: {count}")

cursor.execute("""
    SELECT dsif_phase, dsif_layer, COUNT(*) FROM compliance_controls_matrix
    GROUP BY dsif_phase, dsif_layer ORDER BY dsif_phase, dsif_layer
""")
print("\nBy Phase & Layer:")
for phase, layer, count in cursor.fetchall():
    print(f"  {phase} | {layer}: {count}")

conn.close()
print("\n✅ Import complete!")
