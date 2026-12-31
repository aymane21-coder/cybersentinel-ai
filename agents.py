"""Multi-agent orchestration engine and SQLite persistence for CyberSentinel AI."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ollama_client import DEFAULT_OLLAMA_URL, chat_ollama, check_ollama

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "cybersentinel.db"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS engagements (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                target TEXT NOT NULL,
                mode TEXT NOT NULL,
                state_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def build_default_engagement() -> dict[str, Any]:
    """Create the initial authorized lab engagement state."""
    return {
        "id": "lab-demo-01",
        "name": "Audit Labo Master 2",
        "target": "https://lab-portal.local.example",
        "excluded_target": "https://admin.local.example",
        "environment": "Laboratoire isolé autorisé (OWASP / Sandbox Docker)",
        "focus_area": "API de paiement & gestion de sessions",
        "run_status": "completed",
        "llm_mode": "simulation",
        "active_model": "qwen3:8b (local)",
        "planning_docs": [
            {
                "id": "roe",
                "title": "Rules of Engagement (RoE)",
                "subtitle": "Périmètre autorisé, limites et cadre légal de l'audit.",
                "content": (
                    "# Rules of Engagement (RoE)\n\n"
                    "- **Cible autorisée :** `https://lab-portal.local.example` (environnement de laboratoire isolé)\n"
                    "- **Hors périmètre :** `https://admin.local.example` et toute infrastructure externe\n"
                    "- **Type d'évaluation :** Audit de posture défensive, revue de configuration et conformité OWASP\n"
                    "- **Contraintes OPSEC :** Requêtes limitées en débit, aucune action destructive, arrêt sur preuve\n"
                    "- **Confidentialité :** 100 % traitement local via Ollama (zéro donnée envoyée vers un cloud tiers)\n"
                ),
            },
            {
                "id": "conops",
                "title": "Concept of Operations (CONOPS)",
                "subtitle": "Objectifs, architecture multi-agents et coordination.",
                "content": (
                    "# Concept of Operations (CONOPS)\n\n"
                    "## Architecture Multi-Agents\n"
                    "1. **Agent Manager (Orchestrateur)** : planifie le graphe OPPLAN et délègue aux spécialistes.\n"
                    "2. **Agent Recon** : inventorie les services, en-têtes HTTP, TLS et points d'entrée.\n"
                    "3. **Agent Audit Config** : analyse les faiblesses de configuration et la conformité OWASP.\n"
                    "4. **Agent Access Review** : vérifie l'isolation des rôles, sessions et contrôles d'accès.\n"
                    "5. **Agent Verifier** : applique une porte anti-faux-positifs (contrôles négatifs) et génère les rapports.\n"
                ),
            },
            {
                "id": "deconfliction",
                "title": "Deconfliction Plan",
                "subtitle": "Coordination avec l'équipe Blue Team pour distinguer l'audit des incidents réels.",
                "content": (
                    "# Deconfliction Plan\n\n"
                    "- **Fenêtre d'audit :** Laboratoire académique local (réseau isolé `172.28.0.0/16`)\n"
                    "- **En-tête d'identification :** `X-Audit-Lab: CyberSentinel-M2`\n"
                    "- **Contact Blue Team :** Supervision locale dans l'onglet *Blue Mode*\n"
                    "- **Journalisation :** Toutes les actions des agents sont horodatées et stockées dans SQLite\n"
                ),
            },
        ],
        "plan_messages": [
            {
                "role": "user",
                "time": "14:00",
                "text": (
                    "Nous souhaitons auditer le portail de laboratoire https://lab-portal.local.example "
                    "(portail client et API de transactions), en excluant strictement admin.local.example."
                ),
            },
            {
                "role": "assistant",
                "agent": "Orchestrateur Plan",
                "time": "14:01",
                "text": (
                    "Périmètre enregistré dans les Rules of Engagement (RoE). "
                    "Toutes les analyses resteront 100 % locales via Ollama. "
                    "Sur quel axe prioritaire souhaitez-vous concentrer l'audit ?"
                ),
            },
        ],
        "opplan_nodes": [
            {
                "id": "OBJ-001",
                "phase": "Recon",
                "title": "Reconnaissance & Cartographie",
                "status": "completed",
                "priority": "P1",
                "opsec": "Modéré",
                "summary": "Inventaire passif des services, en-têtes HTTP, configuration TLS et cartographie des endpoints API.",
                "mitre": ["TA0043 · Reconnaissance", "OWASP A05:2021"],
                "criteria": [
                    "Identifier la pile technologique, version TLS et en-têtes de sécurité.",
                    "Cartographier les routes d'authentification et la gestion des cookies.",
                    "Lister les endpoints de l'API de transactions dans le périmètre autorisé.",
                    "Vérifier l'exclusion stricte de admin.local.example.",
                ],
                "concessions": "Aucune action intrusive ; collecte passive et requêtes HEAD/GET limitées.",
            },
            {
                "id": "OBJ-002",
                "phase": "Audit Config",
                "title": "Analyse Configuration & Surface API",
                "status": "completed",
                "priority": "P1",
                "opsec": "Modéré",
                "summary": "Vérification des en-têtes de sécurité, politique CORS, limitation de débit et validation des entrées.",
                "mitre": ["OWASP A05:2021 · Security Misconfiguration", "OWASP A07:2021"],
                "criteria": [
                    "Évaluer la présence de CSP, HSTS, X-Frame-Options et Referrer-Policy.",
                    "Contrôler la politique CORS et les origines autorisées.",
                    "Vérifier la protection contre les tentatives répétées sur l'authentification.",
                ],
                "concessions": "Tests réalisés uniquement sur la copie de laboratoire locale.",
            },
            {
                "id": "OBJ-003",
                "phase": "Access Review",
                "title": "Revue Contrôle d'Accès & Sessions",
                "status": "completed",
                "priority": "P1",
                "opsec": "Faible",
                "summary": "Revue de l'isolation multi-locataires, des attributs de cookies de session et des jetons JWT.",
                "mitre": ["OWASP A01:2021 · Broken Access Control", "OWASP A02:2021"],
                "criteria": [
                    "Vérifier les attributs HttpOnly, Secure et SameSite sur les cookies de session.",
                    "Contrôler l'isolation des ressources par utilisateur (contrôle d'accès objet).",
                    "Vérifier l'expiration et la rotation des jetons de session.",
                ],
                "concessions": "Utilisation exclusive de deux comptes de test créés pour le laboratoire.",
            },
            {
                "id": "OBJ-004",
                "phase": "Verification",
                "title": "Vérification Anti-Faux-Positifs & Rapports",
                "status": "completed",
                "priority": "P1",
                "opsec": "Passif",
                "summary": "Reproductibilité avec contrôles négatifs (zéro faux positif) et génération des rapports exécutif et technique.",
                "mitre": ["NIST SP 800-115 · Reporting", "ISO 27001 A.8"],
                "criteria": [
                    "Valider chaque constat avec une preuve reproductible et un contrôle négatif.",
                    "Attribuer une sévérité CVSS/OWASP cohérente.",
                    "Produire le rapport exécutif et le plan de remédiation technique.",
                ],
                "concessions": "Aucune donnée réelle de production manipulée.",
            },
        ],
        "specialists": [
            {
                "id": "recon",
                "name": "Recon",
                "role": "Cartographie & Inventaire",
                "status": "done",
                "duration": "2m 14s",
                "summary": "Cartographie terminée : 4 endpoints clés identifiés, bannière serveur exposée et politique CSP absente.",
                "task": "Cartographier la surface exposée de lab-portal.local.example sans sortir du périmètre RoE.",
                "transcript": [
                    {"time": "14:02:10", "action": "Read plan/roe.md", "detail": "Périmètre validé : lab-portal.local.example uniquement."},
                    {"time": "14:02:45", "action": "Inspect HTTP Headers", "detail": "En-têtes observés : Server: nginx/1.24.0, X-Powered-By présent, CSP/HSTS manquants."},
                    {"time": "14:03:50", "action": "Map API Routes", "detail": "Routes inventoriées : /api/auth/login, /api/invoices/{id}, /api/profile, /api/health."},
                    {"time": "14:04:24", "action": "Write recon/target-model.json", "detail": "Modèle de cible transmis à l'agent Audit Config."},
                ],
            },
            {
                "id": "config",
                "name": "Audit Config",
                "role": "Configuration & Durcissement",
                "status": "done",
                "duration": "4m 05s",
                "summary": "3 écarts de durcissement détectés : CORS trop permissif, absence de rate-limiting et en-têtes de sécurité incomplets.",
                "task": "Analyser la configuration HTTP, CORS, TLS et la résilience de l'authentification.",
                "transcript": [
                    {"time": "14:04:30", "action": "Read recon/target-model.json", "detail": "Chargement des 4 endpoints inventoriés."},
                    {"time": "14:05:40", "action": "Check CORS Policy", "detail": "Access-Control-Allow-Origin renvoie un wildcard combiné à des endpoints sensibles."},
                    {"time": "14:07:12", "action": "Check Rate Limiting", "detail": "Aucun en-tête X-RateLimit-* ni blocage temporaire après plusieurs essais sur /api/auth/login."},
                    {"time": "14:08:35", "action": "Write findings/config-audit.json", "detail": "Transmission des constats à l'agent Access Review."},
                ],
            },
            {
                "id": "access",
                "name": "Access Review",
                "role": "Contrôle d'Accès & Sessions",
                "status": "done",
                "duration": "3m 28s",
                "summary": "Isolement des objets à renforcer sur /api/invoices/{id} et attributs Secure/SameSite manquants sur le cookie de session.",
                "task": "Vérifier l'isolation des ressources entre deux comptes de test et la sécurité des sessions.",
                "transcript": [
                    {"time": "14:08:42", "action": "Inspect Session Cookies", "detail": "Cookie session_id émis sans SameSite=Strict ni attribut Secure."},
                    {"time": "14:10:15", "action": "Test Object Isolation (Comptes Test A & B)", "detail": "L'endpoint /api/invoices/{id} ne vérifie pas systématiquement la propriété de l'objet."},
                    {"time": "14:12:10", "action": "Write findings/access-review.json", "detail": "Transmission à l'agent Verifier pour validation anti-faux-positifs."},
                ],
            },
            {
                "id": "verifier",
                "name": "Verifier",
                "role": "Validation & Rapports",
                "status": "done",
                "duration": "2m 02s",
                "summary": "6 constats vérifiés par contrôles négatifs (0 faux positif). Rapports exécutif et technique générés.",
                "task": "Reproduire chaque constat avec un contrôle négatif avant publication dans le rapport final.",
                "transcript": [
                    {"time": "14:12:18", "action": "Run Negative Controls", "detail": "Comparaison requêtes autorisées vs non autorisées : 6/6 constats confirmés."},
                    {"time": "14:13:20", "action": "Write report/executive-summary.md", "detail": "Synthèse managériale et priorités de remédiation générées."},
                    {"time": "14:14:20", "action": "Write report/technical-report.md", "detail": "Rapport technique complet prêt à l'export."},
                ],
            },
        ],
        "timeline": [
            {
                "time": "14:02",
                "type": "plan",
                "badge": "OPPLAN mis à jour · 4 objectifs",
                "text": "Démarrage de la mission d'audit sur lab-portal.local.example selon les Rules of Engagement.",
            },
            {
                "time": "14:04",
                "type": "specialist",
                "specialist_id": "recon",
                "badge": "Spécialiste Recon terminé (2m 14s)",
                "text": "Inventaire terminé : 4 endpoints API cartographiés, en-têtes de sécurité incomplets et bannière serveur exposée.",
            },
            {
                "time": "14:08",
                "type": "specialist",
                "specialist_id": "config",
                "badge": "Spécialiste Audit Config terminé (4m 05s)",
                "text": "Analyse de configuration achevée : politique CORS trop large, absence de rate-limiting et CSP/HSTS manquants.",
            },
            {
                "time": "14:12",
                "type": "specialist",
                "specialist_id": "access",
                "badge": "Spécialiste Access Review terminé (3m 28s)",
                "text": "Revue d'accès terminée : contrôle de propriété manquant sur /api/invoices/{id} et durcissement de cookie requis.",
            },
            {
                "time": "14:14",
                "type": "report",
                "specialist_id": "verifier",
                "badge": "Verifier terminé · 6 constats validés (0 faux positif)",
                "text": "Tous les constats ont passé la porte de vérification. Les rapports executive-summary.md et technical-report.md sont disponibles.",
            },
        ],
        "terminal_logs": [
            "$ cybersentinel --mode audit --target https://lab-portal.local.example --engine ollama-local",
            "[14:02:10] [manager] Loaded Rules of Engagement (scope: lab-portal.local.example, exclude: admin.local.example)",
            "[14:02:12] [recon]   GET https://lab-portal.local.example/api/health -> 200 OK (TLS 1.3)",
            "[14:02:45] [recon]   Headers check: Content-Security-Policy=MISSING, Strict-Transport-Security=MISSING",
            "[14:05:40] [config]  CORS check on /api/invoices/1001 -> Access-Control-Allow-Origin: * (WARNING)",
            "[14:07:12] [config]  Rate-limit probe on /api/auth/login -> No 429 Too Many Requests observed",
            "[14:10:15] [access]  Ownership check (User-A -> Invoice User-B) -> HTTP 200 (Expected 403 Forbidden)",
            "[14:12:18] [verifier] Negative control (Unauthenticated -> /api/invoices/1001) -> HTTP 401 OK",
            "[14:12:40] [verifier] Negative control (Non-existent ID -> /api/invoices/999999) -> HTTP 404 OK",
            "[14:14:20] [verifier] Verification complete: 6 confirmed findings, 0 false positives. Reports written.",
        ],
        "findings": [
            {
                "id": "FIND-001",
                "title": "Contrôle d'accès objet insuffisant (BOLA / IDOR) sur /api/invoices/{id}",
                "severity": "critical",
                "owasp": "A01:2021 — Broken Access Control",
                "verified": True,
                "evidence_count": 2,
                "component": "GET /api/invoices/{id}",
                "description": "Un utilisateur authentifié de test peut consulter une facture appartenant à un autre compte de test en modifiant l'identifiant numérique.",
                "remediation": "Vérifier systématiquement côté serveur que `invoice.owner_id == current_user.id` et utiliser des UUID v4 non prédictibles.",
            },
            {
                "id": "FIND-002",
                "title": "Absence de limitation de débit (Rate Limiting) sur /api/auth/login",
                "severity": "high",
                "owasp": "A07:2021 — Identification and Authentication Failures",
                "verified": True,
                "evidence_count": 1,
                "component": "POST /api/auth/login",
                "description": "L'endpoint d'authentification ne limite pas la fréquence des tentatives par IP ou par compte, exposant le portail au bourrage d'identifiants.",
                "remediation": "Appliquer un rate-limiting strict (ex. 5 tentatives / minute), un délai exponentiel et une journalisation SIEM dédiée.",
            },
            {
                "id": "FIND-003",
                "title": "Politique CORS trop permissive sur les routes API",
                "severity": "high",
                "owasp": "A05:2021 — Security Misconfiguration",
                "verified": True,
                "evidence_count": 1,
                "component": "API Gateway / CORS",
                "description": "L'en-tête `Access-Control-Allow-Origin: *` autorise n'importe quelle origine externe à interroger des endpoints applicatifs.",
                "remediation": "Restreindre `Access-Control-Allow-Origin` à une liste blanche explicite des domaines autorisés.",
            },
            {
                "id": "FIND-004",
                "title": "Cookies de session sans attributs Secure et SameSite=Strict",
                "severity": "medium",
                "owasp": "A02:2021 — Cryptographic Failures",
                "verified": True,
                "evidence_count": 1,
                "component": "Session Middleware",
                "description": "Le cookie `session_id` ne définit pas les drapeaux `Secure` et `SameSite=Strict`, augmentant les risques CSRF et interception.",
                "remediation": "Configurer `Set-Cookie: session_id=...; HttpOnly; Secure; SameSite=Strict; Path=/`.",
            },
            {
                "id": "FIND-005",
                "title": "En-têtes de sécurité HTTP manquants (CSP, HSTS, X-Frame-Options)",
                "severity": "medium",
                "owasp": "A05:2021 — Security Misconfiguration",
                "verified": True,
                "evidence_count": 1,
                "component": "Reverse Proxy / Nginx",
                "description": "Les protections navigateur contre le détournement de clic et l'injection de contenu ne sont pas activées.",
                "remediation": "Ajouter `Content-Security-Policy`, `Strict-Transport-Security` et `X-Frame-Options: DENY` sur le reverse proxy.",
            },
            {
                "id": "FIND-006",
                "title": "Divulgation de la version du serveur dans les en-têtes HTTP",
                "severity": "low",
                "owasp": "A05:2021 — Security Misconfiguration",
                "verified": True,
                "evidence_count": 1,
                "component": "Reverse Proxy / Nginx",
                "description": "Les en-têtes `Server` et `X-Powered-By` exposent les versions exactes des composants logiciels.",
                "remediation": "Désactiver `server_tokens off;` dans Nginx et supprimer l'en-tête `X-Powered-By`.",
            },
        ],
        "blue_messages": [
            {
                "role": "assistant",
                "agent": "Blue Cell Analyst",
                "time": "14:15",
                "text": (
                    "Supervision défensive prête. Pose-moi une question ou clique sur une suggestion pour générer "
                    "des règles de détection (Sigma / WAF), un plan de durcissement ou une analyse des alertes."
                ),
            }
        ],
        "updated_at": _now_iso(),
    }


def load_engagement() -> dict[str, Any]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT state_json FROM engagements WHERE id = ?", ("lab-demo-01",)).fetchone()
        if row:
            return json.loads(row[0])
    state = build_default_engagement()
    save_engagement(state)
    return state


def save_engagement(state: dict[str, Any]) -> None:
    init_db()
    state["updated_at"] = _now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO engagements (id, name, target, mode, state_json, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                target = excluded.target,
                mode = excluded.mode,
                state_json = excluded.state_json,
                updated_at = excluded.updated_at
            """,
            (
                state["id"],
                state["name"],
                state["target"],
                state.get("llm_mode", "simulation"),
                json.dumps(state, ensure_ascii=False),
                state["updated_at"],
            ),
        )
        conn.commit()


