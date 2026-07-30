"""
Gera DORA_DevSecOps_Mapping.html — mesma tabela do PDF mas com
labels das perguntas/campos do dashboard em vez de checkmarks.
"""

FASES = ["Planeamento", "Codificação", "Construção", "Teste", "Deploy", "Operação", "Monitorização"]

# Cada entrada: { fase: "label curto" }
# Baseado nos campos reais dos templates T0–T5
ARTIGOS = [
    {
        "id": "Art. 5",
        "titulo": "Governance e Organização",
        "justificacao": "Define papéis, responsabilidades e supervisão da gestão do risco TIC pelo órgão de administração.",
        "fases": {
            "Planeamento": "T0 · Ativação de Pilares\n(P1–P5)",
        },
    },
    {
        "id": "Art. 6",
        "titulo": "Framework de Gestão do Risco TIC",
        "justificacao": "Estratégia, políticas e procedimentos de risco TIC; arquitetura de referência TIC; suporte à estratégia de negócio.",
        "fases": {
            "Planeamento": "T1 · dora_impact_verified\nT1 · Riscos ICT",
            "Operação": "T5 · incident_response_plan_active",
            "Monitorização": "T5 · continuous_vuln_assessment_active",
        },
    },
    {
        "id": "Art. 7",
        "titulo": "Sistemas, Protocolos e Ferramentas TIC",
        "justificacao": "Sistemas TIC fiáveis, com capacidade adequada e resiliência tecnológica; atualizados e proporcionais.",
        "fases": {
            "Construção": "T3 · systems_capacity_assessed\nT3 · patches_applied_or_planned",
            "Deploy": "T5 · pre_deploy_security_validated\nT5 · system_hardening_completed",
            "Operação": "T5 · systems_patches_current",
        },
    },
    {
        "id": "Art. 8",
        "titulo": "Identificação",
        "justificacao": "Inventário e classificação de ativos TIC; avaliação de risco por mudança (Art. 8(3)); dependências de terceiros (Art. 8(5)).",
        "fases": {
            "Planeamento": "T1 · User Stories\n(affects_critical_system,\nintroduces_ict_risk)",
            "Codificação": "T2 · Análise de Ameaças\nSTRIDE",
            "Construção": "T3 · dependency_inventory_updated",
        },
    },
    {
        "id": "Art. 9",
        "titulo": "Proteção e Prevenção",
        "justificacao": "Políticas de segurança, gestão de acessos, criptografia, change management documentado e patches (Art. 9(4)(f)).",
        "fases": {
            "Codificação": "T2 · zero_trust_mutual_auth\nT2 · zero_trust_segmentation\nT2 · zero_trust_least_privilege",
            "Construção": "T3 · owasp_guidelines_followed\nT3 · code_review_completed\nT3 · secrets_management_active\nT3 · auth_mechanisms_documented",
            "Deploy": "T5 · pre_deploy_security_validated\nT5 · system_hardening_completed\nT5 · secrets_rotated",
            "Operação": "T5 · systems_patches_current",
        },
    },
    {
        "id": "Art. 10",
        "titulo": "Deteção",
        "justificacao": "Mecanismos de deteção de anomalias, múltiplas camadas de controlo e monitorização de atividade.",
        "fases": {
            "Operação": "T5 · siem_active\nT5 · infra_monitoring_rules_defined",
            "Monitorização": "T5 · siem_active\nT5 · continuous_vuln_assessment_active\nT5 · tamper_protection_active",
        },
    },
    {
        "id": "Art. 11",
        "titulo": "Resposta e Recuperação",
        "justificacao": "Planos de continuidade TIC, BIA, testes de recuperação incluindo cenários de ciberataque e switchover.",
        "fases": {
            "Planeamento": "T1 · incident_response_plan_status\nT1 · Riscos ICT",
            "Teste": "T4 · incident_response_tested\nT4 · Testes de Resiliência",
            "Operação": "T5 · incident_response_plan_active\nT5 · rollback_plan_documented",
        },
    },
    {
        "id": "Art. 12",
        "titulo": "Políticas de Backup e Recuperação",
        "justificacao": "Políticas de backup, sistemas de restauro fisicamente segregados e capacidades redundantes.",
        "fases": {
            "Codificação": "T2 · backup_strategy_defined\nT2 · redundancy_configured",
            "Deploy": "T5 · backup_storage_segregated",
            "Operação": "T5 · backup_restore_tested\nT5 · backup_storage_segregated",
        },
    },
    {
        "id": "Art. 13",
        "titulo": "Aprendizagem e Evolução",
        "justificacao": "Revisões pós-incidente, lições aprendidas incorporadas no processo de risco, monitorização tecnológica e formação.",
        "fases": {
            "Planeamento": "T1 · Riscos ICT\n(lições aprendidas)",
            "Operação": "T5 · post_mortem_process_defined",
            "Monitorização": "T5 · continuous_vuln_assessment_active\nT5 · post_mortem_process_defined",
        },
    },
    {
        "id": "Art. 14",
        "titulo": "Comunicação",
        "justificacao": "Planos de comunicação de crise para incidentes TIC; responsável pela função de media.",
        "fases": {
            "Planeamento": "T1 · notes\n(plano de comunicação de crise)",
            "Operação": "T5 · crisis_comms_plan_tested",
        },
    },
    {
        "id": "Art. 15",
        "titulo": "Harmonização de Ferramentas e Políticas TIC",
        "justificacao": "RTS para segurança de redes, controlo de acesso, deteção de anomalias e continuidade.",
        "fases": {
            "Planeamento": "T0 · Ativação de Pilares\n(P1–P5)",
            "Codificação": "T2 · zero_trust_segmentation\nT2 · zero_trust_mutual_auth",
            "Construção": "T3 · auth_mechanisms_documented\nT3 · structured_logging_active",
        },
    },
    {
        "id": "Art. 16",
        "titulo": "Framework Simplificada de Risco TIC",
        "justificacao": "Requisitos proporcionais para entidades menores: framework documentada, monitorização, continuidade e testes.",
        "fases": {
            "Planeamento": "T0 · Ativação de Pilares\n(P1–P5)",
            "Teste": "T4 · risk_assessments_validated",
            "Operação": "T5 · incident_response_plan_active",
            "Monitorização": "T5 · siem_active",
        },
    },
    {
        "id": "Art. 17",
        "titulo": "Processo de Gestão de Incidentes TIC",
        "justificacao": "Processo de deteção, gestão e notificação; registos e indicadores de alerta precoce.",
        "fases": {
            "Operação": "T5 · notification_4h_documented\nT5 · incident_classification_defined",
            "Monitorização": "T5 · infra_monitoring_rules_defined\nT5 · siem_active",
        },
    },
    {
        "id": "Art. 18",
        "titulo": "Classificação de Incidentes",
        "justificacao": "Critérios de classificação: clientes afetados, duração, spread geográfico, perdas de dados, impacto económico.",
        "fases": {
            "Operação": "T5 · incident_classification_defined\nT5 · Registo de Incidentes\n(classification)",
            "Monitorização": "T5 · Registo de Incidentes\n(classification)",
        },
    },
    {
        "id": "Art. 19",
        "titulo": "Reporte de Incidentes Principais",
        "justificacao": "Obrigação de reporte às autoridades: notificação inicial, intermédio e relatório final.",
        "fases": {
            "Operação": "T5 · notification_4h_documented\nT5 · authority_contacts_identified",
            "Monitorização": "T5 · notification_4h_tested",
        },
    },
    {
        "id": "Art. 20",
        "titulo": "Harmonização do Conteúdo de Relatórios",
        "justificacao": "RTS/ITS para templates e formulários de reporte de incidentes.",
        "fases": {
            "Planeamento": "T1 · dora_impact_verified",
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 21",
        "titulo": "Centralização do Reporte",
        "justificacao": "Estudo de viabilidade de hub único europeu para reporte de incidentes TIC.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P2\n(incidentes)",
        },
    },
    {
        "id": "Art. 22",
        "titulo": "Feedback Supervisório",
        "justificacao": "Feedback das autoridades após reporte; estatísticas anuais agregadas sobre incidentes principais.",
        "fases": {
            "Operação": "T5 · post_mortem_process_defined",
            "Monitorização": "T5 · post_mortem_process_defined",
        },
    },
    {
        "id": "Art. 23",
        "titulo": "Incidentes de Pagamentos",
        "justificacao": "Extensão das obrigações de reporte a incidentes operacionais/segurança em pagamentos.",
        "fases": {
            "Operação": "T5 · incident_classification_defined\nT5 · notification_4h_documented",
            "Monitorização": "T5 · notification_4h_tested",
        },
    },
    {
        "id": "Art. 24",
        "titulo": "Requisitos Gerais de Testes",
        "justificacao": "Programa abrangente de testes de resiliência operacional digital; testes anuais a sistemas críticos.",
        "fases": {
            "Teste": "T4 · tlpt_completed_or_scheduled\nT4 · Testes de Resiliência",
        },
    },
    {
        "id": "Art. 25",
        "titulo": "Testes de Ferramentas e Sistemas TIC",
        "justificacao": "Avaliações de vulnerabilidades, análises open source, testes de cenário e penetração. Art. 25(2): avaliações obrigatórias antes de qualquer deployment/redeployment.",
        "fases": {
            "Codificação": "T3 · Scans de Pipeline\n(SAST / SCA)",
            "Construção": "T3 · Scans de Pipeline\n(IAC / DAST)",
            "Teste": "T4 · Pen Tests\nT4 · Testes de Segurança\nFuncionais",
            "Deploy": "T5 · post_deploy_scan_done",
        },
    },
    {
        "id": "Art. 26",
        "titulo": "Testes Avançados TLPT",
        "justificacao": "TLPT para entidades sistémicas em sistemas de produção live; mínimo de 3 em 3 anos.",
        "fases": {
            "Teste": "T4 · tlpt_applicable\nT4 · tlpt_completed_or_scheduled",
            "Deploy": "T4 · tlpt_date\n(data de realização)",
        },
    },
    {
        "id": "Art. 27",
        "titulo": "Requisitos para Testadores TLPT",
        "justificacao": "Critérios de qualificação, certificação e seguro dos testadores externos e internos.",
        "fases": {
            "Teste": "T4 · tlpt_tester_certified\nT4 · tlpt_tester_insured",
        },
    },
    {
        "id": "Art. 28",
        "titulo": "Princípios Gerais de Risco de Terceiros",
        "justificacao": "Estratégia de risco TIC de terceiros, registo de contratos, due diligence e cláusulas de saída.",
        "fases": {
            "Planeamento": "T1 · Inventário de Fornecedores\n(contract_status,\ncritical_system_access)",
            "Operação": "T5 · Avaliações de Fornecedores\n(evaluation_status)",
        },
    },
    {
        "id": "Art. 29",
        "titulo": "Avaliação do Risco de Concentração TIC",
        "justificacao": "Análise de concentração em fornecedores; avaliação de substituibilidade e subcontratação.",
        "fases": {
            "Planeamento": "T1 · Inventário de Fornecedores\nT1 · Riscos ICT (pillar P4)",
        },
    },
    {
        "id": "Art. 30",
        "titulo": "Cláusulas Contratuais Chave",
        "justificacao": "SLAs, direitos de auditoria, planos de contingência e cláusulas de saída nos contratos TIC.",
        "fases": {
            "Planeamento": "T2 · SLAs de Fornecedores\n(audit_rights,\nincident_notification_clause)",
            "Operação": "T5 · Avaliações de Fornecedores\n(sla_met)",
        },
    },
    {
        "id": "Art. 31",
        "titulo": "Designação de Fornecedores TIC Críticos",
        "justificacao": "Critérios e processo de designação; obrigação de filial na UE para terceiros críticos.",
        "fases": {
            "Planeamento": "T1 · Inventário de Fornecedores\n(critical_system_access)",
        },
    },
    {
        "id": "Art. 32",
        "titulo": "Estrutura do Framework de Supervisão",
        "justificacao": "Oversight Forum; composição e funções do comité de supervisão de terceiros críticos.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P4\n(terceiros)",
            "Operação": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 33",
        "titulo": "Tarefas do Lead Overseer",
        "justificacao": "Avaliação de segurança, continuidade, governação e auditoria dos fornecedores TIC críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores\n(evaluation_status)",
            "Monitorização": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 34",
        "titulo": "Coordenação entre Lead Overseers",
        "justificacao": "Rede de supervisão conjunta (JON) entre as três ESAs.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 35",
        "titulo": "Poderes do Lead Overseer",
        "justificacao": "Poderes de investigação, inspeção, recomendações e coimas sobre fornecedores críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores",
            "Monitorização": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 36",
        "titulo": "Exercício de Poderes Fora da UE",
        "justificacao": "Condições para inspeções em países terceiros onde fornecedores críticos operam.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 37",
        "titulo": "Pedido de Informação",
        "justificacao": "Poderes do Lead Overseer para solicitar documentação aos fornecedores críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores",
            "Monitorização": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 38",
        "titulo": "Investigações Gerais",
        "justificacao": "Poderes de acesso a registos, dados e procedimentos dos fornecedores críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores",
            "Monitorização": "T4 · audit_trail_integrity_verified",
        },
    },
    {
        "id": "Art. 39",
        "titulo": "Inspeções",
        "justificacao": "Poderes de inspeção on-site e selagem de instalações dos fornecedores críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores",
            "Monitorização": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 40",
        "titulo": "Supervisão Contínua",
        "justificacao": "Equipas de exame conjuntas para supervisão contínua dos fornecedores TIC críticos.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores\n(evaluation_status)",
            "Monitorização": "T5 · continuous_vuln_assessment_active",
        },
    },
    {
        "id": "Art. 41",
        "titulo": "Harmonização das Condições de Supervisão",
        "justificacao": "RTS para composição de equipas e conteúdo de informação de supervisão.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P4",
            "Operação": "T5 · Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 42",
        "titulo": "Follow-up pelas Autoridades Competentes",
        "justificacao": "Acompanhamento das recomendações do Lead Overseer; suspensão ou rescisão como último recurso.",
        "fases": {
            "Operação": "T5 · Avaliações de Fornecedores",
            "Monitorização": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 43",
        "titulo": "Taxas de Supervisão",
        "justificacao": "Financiamento das atividades de supervisão por taxas aos fornecedores críticos.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P4\n(terceiros críticos)",
        },
    },
    {
        "id": "Art. 44",
        "titulo": "Cooperação Internacional",
        "justificacao": "Acordos administrativos com autoridades de países terceiros para cooperação no risco TIC.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P5\n(partilha de informação)",
        },
    },
    {
        "id": "Art. 45",
        "titulo": "Partilha de Informação sobre Ameaças",
        "justificacao": "Mecanismos voluntários de partilha de inteligência sobre ameaças entre entidades financeiras.",
        "fases": {
            "Operação": "T5 · threat_intelligence_feeds_active",
            "Monitorização": "T5 · Acordos de Partilha\n(ioc_sharing_active,\nthreat_intel_incorporated)",
        },
    },
    {
        "id": "Art. 46",
        "titulo": "Autoridades Competentes",
        "justificacao": "Identificação das autoridades nacionais responsáveis pela supervisão do cumprimento do DORA.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares\n(identificação de autoridades)",
        },
    },
    {
        "id": "Art. 47",
        "titulo": "Cooperação com NIS2",
        "justificacao": "Articulação com a Diretiva NIS2; partilha de informação com CSIRTs e pontos de contacto únicos.",
        "fases": {
            "Planeamento": "T0 · Ativação Pilares P5",
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 48",
        "titulo": "Cooperação entre Autoridades",
        "justificacao": "Troca de informação entre autoridades competentes e Lead Overseer.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
            "Monitorização": "T5 · Acordos de Partilha\n(authority_reporting_active)",
        },
    },
    {
        "id": "Art. 49",
        "titulo": "Exercícios Cross-Sector",
        "justificacao": "Exercícios de crise e comunicação cross-sector para ataques cibernéticos de grande escala.",
        "fases": {
            "Planeamento": "T1 · Riscos ICT\n(cenários de crise)",
            "Teste": "T4 · Exercícios Cross-Sector",
            "Operação": "T5 · crisis_comms_plan_tested",
        },
    },
    {
        "id": "Art. 50",
        "titulo": "Sanções Administrativas",
        "justificacao": "Poderes de supervisão, investigação e sanção das autoridades competentes.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 51",
        "titulo": "Exercício do Poder Sancionatório",
        "justificacao": "Critérios para determinação do tipo e nível de sanção administrativa.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 52",
        "titulo": "Sanções Penais",
        "justificacao": "Articulação com sanções penais nacionais; coordenação com autoridades judiciais.",
        "fases": {
            "Operação": "T5 · authority_contacts_identified",
        },
    },
    {
        "id": "Art. 58",
        "titulo": "Cláusula de Revisão",
        "justificacao": "Revisão da regulação pela Comissão Europeia em 2028; avaliação de eficácia e âmbito.",
        "fases": {
            "Planeamento": "T0 · Ativação de Pilares\n(revisão 2028)",
        },
    },
]

