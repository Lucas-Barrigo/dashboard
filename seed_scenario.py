"""
Cenário de teste: "Plataforma de Core Banking – Migração Cloud"
Cobre todos os templates T0–T5, sprint 1, incluindo os novos campos
dos artigos 7, 12, 14, 27 e 49.

Uso:
    python seed_scenario.py
    python seed_scenario.py --base http://localhost:8000  # porta diferente
    python seed_scenario.py --delete 3                    # apaga projeto id=3
"""

import sys
import argparse
import requests

parser = argparse.ArgumentParser()
parser.add_argument("--base", default="http://localhost:8000")
parser.add_argument("--delete", type=int, help="Apaga projeto com este ID e sai")
args = parser.parse_args()
BASE = args.base.rstrip("/")


def req(method, path, **kw):
    url = f"{BASE}{path}"
    r = getattr(requests, method)(url, **kw)
    if r.status_code >= 400:
        print(f"  ERRO {r.status_code} {method.upper()} {path}: {r.text[:200]}")
        sys.exit(1)
    return r.json() if r.content else None


# ── Delete mode ────────────────────────────────────────────────────────────────
if args.delete:
    req("delete", f"/projects/{args.delete}")
    print(f"Projeto {args.delete} eliminado.")
    sys.exit(0)


print("=" * 60)
print("Criando cenário: Plataforma de Core Banking – Migração Cloud")
print("=" * 60)

# ── 1. Projeto ─────────────────────────────────────────────────────────────────
print("\n[1/7] Projeto...")
proj = req("post", "/projects/", json={
    "name": "Core Banking – Migração Cloud",
    "institution": "Banco Atlântico S.A.",
    "responsible": "Ana Ferreira",
    "sprint_duration_days": 14,
    "criticality": "CRITICAL",
})
pid = proj["id"]
print(f"      → id={pid}")

# ── 2. T0 – Activação de pilares (todos activos) ───────────────────────────────
print("\n[2/7] T0 – Activação de pilares...")
req("post", f"/projects/{pid}/t0/")
answers = [
    {"question_key": "P1_Q1", "answer": True},
    {"question_key": "P1_Q2", "answer": True},
    {"question_key": "P1_Q3", "answer": True},
    {"question_key": "P1_Q4", "answer": True},
    {"question_key": "P2_Q1", "answer": True},
    {"question_key": "P2_Q2", "answer": True},
    {"question_key": "P2_Q3", "answer": True},
    {"question_key": "P3_Q1", "answer": True},
    {"question_key": "P3_Q2", "answer": True},
    {"question_key": "P3_Q3", "answer": True},
    {"question_key": "P4_Q1", "answer": True},
    {"question_key": "P4_Q2", "answer": True},
    {"question_key": "P4_Q3", "answer": True},
    {"question_key": "P5_Q1", "answer": True},
    {"question_key": "P5_Q2", "answer": True},
]
req("post", f"/projects/{pid}/t0/answers", json={"answers": answers, "filled_by": "Ana Ferreira"})
req("post", f"/projects/{pid}/t0/approve", json={"approved_by": "Carlos Mendes (CRO)"})
print("      → Todos os pilares P1–P5 activos")

# ── 3. T1 – Risco ICT (sprint 1) ──────────────────────────────────────────────
print("\n[3/7] T1 sprint 1...")
req("post", f"/projects/{pid}/t1/", params={"sprint_number": 1})

req("put", f"/projects/{pid}/t1/1/data", json={
    "incident_response_plan_status": "ACTIVE",
    "dora_impact_verified": True,
    "notes": "Migração para cloud AWS – avaliar impacto nos SLAs de disponibilidade.",
})

stories = [
    {"story_ref": "US-001", "description": "Migrar módulo de autenticação para AWS Cognito",
     "affects_critical_system": True, "introduces_ict_risk": True,
     "production_change": True, "new_third_party": True,
     "criteria_confidentiality": "Tokens JWT cifrados com RS256",
     "criteria_integrity": "Assinatura verificada em cada pedido",
     "criteria_availability": "SLA 99.95% mensal"},
    {"story_ref": "US-002", "description": "Implementar circuit breakers no serviço de pagamentos",
     "affects_critical_system": True, "introduces_ict_risk": False,
     "production_change": True, "new_third_party": False,
     "criteria_confidentiality": None,
     "criteria_integrity": "Fallback sem corrupção de estado",
     "criteria_availability": "Timeout máximo 500ms"},
    {"story_ref": "US-003", "description": "Integrar fornecedor de KYC externo (VerifyID)",
     "affects_critical_system": False, "introduces_ict_risk": True,
     "production_change": False, "new_third_party": True,
     "criteria_confidentiality": "Dados pessoais encriptados em trânsito e repouso",
     "criteria_integrity": "Hash de documentos verificado",
     "criteria_availability": None},
]
for s in stories:
    req("post", f"/projects/{pid}/t1/1/stories", json=s)