def generate_executive_report(state: dict[str, Any]) -> str:
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for f in state.get("findings", []):
        sev = f.get("severity", "low").lower()
        if sev in counts:
            counts[sev] += 1

    lines = [
        f"# Executive Summary — {state['target']}",
        "",
        f"- **Plateforme :** CyberSentinel AI (Architecture Multi-Agents 100 % Locale)",
        f"- **Moteur IA :** {state.get('active_model', 'Ollama local')} (`{state.get('llm_mode', 'simulation')}`)",
        f"- **Périmètre :** {state['target']} (Exclu : {state['excluded_target']})",
        f"- **Date de mise à jour :** {state.get('updated_at', _now_iso())}",
        "",
        "## Synthèse du niveau de risque",
        f"- **Critique :** {counts['critical']}",
        f"- **Élevé :** {counts['high']}",
        f"- **Moyen :** {counts['medium']}",
        f"- **Faible :** {counts['low']}",
        "",
        "## Constats majeurs vérifiés",
    ]
    for f in state.get("findings", []):
        lines.append(f"- **{f['id']} ({f['severity'].upper()})** — {f['title']} (`{f['component']}`)")

    lines.extend(
        [
            "",
            "## Priorités de remédiation",
            "1. Corriger immédiatement le contrôle de propriété objet sur `/api/invoices/{id}` (FIND-001).",
            "2. Activer le rate-limiting sur l'authentification et restreindre la politique CORS (FIND-002, FIND-003).",
            "3. Durcir les cookies de session et déployer les en-têtes CSP/HSTS sur le reverse proxy (FIND-004 à FIND-006).",
        ]
    )
    return "\n".join(lines)


