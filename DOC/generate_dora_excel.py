"""
Gera DORA_DevSecOps_Mapping_Questions.xlsx
Mesma tabela do PDF mas com labels das perguntas/campos do dashboard em vez de checkmarks.
"""

from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter

FASES = ["Planeamento", "Codificação", "Construção", "Teste", "Deploy", "Operação", "Monitorização"]

FASE_COLORS = {
    "Planeamento":   "5B9BD5",
    "Codificação":   "70AD47",
    "Construção":    "ED7D31",
    "Teste":         "FFC000",
    "Deploy":        "9E3FCF",
    "Operação":      "4BACC6",
    "Monitorização": "FF4D4D",
}

FASE_TEXT_DARK = {"Teste"}  # fundo claro → texto preto

FASE_TEMPLATE = {
    "Planeamento":   "T0 / T1",
    "Codificação":   "T2 / T3",
    "Construção":    "T3",
    "Teste":         "T4",
    "Deploy":        "T5",
    "Operação":      "T5",
    "Monitorização": "T5",
}

ARTIGOS = [
    {
        "id": "Art. 5",
        "titulo": "Governance e Organização",
        "justificacao": "Define papéis, responsabilidades e supervisão da gestão do risco TIC pelo órgão de administração.",
        "fases": {
            "Planeamento": "T0 › Ativação de Pilares\n(Responder P1–P5)",
        },
    },
    {
        "id": "Art. 6",
        "titulo": "Framework de Gestão do Risco TIC",
        "justificacao": "Estratégia, políticas e procedimentos de risco TIC; arquitetura de referência TIC; suporte à estratégia de negócio.",
        "fases": {
            "Planeamento": "T1 · Impacto DORA verificado\n    para este sprint\nT1 › Riscos ICT",
            "Operação": "T5 · Plano de resposta a\n    incidentes ativo",
            "Monitorização": "T5 · Avaliação contínua de\n    vulnerabilidades ativa",
        },
    },
    {
        "id": "Art. 7",
        "titulo": "Sistemas, Protocolos e Ferramentas TIC",
        "justificacao": "Sistemas TIC fiáveis, com capacidade adequada e resiliência tecnológica; atualizados e proporcionais.",
        "fases": {
            "Construção": "T3 · Capacidade dos sistemas\n    TIC avaliada\nT3 · Patches e atualizações\n    aplicados ou planeados",
            "Deploy": "T5 · Segurança pré-deploy\n    validada\nT5 · Hardening do sistema\n    concluído",
            "Operação": "T5 · Sistemas TIC com patches\n    em dia (Art. 7)",
        },
    },
    {
        "id": "Art. 8",
        "titulo": "Identificação",
        "justificacao": "Inventário e classificação de ativos TIC; avaliação de risco por mudança (Art. 8(3)); dependências de terceiros (Art. 8(5)).",
        "fases": {
            "Planeamento": "T1 › User Stories\n(Afeta sistema crítico?\nIntroduz risco ICT?)",
            "Codificação": "T2 › Threat Model STRIDE",
            "Construção": "T3 · Inventário de\n    dependências atualizado",
        },
    },
    {
        "id": "Art. 9",
        "titulo": "Proteção e Prevenção",
        "justificacao": "Políticas de segurança, gestão de acessos, criptografia, change management documentado e patches (Art. 9(4)(f)).",
        "fases": {
            "Codificação": "T2 · Autenticação mútua\nT2 · Segmentação de rede\nT2 · Mínimo privilégio",
            "Construção": "T3 · OWASP guidelines seguidas\nT3 · Code review completo\nT3 · Gestão de secrets ativa\nT3 · Mecanismos de autenticação\n    documentados",
            "Deploy": "T5 · Segurança pré-deploy\n    validada\nT5 · Hardening do sistema\n    concluído\nT5 · Secrets rotacionados",
            "Operação": "T5 · Sistemas TIC com patches\n    em dia (Art. 7)",
        },
    },
    {
        "id": "Art. 10",
        "titulo": "Deteção",
        "justificacao": "Mecanismos de deteção de anomalias, múltiplas camadas de controlo e monitorização de atividade.",
        "fases": {
            "Operação": "T5 · SIEM ativo\nT5 · Regras de monitorização\n    de infra definidas",
            "Monitorização": "T5 · SIEM ativo\nT5 · Avaliação contínua de\n    vulnerabilidades ativa\nT3 · Proteção contra\n    adulteração ativa",
        },
    },
    {
        "id": "Art. 11",
        "titulo": "Resposta e Recuperação",
        "justificacao": "Planos de continuidade TIC, BIA, testes de recuperação incluindo cenários de ciberataque e switchover.",
        "fases": {
            "Planeamento": "T1 · Status do Plano de\n    Resposta a Incidentes\nT1 › Riscos ICT",
            "Teste": "T4 · Resposta a incidentes\n    testada\nT4 › Testes de Resiliência",
            "Operação": "T5 · Plano de resposta a\n    incidentes ativo\nT5 · Plano de rollback\n    documentado",
        },
    },
    {
        "id": "Art. 12",
        "titulo": "Políticas de Backup e Recuperação",
        "justificacao": "Políticas de backup, sistemas de restauro fisicamente segregados e capacidades redundantes.",
        "fases": {
            "Codificação": "T2 · Estratégia de backup\n    definida\nT2 · Redundância configurada",
            "Deploy": "T5 · Armazenamento de backup\n    fisicamente segregado\n    (Art. 12)",
            "Operação": "T5 · Restauro de backup testado\n    neste sprint (Art. 12)\nT5 · Armazenamento de backup\n    fisicamente segregado\n    (Art. 12)",
        },
    },
    {
        "id": "Art. 13",
        "titulo": "Aprendizagem e Evolução",
        "justificacao": "Revisões pós-incidente, lições aprendidas incorporadas no processo de risco, monitorização tecnológica e formação.",
        "fases": {
            "Planeamento": "T1 › Riscos ICT\n(lições aprendidas / estado)",
            "Operação": "T5 · Processo de post-mortem\n    definido",
            "Monitorização": "T5 · Avaliação contínua de\n    vulnerabilidades ativa\nT5 · Processo de post-mortem\n    definido",
        },
    },
    {
        "id": "Art. 14",
        "titulo": "Comunicação",
        "justificacao": "Planos de comunicação de crise para incidentes TIC; responsável pela função de media.",
        "fases": {
            "Planeamento": "T1 · Notas\n(plano de comunicação\nde crise)",
            "Operação": "T5 · Plano de comunicação de\n    crise testado (Art. 14)",
        },
    },
    {
        "id": "Art. 15",
        "titulo": "Harmonização de Ferramentas e Políticas TIC",
        "justificacao": "RTS para segurança de redes, controlo de acesso, deteção de anomalias e continuidade.",
        "fases": {
            "Planeamento": "T0 › Ativação de Pilares\n(Responder P1–P5)",
            "Codificação": "T2 · Segmentação de rede\nT2 · Autenticação mútua",
            "Construção": "T3 · Mecanismos de autenticação\n    documentados\nT3 · Structured logging ativo",
        },
    },
    {
        "id": "Art. 16",
        "titulo": "Framework Simplificada de Risco TIC",
        "justificacao": "Requisitos proporcionais para entidades menores: framework documentada, monitorização, continuidade e testes.",
        "fases": {
            "Planeamento": "T0 › Ativação de Pilares\n(Responder P1–P5)",
            "Teste": "T4 · Avaliações de risco\n    validadas",
            "Operação": "T5 · Plano de resposta a\n    incidentes ativo",
            "Monitorização": "T5 · SIEM ativo",
        },
    },
    {
        "id": "Art. 17",
        "titulo": "Processo de Gestão de Incidentes TIC",
        "justificacao": "Processo de deteção, gestão e notificação; registos e indicadores de alerta precoce.",
        "fases": {
            "Operação": "T5 · Notificação 4h documentada\nT5 · Classificação de incidentes\n    definida\nT5 › Incidentes ICT",
            "Monitorização": "T5 · Regras de monitorização\n    de infra definidas\nT5 · SIEM ativo",
        },
    },
    {
        "id": "Art. 18",
        "titulo": "Classificação de Incidentes",
        "justificacao": "Critérios de classificação: clientes afetados, duração, spread geográfico, perdas de dados, impacto económico.",
        "fases": {
            "Operação": "T5 · Classificação de incidentes\n    definida\nT5 › Incidentes ICT\n(campo: Classificação)",
            "Monitorização": "T5 › Incidentes ICT\n(campo: Classificação)",
        },
    },
    {
        "id": "Art. 19",
        "titulo": "Reporte de Incidentes Principais",
        "justificacao": "Obrigação de reporte às autoridades: notificação inicial, intermédio e relatório final.",
        "fases": {
            "Operação": "T5 · Notificação 4h documentada\nT5 · Contactos de autoridade\n    identificados\nT5 › Incidentes ICT\n(campo: Autoridade notificada)",
            "Monitorização": "T5 · Notificação 4h testada",
        },
    },
    {
        "id": "Art. 20",
        "titulo": "Harmonização do Conteúdo de Relatórios",
        "justificacao": "RTS/ITS para templates e formulários de reporte de incidentes.",
        "fases": {
            "Planeamento": "T1 · Impacto DORA verificado\n    para este sprint",
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 21",
        "titulo": "Centralização do Reporte",
        "justificacao": "Estudo de viabilidade de hub único europeu para reporte de incidentes TIC.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P2\n(Gestão de Incidentes)",
        },
    },
    {
        "id": "Art. 22",
        "titulo": "Feedback Supervisório",
        "justificacao": "Feedback das autoridades após reporte; estatísticas anuais agregadas sobre incidentes principais.",
        "fases": {
            "Operação": "T5 · Processo de post-mortem\n    definido",
            "Monitorização": "T5 · Processo de post-mortem\n    definido",
        },
    },
    {
        "id": "Art. 23",
        "titulo": "Incidentes de Pagamentos",
        "justificacao": "Extensão das obrigações de reporte a incidentes operacionais/segurança em pagamentos.",
        "fases": {
            "Operação": "T5 · Classificação de incidentes\n    definida\nT5 · Notificação 4h documentada",
            "Monitorização": "T5 · Notificação 4h testada",
        },
    },
    {
        "id": "Art. 24",
        "titulo": "Requisitos Gerais de Testes",
        "justificacao": "Programa abrangente de testes de resiliência operacional digital; testes anuais a sistemas críticos.",
        "fases": {
            "Teste": "T4 · TLPT concluído ou\n    agendado\nT4 › Testes de Resiliência",
        },
    },
    {
        "id": "Art. 25",
        "titulo": "Testes de Ferramentas e Sistemas TIC",
        "justificacao": "Avaliações de vulnerabilidades, análises open source, testes de cenário e penetração. Art. 25(2): avaliações obrigatórias antes de qualquer deployment/redeployment.",
        "fases": {
            "Codificação": "T3 › Pipeline Scans\n(SAST / SCA)",
            "Construção": "T3 › Pipeline Scans\n(IAC / DAST)",
            "Teste": "T4 › Pen Tests\nT4 › Testes Funcionais\n    de Segurança",
            "Deploy": "T5 · Scan pós-deploy realizado",
        },
    },
    {
        "id": "Art. 26",
        "titulo": "Testes Avançados TLPT",
        "justificacao": "TLPT para entidades sistémicas em sistemas de produção live; mínimo de 3 em 3 anos.",
        "fases": {
            "Teste": "T4 · TLPT aplicável a\n    esta entidade\nT4 · TLPT concluído ou\n    agendado",
            "Deploy": "T4 · Data TLPT\n(campo: Data)",
        },
    },
    {
        "id": "Art. 27",
        "titulo": "Requisitos para Testadores TLPT",
        "justificacao": "Critérios de qualificação, certificação e seguro dos testadores externos e internos.",
        "fases": {
            "Teste": "T4 · Testador TLPT certificado\n    (Art. 27 DORA)\nT4 · Testador TLPT com seguro\n    profissional (Art. 27 DORA)",
        },
    },
    {
        "id": "Art. 28",
        "titulo": "Princípios Gerais de Risco de Terceiros",
        "justificacao": "Estratégia de risco TIC de terceiros, registo de contratos, due diligence e cláusulas de saída.",
        "fases": {
            "Planeamento": "T1 › Inventário de Fornecedores\n(Estado do contrato,\nAcesso a sistema crítico)",
            "Operação": "T5 › Avaliações de Fornecedores\n(Estado da Avaliação)",
        },
    },
    {
        "id": "Art. 29",
        "titulo": "Avaliação do Risco de Concentração TIC",
        "justificacao": "Análise de concentração em fornecedores; avaliação de substituibilidade e subcontratação.",
        "fases": {
            "Planeamento": "T1 › Inventário de Fornecedores\nT1 › Riscos ICT (Pilar P4)",
        },
    },
    {
        "id": "Art. 30",
        "titulo": "Cláusulas Contratuais Chave",
        "justificacao": "SLAs, direitos de auditoria, planos de contingência e cláusulas de saída nos contratos TIC.",
        "fases": {
            "Planeamento": "T2 › SLAs de Fornecedores\n(Direitos de auditoria,\nCláusula notif. incidente)",
            "Operação": "T5 › Avaliações de Fornecedores\n(SLA cumprido)",
        },
    },
    {
        "id": "Art. 31",
        "titulo": "Designação de Fornecedores TIC Críticos",
        "justificacao": "Critérios e processo de designação; obrigação de filial na UE para terceiros críticos.",
        "fases": {
            "Planeamento": "T1 › Inventário de Fornecedores\n(Acesso a sistema crítico)",
        },
    },
    {
        "id": "Art. 32",
        "titulo": "Estrutura do Framework de Supervisão",
        "justificacao": "Oversight Forum; composição e funções do comité de supervisão de terceiros críticos.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P4\n(Risco de Terceiros)",
            "Operação": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 33",
        "titulo": "Tarefas do Lead Overseer",
        "justificacao": "Avaliação de segurança, continuidade, governação e auditoria dos fornecedores TIC críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores\n(Estado da Avaliação)",
            "Monitorização": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 34",
        "titulo": "Coordenação entre Lead Overseers",
        "justificacao": "Rede de supervisão conjunta (JON) entre as três ESAs.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 35",
        "titulo": "Poderes do Lead Overseer",
        "justificacao": "Poderes de investigação, inspeção, recomendações e coimas sobre fornecedores críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores",
            "Monitorização": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 36",
        "titulo": "Exercício de Poderes Fora da UE",
        "justificacao": "Condições para inspeções em países terceiros onde fornecedores críticos operam.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 37",
        "titulo": "Pedido de Informação",
        "justificacao": "Poderes do Lead Overseer para solicitar documentação aos fornecedores críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores",
            "Monitorização": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 38",
        "titulo": "Investigações Gerais",
        "justificacao": "Poderes de acesso a registos, dados e procedimentos dos fornecedores críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores",
            "Monitorização": "T4 · Integridade do audit trail\n    verificada",
        },
    },
    {
        "id": "Art. 39",
        "titulo": "Inspeções",
        "justificacao": "Poderes de inspeção on-site e selagem de instalações dos fornecedores críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores",
            "Monitorização": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 40",
        "titulo": "Supervisão Contínua",
        "justificacao": "Equipas de exame conjuntas para supervisão contínua dos fornecedores TIC críticos.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores\n(Estado da Avaliação)",
            "Monitorização": "T5 · Avaliação contínua de\n    vulnerabilidades ativa",
        },
    },
    {
        "id": "Art. 41",
        "titulo": "Harmonização das Condições de Supervisão",
        "justificacao": "RTS para composição de equipas e conteúdo de informação de supervisão.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P4\n(Risco de Terceiros)",
            "Operação": "T5 › Avaliações de Fornecedores",
        },
    },
    {
        "id": "Art. 42",
        "titulo": "Follow-up pelas Autoridades Competentes",
        "justificacao": "Acompanhamento das recomendações do Lead Overseer; suspensão ou rescisão como último recurso.",
        "fases": {
            "Operação": "T5 › Avaliações de Fornecedores",
            "Monitorização": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 43",
        "titulo": "Taxas de Supervisão",
        "justificacao": "Financiamento das atividades de supervisão por taxas aos fornecedores críticos.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P4\n(Risco de Terceiros)",
        },
    },
    {
        "id": "Art. 44",
        "titulo": "Cooperação Internacional",
        "justificacao": "Acordos administrativos com autoridades de países terceiros para cooperação no risco TIC.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P5\n(Partilha de Informação)",
        },
    },
    {
        "id": "Art. 45",
        "titulo": "Partilha de Informação sobre Ameaças",
        "justificacao": "Mecanismos voluntários de partilha de inteligência sobre ameaças entre entidades financeiras.",
        "fases": {
            "Operação": "T5 · Feeds de threat intelligence\n    ativos",
            "Monitorização": "T5 › Acordos de Partilha\n    de Informação\n(Partilha de IOCs,\nThreat intel incorporada)",
        },
    },
    {
        "id": "Art. 46",
        "titulo": "Autoridades Competentes",
        "justificacao": "Identificação das autoridades nacionais responsáveis pela supervisão do cumprimento do DORA.",
        "fases": {
            "Planeamento": "T0 › Ativação de Pilares\n(identificação de autoridades)",
        },
    },
    {
        "id": "Art. 47",
        "titulo": "Cooperação com NIS2",
        "justificacao": "Articulação com a Diretiva NIS2; partilha de informação com CSIRTs e pontos de contacto únicos.",
        "fases": {
            "Planeamento": "T0 › Ativação Pilares P5",
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 48",
        "titulo": "Cooperação entre Autoridades",
        "justificacao": "Troca de informação entre autoridades competentes e Lead Overseer.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
            "Monitorização": "T5 › Acordos de Partilha\n    de Informação\n(Reporting a autoridade)",
        },
    },
    {
        "id": "Art. 49",
        "titulo": "Exercícios Cross-Sector",
        "justificacao": "Exercícios de crise e comunicação cross-sector para ataques cibernéticos de grande escala.",
        "fases": {
            "Planeamento": "T1 › Riscos ICT\n(cenários de crise)",
            "Teste": "T4 › Exercícios Cross-Sector\n    – Art. 49",
            "Operação": "T5 · Plano de comunicação de\n    crise testado (Art. 14)",
        },
    },
    {
        "id": "Art. 50",
        "titulo": "Sanções Administrativas",
        "justificacao": "Poderes de supervisão, investigação e sanção das autoridades competentes.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 51",
        "titulo": "Exercício do Poder Sancionatório",
        "justificacao": "Critérios para determinação do tipo e nível de sanção administrativa.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 52",
        "titulo": "Sanções Penais",
        "justificacao": "Articulação com sanções penais nacionais; coordenação com autoridades judiciais.",
        "fases": {
            "Operação": "T5 · Contactos de autoridade\n    identificados",
        },
    },
    {
        "id": "Art. 58",
        "titulo": "Cláusula de Revisão",
        "justificacao": "Revisão da regulação pela Comissão Europeia em 2028; avaliação de eficácia e âmbito.",
        "fases": {
            "Planeamento": "T0 › Ativação de Pilares\n(revisão 2028)",
        },
    },
]