# ── Cores por fase ──────────────────────────────────────────────────────────────
FASE_COLORS = {
    "Planeamento":   "#5B9BD5",
    "Codificação":   "#70AD47",
    "Construção":    "#ED7D31",
    "Teste":         "#FFC000",
    "Deploy":        "#9E3FCF",
    "Operação":      "#4BACC6",
    "Monitorização": "#FF4D4D",
}

FASE_TEXT = {
    "Planeamento":   "#fff",
    "Codificação":   "#fff",
    "Construção":    "#fff",
    "Teste":         "#000",
    "Deploy":        "#fff",
    "Operação":      "#fff",
    "Monitorização": "#fff",
}

# Mapeamento fase → template principal (para legenda)
FASE_TEMPLATE = {
    "Planeamento":   "T0 / T1",
    "Codificação":   "T2 / T3",
    "Construção":    "T3",
    "Teste":         "T4",
    "Deploy":        "T5",
    "Operação":      "T5",
    "Monitorização": "T5",
}


def gerar_html() -> str:
    rows = ""
    for i, art in enumerate(ARTIGOS):
        bg = "#f9f9fb" if i % 2 == 0 else "#fff"
        cells = ""
        for fase in FASES:
            label = art["fases"].get(fase, "")
            if label:
                color = FASE_COLORS[fase]
                text_color = FASE_TEXT[fase]
                # Converte \n em <br>
                label_html = label.replace("\n", "<br>")
                cells += (
                    f'<td style="background:{color};color:{text_color};'
                    f'font-size:9.5px;line-height:1.35;padding:5px 4px;'
                    f'vertical-align:top;white-space:normal;">'
                    f'{label_html}</td>'
                )
            else:
                cells += '<td style="background:#eef0f3;"></td>'

        rows += f"""
        <tr style="background:{bg};">
            <td style="font-weight:700;color:#1f497d;white-space:nowrap;padding:6px 8px;">{art['id']}</td>
            <td style="padding:6px 8px;font-size:10.5px;">{art['titulo']}</td>
            {cells}
            <td style="font-size:9px;color:#444;padding:6px 8px;">{art['justificacao']}</td>
        </tr>"""

    # Linha de legenda do template
    legend_cells = "".join(
        f'<td style="font-size:9px;color:#666;text-align:center;">{FASE_TEMPLATE[f]}</td>'
        for f in FASES
    )

    # Cabeçalho das fases
    header_cells = "".join(
        f'<th style="background:{FASE_COLORS[f]};color:{FASE_TEXT[f]};'
        f'padding:8px 4px;font-size:10px;text-align:center;">{f}</th>'
        for f in FASES
    )

    html = f"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8">