print(f"      → {len(stories)} user stories")

risks = [
    {"risk_ref": "R-001", "description": "Dependência crítica de fornecedor cloud único (AWS)",
     "probability": "MEDIUM", "impact": "HIGH", "pillar": "P4",
     "mitigation": "Multi-region deployment + exit plan documentado", "status": "OPEN"},
    {"risk_ref": "R-002", "description": "Falha de autenticação durante janela de migração",
     "probability": "LOW", "impact": "HIGH", "pillar": "P1",
     "mitigation": "Blue-green deployment com rollback automático", "status": "MITIGATED"},
    {"risk_ref": "R-003", "description": "Incidente de pagamento não notificado em 4h",
     "probability": "LOW", "impact": "HIGH", "pillar": "P2",
     "mitigation": "Alerta automático PagerDuty integrado com SIEM", "status": "OPEN"},
    {"risk_ref": "R-004", "description": "TLPT não realizado no prazo de 3 anos",
     "probability": "MEDIUM", "impact": "MEDIUM", "pillar": "P3",
     "mitigation": "Agendado para Q3 2026 com testador certificado CBEST", "status": "OPEN"},
]
for r in risks:
    req("post", f"/projects/{pid}/t1/1/risks", json=r)
print(f"      → {len(risks)} riscos")

suppliers = [
    {"supplier_name": "Amazon Web Services (AWS)", "service_description": "Cloud infrastructure (EC2, RDS, S3)",
     "contract_status": "ACTIVE", "critical_system_access": True},
    {"supplier_name": "VerifyID Lda.", "service_description": "Serviço KYC e validação de identidade",
     "contract_status": "PENDING", "critical_system_access": False},
    {"supplier_name": "Swift", "service_description": "Rede de mensagens financeiras",
     "contract_status": "ACTIVE", "critical_system_access": True},
]
for s in suppliers:
    req("post", f"/projects/{pid}/t1/1/suppliers", json=s)
print(f"      → {len(suppliers)} fornecedores")

req("post", f"/projects/{pid}/t1/1/approve", json={"approved_by": "Ana Ferreira"})

# ── 4. T2 – Arquitetura & Ameaças (sprint 1) ─────────────────────────────────
print("\n[4/7] T2 sprint 1...")
req("post", f"/projects/{pid}/t2/", params={"sprint_number": 1})

req("put", f"/projects/{pid}/t2/1/data", json={
    "zero_trust_mutual_auth": True,
    "zero_trust_segmentation": True,
    "zero_trust_least_privilege": True,
    "circuit_breakers": True,
    "failover_configured": True,
    "drp_documented": True,
    "redundancy_configured": True,
    "backup_strategy_defined": True,
    "notes": "Arquitectura Zero Trust implementada com mTLS entre microserviços.",
})

threats = [
    {"threat_ref": "T-001", "stride_category": "Spoofing",
     "description": "Impersonação de serviço interno via token JWT comprometido",
     "affected_asset": "API Gateway", "risk_level": "HIGH",
     "mitigation": "mTLS + rotação automática de chaves a cada 24h"},
    {"threat_ref": "T-002", "stride_category": "Tampering",
     "description": "Adulteração de mensagens SWIFT em trânsito",
     "affected_asset": "SWIFT Connector", "risk_level": "CRITICAL",
     "mitigation": "Assinatura digital HMAC-SHA256 + audit trail imutável"},
    {"threat_ref": "T-003", "stride_category": "Information Disclosure",
     "description": "Exposição de dados de clientes via misconfiguration S3",
     "affected_asset": "AWS S3 Buckets", "risk_level": "HIGH",
     "mitigation": "Bucket policies rígidas + CloudTrail habilitado"},
    {"threat_ref": "T-004", "stride_category": "Denial of Service",
     "description": "Ataque DDoS sobre API de pagamentos durante pico de tráfego",
     "affected_asset": "Payments API", "risk_level": "MEDIUM",
     "mitigation": "AWS Shield Advanced + rate limiting por IP/cliente"},
]
for t in threats:
    req("post", f"/projects/{pid}/t2/1/threats", json=t)
