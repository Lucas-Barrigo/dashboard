#!/usr/bin/env python3
"""Rebuild checklist_questions from Excel file"""
import openpyxl
import sqlite3

wb = openpyxl.load_workbook('DOC/DORA_DevSecOps_Checklist_DIVIDIDO_1_PC.xlsx')
ws = wb['DSIF_Mapeamento']

conn = sqlite3.connect('db/DORA.sql')
c = conn.cursor()

c.execute('DROP TABLE IF EXISTS checklist_questions')
c.execute('''CREATE TABLE checklist_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fase TEXT NOT NULL,
    pillar TEXT NOT NULL,
    dora_article TEXT NOT NULL,
    topic_title TEXT NOT NULL,
    control_description TEXT NOT NULL,
    question_text TEXT NOT NULL,
    sort_order INTEGER NOT NULL
)''')

print("Rebuilding from Excel...")

phase_map = {
    "Requisitos e Planeamento": "Planeamento",
    "Design e Arquitetura": "Design",
    "Implementação": "Codificação",
    "Testes": "Teste",
    "Deployment e Operações": "Deploy"
}

count = 0
for row_idx in range(2, ws.max_row + 1):
    article = ws[f'A{row_idx}'].value
    pillar = ws[f'B{row_idx}'].value
    fase_dsif = ws[f'C{row_idx}'].value
    layer = ws[f'D{row_idx}'].value
    control = ws[f'E{row_idx}'].value
    evidence = ws[f'F{row_idx}'].value

    if not article or not control:
        continue

    old_fase = phase_map.get(str(fase_dsif), str(fase_dsif))
    title = f"Art.{article} | {pillar} | {layer}"

    c.execute('''INSERT INTO checklist_questions
        (fase, pillar, dora_article, topic_title, control_description, question_text, sort_order)
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (old_fase, pillar, str(article), title, str(control), str(evidence) if evidence else "", int(article)*100))
    count += 1

conn.commit()
c.execute('SELECT COUNT(*) FROM checklist_questions')
total = c.fetchone()[0]
print(f'Rebuilt: {count} controls, Total: {total}')
conn.close()
