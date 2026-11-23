# DORA Compliance Dashboard — Dados da framework

Fonte: `backend/main.py`, `backend/models.py`, `backend/routers/qualification.py`, `backend/routers/checklist.py`, `frontend/src/pages/QualificationPage.tsx`, `db/dora.db`.

## 1. Texto exato das perguntas de qualificação por pilar

| Chave | Pilar | Pergunta |
|---|---|---|
| P1_Q1 | P1 | O sistema suporta funções críticas ou importantes da instituição? |
| P1_Q2 | P1 | O sistema processa dados financeiros ou de clientes? |
| P1_Q3 | P1 | O projeto envolve alterações à infraestrutura de produção? |
| P1_Q4 | P1 | O projeto introduz novas tecnologias ou arquiteturas? |
| P2_Q1 | P2 | O sistema estará em produção e sujeito a monitorização contínua? |
| P2_Q2 | P2 | Uma falha do sistema pode causar interrupção de serviços financeiros? |
| P2_Q3 | P2 | O sistema processa transações em tempo real? |
| P3_Q1 | P3 | O projeto afeta sistemas classificados como críticos pela instituição? |
| P3_Q2 | P3 | A instituição está sujeita a TLPT obrigatório (Art. 26) para este tipo de sistema? |
| P3_Q3 | P3 | O projeto introduz alterações significativas a sistemas existentes? |
| P4_Q1 | P4 | O projeto envolve fornecedores TIC externos? |
| P4_Q2 | P4 | Algum fornecedor terá acesso a sistemas ou dados críticos? |
| P4_Q3 | P4 | O projeto depende de serviços cloud ou infraestrutura de terceiros? |
| P5_Q1 | P5 | A instituição participa em acordos de partilha de informação? |
| P5_Q2 | P5 | O projeto envolve sistemas onde IOCs devem ser reportados ao setor? |

Total: 15 perguntas (P1: 4, P2: 3, P3: 3, P4: 3, P5: 2). Resposta booleana (Sim/Não).

## 2. Regra de ativação dos pilares

- Um pilar fica **ativo se pelo menos uma** das suas perguntas de qualificação for respondida **Sim** (`answer = true`).
- Pilar sem nenhum "Sim" fica inativo.
- A ativação é recalculada **imediatamente em cada gravação** das respostas (`POST /projects/{id}/qualification/answers`), não só na assinatura. Os flags `p1_active … p5_active` ficam no projeto.
- Só as perguntas dos pilares ativos entram na checklist e nas métricas do resumo.

## 3. Quem assina a qualificação

- Não existe autenticação nem papéis: a assinatura é um **nome livre** (texto) introduzido num modal "Assinar Qualificação" ("Insira o nome de quem assina esta qualificação").
- Guardado em `projects.qualification_signed_by` e `qualification_signed_at` (UTC).
- Pode ser reassinada após editar as respostas; "Continuar sem Assinar" é permitido.
- Há também assinatura por fase da checklist (`checklist_signatures`: projeto + fase, `signed_by`, `signed_at`).

## 4. Opções de resposta usadas na sessão (checklist)

Valores permitidos (constraint `ck_answer_enum`):

| Valor | Significado |
|---|---|
| `sim` | Sim |
| `nao` | Não |
| `nao_aplicavel` | N/A |
| `em_curso` | Em curso |

Pode também ficar sem resposta (`null`). Cada resposta tem ainda comentário opcional, `answered_by` e `answered_at`. Apenas `sim` conta para a taxa de conformidade.

## 5. Definição de "projeto"

Entidade `projects`, a unidade avaliada: um sistema/iniciativa TIC de uma instituição financeira sujeito a avaliação DORA (UE 2022/2554). Campos:

- `name`, `institution`, `responsible`, `created_at`
- `p1_active … p5_active` (pilares aplicáveis, resultantes da qualificação)
- `qualification_signed_by`, `qualification_signed_at`

Cada projeto tem as suas respostas de qualificação, respostas de checklist e assinaturas por fase.

## 6. Como o dashboard é construído

**Stack**: FastAPI + SQLAlchemy + SQLite (`db/dora.db`) no backend; React + TypeScript no frontend.

**Fluxo**
1. Criar projeto (`ProjectsPage`).
2. Qualificação (`QualificationPage`): 15 perguntas Sim/Não → ativa pilares → assinatura.
3. Checklist (`ChecklistPage`): perguntas filtradas pelos pilares ativos, agrupadas por fase; resposta sim/não/N/A/em curso + comentário; assinatura por fase.
4. Resumo (`SummaryPage`): conformidade global, por pilar e por fase (`sim / total` dos controlos relevantes).
5. Feedback (`FeedbackPage`): feedback por controlo (`control_feedback`).

**Fases**: Requisitos e Planeamento, Design e Arquitetura, Implementação, Testes, Deployment e Operações.

**Controlos por fase e pilar** (nº de perguntas na BD)

| Fase | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|
| Requisitos e Planeamento | 39 | 12 | 2 | 7 | 2 |
| Design e Arquitetura | 10 | – | – | – | – |
| Implementação | 12 | – | 8 | – | – |
| Testes | 7 | – | 11 | – | – |
| Deployment e Operações | 16 | 10 | 2 | – | – |

**Tabelas**: `projects`, `pillar_questions`, `pillar_answers`, `checklist_questions` (fase, pilar, artigo DORA, título, `control_description`, `question_text`), `checklist_answers`, `checklist_signatures`, `control_feedback`.

**Endpoints principais**: `/projects`, `/projects/{id}/qualification/{questions|answers|sign}`, `/projects/{id}/checklist`, `/projects/{id}/checklist/signatures`, `/projects/{id}/checklist/sign`, `/health`.