print(f"      → {len(threats)} ameaças STRIDE")

adrs = [
    {"adr_ref": "ADR-001", "decision": "Adoptar AWS Cognito como Identity Provider",
     "context": "Substituição do IdP legado on-premises com limitações de escalabilidade.",
     "alternatives": "Azure AD B2C, Auth0, Keycloak self-hosted",
     "security_justification": "Cognito suporta MFA, FIDO2 e conformidade SOC2 Type II.",
     "dora_implications": "Cria dependência crítica de terceiro. Mitigado com SAML fallback."},
    {"adr_ref": "ADR-002", "decision": "Implementar padrão Saga para transações distribuídas",
     "context": "Pagamentos envolvem múltiplos microserviços sem transação ACID global.",
     "alternatives": "2PC (Two-Phase Commit), Event Sourcing puro",
     "security_justification": "Saga com compensating transactions garante consistência sem locks.",
     "dora_implications": "Audit trail de cada passo da saga é evidência de resiliência operacional."},
]
for a in adrs:
    req("post", f"/projects/{pid}/t2/1/adrs", json=a)
for a_resp in req("get", f"/projects/{pid}/t2/1/adrs"):
    req("post", f"/projects/{pid}/t2/1/adrs/{a_resp['id']}/approve",
        json={"approved_by": "Pedro Santos (Risk Manager)", "approved_at": "2026-05-01T10:00:00"})
print(f"      → {len(adrs)} ADRs (aprovados)")

slas = [
    {"supplier_name": "Amazon Web Services", "availability_sla": "99.99% mensal por região",
     "incident_notification_clause": True, "audit_rights": True, "sla_status": "MET"},
    {"supplier_name": "VerifyID Lda.", "availability_sla": "99.9% mensal",
     "incident_notification_clause": True, "audit_rights": False, "sla_status": "AT_RISK"},
]
for s in slas:
    req("post", f"/projects/{pid}/t2/1/supplier-slas", json=s)
print(f"      → {len(slas)} SLAs de fornecedores")

req("post", f"/projects/{pid}/t2/1/approve", json={"approved_by": "Ana Ferreira"})

# ── 5. T3 – Pipeline DevSecOps (sprint 1) ─────────────────────────────────────
print("\n[5/7] T3 sprint 1...")
req("post", f"/projects/{pid}/t3/", params={"sprint_number": 1})

req("put", f"/projects/{pid}/t3/1/data", json={
    "owasp_guidelines_followed": True,
    "code_review_completed": True,
    "secrets_management_active": True,
    "input_validation_active": True,
    "auth_mechanisms_documented": True,
    "structured_logging_active": True,
    "audit_trail_auto_generated": True,
    "log_retention_7yr": True,
    "tamper_protection_active": True,
    "dependency_inventory_updated": True,
    "supplier_access_monitored": True,
    # Novos campos Art. 7
    "systems_capacity_assessed": True,
    "patches_applied_or_planned": True,
    "notes": "Pipeline CI/CD no GitHub Actions com gates de qualidade obrigatórios.",
})

scans = [
    {"scan_type": "SAST", "pipeline_stage": "BUILD", "environment": "DEV",
     "tool_used": "SonarQube", "scan_date": "2026-05-02",
     "result": "PASS", "critical_vulns": 0, "report_ref": "SAST-2026-S1-001"},
    {"scan_type": "SCA", "pipeline_stage": "BUILD", "environment": "DEV",
     "tool_used": "Snyk", "scan_date": "2026-05-02",
     "result": "PASS", "critical_vulns": 0, "report_ref": "SCA-2026-S1-001"},
    {"scan_type": "IAC", "pipeline_stage": "TEST", "environment": "STAGING",
     "tool_used": "Checkov", "scan_date": "2026-05-03",
     "result": "PASS", "critical_vulns": 0, "report_ref": "IAC-2026-S1-001"},
    {"scan_type": "DAST", "pipeline_stage": "DEPLOY", "environment": "STAGING",
     "tool_used": "OWASP ZAP", "scan_date": "2026-05-04",
     "result": "PARTIAL", "critical_vulns": 0, "report_ref": "DAST-2026-S1-001"},
]
for s in scans:
    req("post", f"/projects/{pid}/t3/1/scans", json=s)
print(f"      → {len(scans)} pipeline scans")