def thin_border():
    s = Side(style="thin", color="B0B8C8")
    return Border(left=s, right=s, top=s, bottom=s)


def header_border():
    s = Side(style="medium", color="1F497D")
    return Border(left=s, right=s, top=s, bottom=s)


def build_excel():
    wb = Workbook()
    ws = wb.active
    ws.title = "DORA DevSecOps Mapping"

    # ── Título ──────────────────────────────────────────────────────────────────
    ws.merge_cells("A1:J1")
    title_cell = ws["A1"]
    title_cell.value = "DORA (Reg. EU 2022/2554) — Mapeamento para Fases DevSecOps"
    title_cell.font = Font(name="Calibri", bold=True, size=14, color="FFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="1F497D")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 26

    # ── Subtítulo ───────────────────────────────────────────────────────────────
    ws.merge_cells("A2:J2")
    sub = ws["A2"]
    sub.value = "Cada célula identifica o campo / pergunta do dashboard que cobre aquele artigo naquela fase"
    sub.font = Font(name="Calibri", italic=True, size=10, color="555555")
    sub.fill = PatternFill("solid", fgColor="DCE6F1")
    sub.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 18

    # ── Cabeçalho principal (linha 3) ────────────────────────────────────────────
    headers = ["Artigo DORA", "Título / Temática"] + FASES + ["Justificação / Requisito Chave"]
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=3, column=col_idx, value=h)
        cell.font = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = header_border()
        if h in FASE_COLORS:
            cell.fill = PatternFill("solid", fgColor=FASE_COLORS[h])
            if h in FASE_TEXT_DARK:
                cell.font = Font(name="Calibri", bold=True, size=10, color="000000")
        else:
            cell.fill = PatternFill("solid", fgColor="1F497D")
    ws.row_dimensions[3].height = 30

    # ── Linha de template (linha 4) ───────────────────────────────────────────
    ws.cell(row=4, column=1, value="Template →").font = Font(italic=True, size=9, color="666666")
    ws.cell(row=4, column=1).fill = PatternFill("solid", fgColor="EEF0F5")
    ws.cell(row=4, column=2, value="").fill   = PatternFill("solid", fgColor="EEF0F5")
    for col_idx, fase in enumerate(FASES, start=3):
        cell = ws.cell(row=4, column=col_idx, value=FASE_TEMPLATE[fase])
        cell.font = Font(italic=True, size=9, color="444444")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.fill = PatternFill("solid", fgColor="EEF0F5")
        cell.border = thin_border()
    ws.cell(row=4, column=10).fill = PatternFill("solid", fgColor="EEF0F5")
    ws.row_dimensions[4].height = 15

    # ── Dados ─────────────────────────────────────────────────────────────────
    for row_idx, art in enumerate(ARTIGOS, start=5):
        row_bg = "F9F9FB" if row_idx % 2 == 0 else "FFFFFF"

        # Artigo ID
        c = ws.cell(row=row_idx, column=1, value=art["id"])
        c.font = Font(name="Calibri", bold=True, size=10, color="1F497D")
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.fill = PatternFill("solid", fgColor=row_bg)
        c.border = thin_border()

        # Título
        c = ws.cell(row=row_idx, column=2, value=art["titulo"])
        c.font = Font(name="Calibri", size=10)
        c.alignment = Alignment(vertical="center", wrap_text=True)
        c.fill = PatternFill("solid", fgColor=row_bg)
        c.border = thin_border()

        # Fases
        for col_idx, fase in enumerate(FASES, start=3):
            label = art["fases"].get(fase, "")
            c = ws.cell(row=row_idx, column=col_idx, value=label)
            c.alignment = Alignment(vertical="top", wrap_text=True, horizontal="left")
            c.border = thin_border()
            if label:
                color = FASE_COLORS[fase]
                # Fundo muito suave (mistura com branco)
                light = lighten(color)
                c.fill = PatternFill("solid", fgColor=light)
                text_color = "000000" if fase in FASE_TEXT_DARK else "1a1a2e"
                c.font = Font(name="Calibri", size=9, color=text_color)
            else:
                c.fill = PatternFill("solid", fgColor="EEF0F3")
                c.font = Font(name="Calibri", size=9)

        # Justificação
        c = ws.cell(row=row_idx, column=10, value=art["justificacao"])
        c.font = Font(name="Calibri", size=9, color="444444")
        c.alignment = Alignment(vertical="top", wrap_text=True)
        c.fill = PatternFill("solid", fgColor=row_bg)
        c.border = thin_border()

        ws.row_dimensions[row_idx].height = auto_height(art)

    # ── Larguras de coluna ─────────────────────────────────────────────────────
    col_widths = [11, 22] + [19] * 7 + [38]
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # ── Legenda de notação ────────────────────────────────────────────────────
    legend_row = 5 + len(ARTIGOS) + 1
    ws.merge_cells(f"A{legend_row}:J{legend_row}")
    leg = ws.cell(row=legend_row, column=1,
                  value="Legenda:  T·  = campo / checkbox individual na UI do dashboard  |  T›  = secção / tabela na UI do dashboard")
    leg.font = Font(name="Calibri", italic=True, size=9, color="555555")
    leg.fill = PatternFill("solid", fgColor="EEF0F5")
    leg.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[legend_row].height = 16

    # ── Freeze panes ──────────────────────────────────────────────────────────
    ws.freeze_panes = "C5"

    # ── Filtro automático ─────────────────────────────────────────────────────
    ws.auto_filter.ref = f"A3:J{4 + len(ARTIGOS)}"

    return wb


def lighten(hex_color: str, factor: float = 0.30) -> str:
    """Mistura a cor com branco pelo factor dado (0=cor pura, 1=branco puro)."""
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    r2 = int(r + (255 - r) * (1 - factor))
    g2 = int(g + (255 - g) * (1 - factor))
    b2 = int(b + (255 - b) * (1 - factor))
    return f"{r2:02X}{g2:02X}{b2:02X}"


def auto_height(art: dict) -> float:
    """Estima altura da linha baseada no label mais longo."""
    max_lines = 1
    for label in art["fases"].values():
        lines = label.count("\n") + 1
        max_lines = max(max_lines, lines)
    return max(18, max_lines * 13 + 6)


if __name__ == "__main__":
    output = "DOC/DORA_DevSecOps_Mapping_Questions.xlsx"
    wb = build_excel()
    wb.save(output)
    print(f"Gerado: {output}")