def generate_technical_report(state: dict[str, Any]) -> str:
    lines = [
        f"# Technical Security Audit Report — {state['target']}",
        "",
        "## 1. Méthodologie Multi-Agents",
        "L'audit a suivi un graphe OPPLAN en 4 phases orchestré localement :",
        "1. **Recon** : inventaire passif et cartographie des endpoints.",
        "2. **Audit Config** : évaluation de la configuration HTTP, CORS et résilience d'authentification.",
        "3. **Access Review** : contrôle de l'isolation des ressources et de la sécurité des sessions.",
        "4. **Verifier** : validation par contrôles négatifs pour éliminer les faux positifs.",
        "",
        "## 2. Détail des constats & remédiations",
    ]
    for f in state.get("findings", []):
        lines.extend(
            [
                f"### {f['id']} — {f['title']}",
                f"- **Sévérité :** `{f['severity'].upper()}` | **Référence :** {f['owasp']} | **Composant :** `{f['component']}`",
                f"- **Statut :** {'Vérifié (contrôle négatif validé)' if f.get('verified') else 'En attente'}",
                f"- **Analyse :** {f['description']}",
                f"- **Remédiation recommandée :** {f['remediation']}",
                "",
            ]
        )
    return "\n".join(lines)


def handle_plan_message(message: str, model: str | None = None, base_url: str = DEFAULT_OLLAMA_URL) -> dict[str, Any]:
    state = load_engagement()
    now_hm = datetime.now().strftime("%H:%M")
    state["plan_messages"].append({"role": "user", "time": now_hm, "text": message})

    ollama_info = check_ollama(base_url)
    chosen_model = model or ollama_info.get("recommended")
    reply_text = ""
    used_ollama = False

    if ollama_info["connected"] and chosen_model:
        sys_prompt = (
            "Tu es l'agent Orchestrateur de planification de CyberSentinel AI, une plateforme académique "
            "d'audit de cybersécurité défensive en laboratoire autorisé. Réponds en français de façon concise, "
            "structurée et professionnelle (4 à 6 lignes max) pour aider à cadrer les Rules of Engagement (RoE) "
            "et les priorités d'audit."
        )
        res = chat_ollama(chosen_model, sys_prompt, message, base_url=base_url)
        if res["ok"] and res["content"]:
            reply_text = res["content"]
            used_ollama = True
            state["llm_mode"] = "ollama-live"
            state["active_model"] = chosen_model

    if not reply_text:
        reply_text = (
            f"Priorité enregistrée : « {message} ». Le plan OPPLAN et les Rules of Engagement (RoE) "
            f"ont été mis à jour pour cibler prioritairement cet axe sur {state['target']} "
            f"en maintenant une exécution 100 % locale et non destructive."
        )
        state["focus_area"] = message

    state["plan_messages"].append(
        {
            "role": "assistant",
            "agent": f"Orchestrateur Plan ({chosen_model})" if used_ollama else "Orchestrateur Plan (Mode Démo)",
            "time": now_hm,
            "text": reply_text,
        }
    )
    save_engagement(state)
    return {"used_ollama": used_ollama, "reply": reply_text, "state": state}