deps = [
    {"package_name": "spring-boot", "version": "3.2.5", "cve_id": None, "cvss_score": None, "status": "OK"},
    {"package_name": "log4j-core", "version": "2.23.1", "cve_id": None, "cvss_score": None, "status": "OK"},
    {"package_name": "jackson-databind", "version": "2.17.0", "cve_id": None, "cvss_score": None, "status": "OK"},
    {"package_name": "commons-text", "version": "1.10.0", "cve_id": "CVE-2022-42889", "cvss_score": 9.8, "status": "PATCHED"},
]
for d in deps:
    req("post", f"/projects/{pid}/t3/1/dependencies", json=d)
print(f"      → {len(deps)} dependências (1 CVE corrigida)")

req("post", f"/projects/{pid}/t3/1/approve", json={"approved_by": "Ana Ferreira"})

# ── 6. T4 – Testes de Resiliência (sprint 1) ──────────────────────────────────
print("\n[6/7] T4 sprint 1...")
req("post", f"/projects/{pid}/t4/", params={"sprint_number": 1})

req("put", f"/projects/{pid}/t4/1/data", json={
    "tlpt_applicable": True,
    "tlpt_completed_or_scheduled": True,
    "tlpt_date": "2026-09-15",
    # Novos campos Art. 27
    "tlpt_tester_certified": True,
    "tlpt_tester_insured": True,
    "audit_trail_integrity_verified": True,
    "incident_response_tested": True,
    "risk_assessments_validated": True,
    "notes": "TLPT agendado para Q3 2026. Testador CBEST certificado contratado (NCC Group).",
})

sec_tests = [
    {"test_ref": "ST-001", "threat_ref": "T-001",
     "description": "Teste de impersonação via JWT adulterado",
     "result": "PASS", "evidence_ref": "EV-ST-001"},
    {"test_ref": "ST-002", "threat_ref": "T-002",
     "description": "Validação de integridade de mensagens SWIFT com hash corrompido",
     "result": "PASS", "evidence_ref": "EV-ST-002"},
    {"test_ref": "ST-003", "threat_ref": "T-004",
     "description": "Teste de carga e rate limiting sob ataque DDoS simulado",
     "result": "PASS", "evidence_ref": "EV-ST-003"},
]
for s in sec_tests:
    req("post", f"/projects/{pid}/t4/1/security-tests", json=s)
print(f"      → {len(sec_tests)} testes funcionais de segurança")

pen_tests = [
    {"test_date": "2026-04-28", "responsible_entity": "NCC Group",
     "scope": "APIs de pagamento e módulo de autenticação",
     "critical_vulns_found": 1, "critical_vulns_remediated": 1,
     "formal_report_ref": "PT-2026-NCC-001", "status": "COMPLETE"},
]
for p in pen_tests:
    req("post", f"/projects/{pid}/t4/1/pen-tests", json=p)
print(f"      → {len(pen_tests)} pen tests")

res_tests = [
    {"test_type": "Failover regional AWS", "test_date": "2026-04-30",
     "rto_target": "4", "rto_achieved": "2.5", "result": "PASS",
     "notes": "Failover eu-west-1 → eu-central-1 em 2h30. Abaixo do RTO contratual."},
    {"test_type": "DR – Recovery Point", "test_date": "2026-04-30",
     "rto_target": "1", "rto_achieved": "0.75", "result": "PASS",
     "notes": "RPO atingido com margem. Backups AWS RDS testados com sucesso."},
]
for r in res_tests:
    req("post", f"/projects/{pid}/t4/1/resilience-tests", json=r)
print(f"      → {len(res_tests)} testes de resiliência")

sims = [
    {"supplier_name": "Amazon Web Services",
     "scenario_description": "Simulação de indisponibilidade da região eu-west-1 por 6h",
     "contingency_activated": True, "result": "PASS"},
]
for s in sims:
    req("post", f"/projects/{pid}/t4/1/supplier-sims", json=s)
print(f"      → {len(sims)} simulações de fornecedor")