<title>DORA – Mapeamento para Fases DevSecOps (com perguntas)</title>
<style>
  body {{ font-family: Calibri, Arial, sans-serif; margin: 16px; font-size: 11px; }}
  h1   {{ font-size: 15px; color: #1f497d; margin-bottom: 4px; }}
  h2   {{ font-size: 11px; color: #555; font-weight: normal; margin-top: 0; margin-bottom: 14px; }}
  table {{ border-collapse: collapse; width: 100%; table-layout: fixed; }}
  th, td {{ border: 1px solid #c8d0da; vertical-align: middle; word-wrap: break-word; }}
  th {{ font-weight: 600; }}
  .col-art   {{ width: 62px; }}
  .col-title {{ width: 145px; }}
  .col-fase  {{ width: 108px; }}
  .col-just  {{ width: 190px; }}

  /* Legenda */
  .legend {{ margin-bottom: 14px; display: flex; gap: 8px; flex-wrap: wrap; }}
  .leg-item {{ display:flex; align-items:center; gap: 4px; font-size: 10px; }}
  .leg-box  {{ width:14px; height:14px; border-radius:2px; }}

  @media print {{
    body {{ margin: 6mm; font-size: 9px; }}
    table {{ font-size: 9px; }}
    h1 {{ font-size: 12px; }}
  }}
</style>
</head>
<body>

<h1>DORA (Reg. EU 2022/2554) — Mapeamento para Fases DevSecOps</h1>
<h2>Cada célula identifica o campo / pergunta do dashboard que cobre aquele artigo naquela fase</h2>

<div class="legend">
  {"".join(f'<div class="leg-item"><div class="leg-box" style="background:{FASE_COLORS[f]};"></div>{f} ({FASE_TEMPLATE[f]})</div>' for f in FASES)}
</div>

<table>
  <thead>
    <tr>
      <th class="col-art"  style="background:#1f497d;color:#fff;padding:8px;">Artigo DORA</th>
      <th class="col-title" style="background:#1f497d;color:#fff;padding:8px;">Título / Temática</th>
      {header_cells}
      <th class="col-just"  style="background:#1f497d;color:#fff;padding:8px;">Justificação / Requisito Chave</th>
    </tr>
    <tr style="background:#dce6f1;">
      <td colspan="2" style="font-size:9px;color:#666;padding:3px 8px;">Template principal →</td>
      {legend_cells}
      <td></td>
    </tr>
  </thead>
  <tbody>
    {rows}
  </tbody>
</table>

<p style="font-size:9px;color:#888;margin-top:10px;">
  Gerado automaticamente em {__import__('datetime').date.today().isoformat()} |
  Fontes: DORA Reg. EU 2022/2554 · Dashboard Templates T0–T5
</p>
</body>
</html>
"""
    return html


if __name__ == "__main__":
    output = "DOC/DORA_DevSecOps_Mapping_Questions.html"
    with open(output, "w", encoding="utf-8") as f:
        f.write(gerar_html())
    print(f"Gerado: {output}")