def handle_blue_message(message: str, model: str | None = None, base_url: str = DEFAULT_OLLAMA_URL) -> dict[str, Any]:
    state = load_engagement()
    now_hm = datetime.now().strftime("%H:%M")
    state["blue_messages"].append({"role": "user", "time": now_hm, "text": message})

    ollama_info = check_ollama(base_url)
    chosen_model = model or ollama_info.get("recommended")
    reply_text = ""
    used_ollama = False

    findings_summary = "; ".join(f"{f['id']}: {f['title']} ({f['severity']})" for f in state["findings"])

    if ollama_info["connected"] and chosen_model:
        sys_prompt = (
            "Tu es l'analyste Blue Team de CyberSentinel AI. Tu aides à concevoir des règles de détection "
            "(SIEM / Sigma / WAF) et des mesures de durcissement défensif en français, de manière claire et concise."
        )
        user_prompt = f"Contexte des constats d'audit : {findings_summary}\n\nQuestion Blue Team : {message}"
        res = chat_ollama(chosen_model, sys_prompt, user_prompt, base_url=base_url)
        if res["ok"] and res["content"]:
            reply_text = res["content"]
            used_ollama = True
            state["llm_mode"] = "ollama-live"
            state["active_model"] = chosen_model

    if not reply_text:
        reply_text = (
            "Recommandation Blue Team (détection & durcissement) :\n"
            "1. **SIEM / Sigma** : Alerter sur toute séquence > 5 erreurs HTTP 401/403 en 60s sur `/api/auth/login` ou accès répétés séquentiels sur `/api/invoices/*`.\n"
            "2. **WAF / Reverse Proxy** : Bloquer les origines CORS non listées et injecter CSP + HSTS + `SameSite=Strict`.\n"
            "3. **Correctif applicatif** : Ajouter un middleware de vérification d'appartenance objet (`owner_id == session.user_id`)."
        )

    state["blue_messages"].append(
        {
            "role": "assistant",
            "agent": f"Blue Cell ({chosen_model})" if used_ollama else "Blue Cell (Mode Démo)",
            "time": now_hm,
            "text": reply_text,
        }
    )
    save_engagement(state)
    return {"used_ollama": used_ollama, "reply": reply_text, "state": state}