# Novo: exercícios cross-sector Art. 49
exercises = [
    {"exercise_name": "CyberEurope 2026 – ENISA",
     "exercise_date": "2026-04-10",
     "organized_by": "ENISA / Banco de Portugal",
     "participation_type": "PARTICIPANT",
     "scenario_type": "Ciberataque sistémico ao setor financeiro europeu",
     "outcome": "Protocolos de comunicação de crise validados. Identificada necessidade de atualizar contactos CSIRT."},
    {"exercise_name": "Exercício Nacional Ciber 2026",
     "exercise_date": "2026-03-18",
     "organized_by": "CNCS – Centro Nacional de Cibersegurança",
     "participation_type": "OBSERVER",
     "scenario_type": "Ransomware em infraestrutura crítica",
     "outcome": "Observação de boas práticas. Plano de resposta a incidentes revisto em conformidade."},
]
for e in exercises:
    req("post", f"/projects/{pid}/t4/1/cross-sector", json=e)
print(f"      → {len(exercises)} exercícios cross-sector (Art. 49)")

req("post", f"/projects/{pid}/t4/1/approve", json={"approved_by": "Ana Ferreira"})

# ── 7. T5 – Incidentes & Partilha (sprint 1) ──────────────────────────────────
print("\n[7/7] T5 sprint 1...")
req("post", f"/projects/{pid}/t5/", params={"sprint_number": 1})

req("put", f"/projects/{pid}/t5/1/data", json={
    "pre_deploy_security_validated": True,
    "system_hardening_completed": True,
    "secrets_rotated": True,
    "post_deploy_scan_done": True,
    "rollback_plan_documented": True,
    "siem_active": True,
    "infra_monitoring_rules_defined": True,
    "threat_intelligence_feeds_active": True,
    "continuous_vuln_assessment_active": True,
    "incident_response_plan_active": True,
    "notification_4h_documented": True,
    "notification_4h_tested": True,
    "incident_classification_defined": True,
    "authority_contacts_identified": True,
    "post_mortem_process_defined": True,
    # Novos campos Art. 14
    "crisis_comms_plan_tested": True,
    # Novos campos Art. 7 + 12
    "systems_patches_current": True,
    "backup_restore_tested": True,
    "backup_storage_segregated": True,
    "notes": "Deploy em blue-green. SIEM Splunk com regras SIGMA actualizadas.",
})
print("      → Checklist completo (Art. 7/12/14 incluídos)")

incidents = [
    {"incident_ref": "INC-001",
     "classification": "MINOR",
     "detected_at": "2026-04-22T09:15:00",
     "notified_at": "2026-04-22T10:45:00",
     "notification_within_4h": True,
     "authority_notified": "true",
     "post_mortem_completed": True,
     "status": "CLOSED"},
]
for i in incidents:
    req("post", f"/projects/{pid}/t5/1/incidents", json=i)
print(f"      → {len(incidents)} incidente (notificado em 4h)")

evals = [
    {"supplier_name": "Amazon Web Services",
     "last_review_date": "2026-04-15",
     "sla_met": True, "incidents_count": 0,
     "evaluation_status": "COMPLIANT"},
    {"supplier_name": "VerifyID Lda.",
     "last_review_date": "2026-04-20",
     "sla_met": False, "incidents_count": 2,
     "evaluation_status": "AT_RISK"},
]
for e in evals:
    req("post", f"/projects/{pid}/t5/1/supplier-evaluations", json=e)
print(f"      → {len(evals)} avaliações de fornecedores")

agreements = [
    {"agreement_name": "ISAC Financeiro PT – Acordo de Partilha",
     "ioc_sharing_active": True,
     "threat_intel_incorporated": True,
     "authority_reporting_active": True},
    {"agreement_name": "FS-ISAC Global Intelligence Sharing",
     "ioc_sharing_active": True,
     "threat_intel_incorporated": True,
     "authority_reporting_active": False},
]
for a in agreements:
    req("post", f"/projects/{pid}/t5/1/sharing-agreements", json=a)
print(f"      → {len(agreements)} acordos de partilha (P5)")

req("post", f"/projects/{pid}/t5/1/approve", json={"approved_by": "Ana Ferreira"})

# ── Resumo ─────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print(f"Cenário criado com sucesso!  Projeto id={pid}")
print(f"  Nome:         Core Banking – Migração Cloud")
print(f"  Instituição:  Banco Atlântico S.A.")
print(f"  Pilares:      P1 P2 P3 P4 P5 (todos activos)")
print(f"  Sprints:      T1/T2/T3/T4/T5 sprint 1 (COMPLETE)")
print(f"  Novos campos: Art.7 ✓  Art.12 ✓  Art.14 ✓  Art.27 ✓  Art.49 ✓")
print(f"\nAbre em: http://localhost:5173/projects/{pid}")
print(f"\nPara apagar: python seed_scenario.py --delete {pid}")
print("=" * 60)