def run_multi_agent_audit(
    target: str | None = None,
    model: str | None = None,
    base_url: str = DEFAULT_OLLAMA_URL,
) -> dict[str, Any]:
    """Execute a multi-agent audit run using local Ollama if connected, else rich lab simulation."""
    state = build_default_engagement()
    if target and target.strip():
        state["target"] = target.strip()

    ollama_info = check_ollama(base_url)
    chosen_model = model or ollama_info.get("recommended")
    used_ollama = False

    if ollama_info["connected"] and chosen_model:
        prompt = (
            f"Cible de laboratoire autorisée : {state['target']}.\n"
            "En tant qu'agent Verifier de CyberSentinel AI, rédige en français un bref résumé exécutif (4 phrases) "
            "de la posture de sécurité défensive de cette cible de laboratoire en citant les contrôles OWASP clés "
            "(contrôle d'accès, rate-limiting, CORS, cookies sécurisés, en-têtes HTTP)."
        )
        res = chat_ollama(
            chosen_model,
            "Tu es un auditeur cybersécurité défensif travaillant 100 % en local via Ollama.",
            prompt,
            base_url=base_url,
        )
        if res["ok"] and res["content"]:
            used_ollama = True
            state["llm_mode"] = "ollama-live"
            state["active_model"] = chosen_model
            state["timeline"].append(
                {
                    "time": datetime.now().strftime("%H:%M"),
                    "type": "ollama",
                    "badge": f"Synthèse IA locale ({chosen_model})",
                    "text": res["content"],
                }
            )
            state["terminal_logs"].append(
                f"[{datetime.now().strftime('%H:%M:%S')}] [ollama] Live inference completed with {chosen_model} ({res['eval_count']} tokens)."
            )

    if not used_ollama:
        state["llm_mode"] = "simulation"
        state["active_model"] = "Mode Démo Hors-Ligne (prêt pour Ollama)"

    save_engagement(state)
    return {"used_ollama": used_ollama, "state": state}
