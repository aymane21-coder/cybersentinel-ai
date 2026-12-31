"""Generate the executive & technical PDF dossier for CyberSentinel AI (Djibouti / ANC / SOC)."""

from __future__ import annotations

from pathlib import Path
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PDF = PROJECT_DIR / "CyberSentinel_AI_Dossier_Technique_Djibouti.pdf"

# Color palette — crisp institutional dark navy + cyber cyan + emerald
NAVY = colors.HexColor("#0B132B")
SLATE = colors.HexColor("#1C2541")
CYAN = colors.HexColor("#0284C7")
LIGHT_CYAN = colors.HexColor("#E0F2FE")
GREEN = colors.HexColor("#15803D")
LIGHT_GREEN = colors.HexColor("#DCFCE7")
RED = colors.HexColor("#B91C1C")
ORANGE = colors.HexColor("#C2410C")
TEXT_DARK = colors.HexColor("#1E293B")
TEXT_MUTED = colors.HexColor("#475569")
BORDER_GRAY = colors.HexColor("#CBD5E1")
ROW_ALT = colors.HexColor("#F8FAFC")


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=21,
            textColor=NAVY,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.5,
            leading=16,
            textColor=CYAN,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=14.2,
            textColor=TEXT_DARK,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.6,
            leading=13.8,
            textColor=TEXT_DARK,
            leftIndent=14,
            bulletIndent=4,
            spaceAfter=4,
        ),
        "callout": ParagraphStyle(
            "Callout",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.4,
            leading=13.5,
            textColor=NAVY,
            alignment=TA_LEFT,
        ),
        "cell": ParagraphStyle(
            "Cell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12,
            textColor=TEXT_DARK,
        ),
        "cell_bold": ParagraphStyle(
            "CellBold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8.8,
            leading=12,
            textColor=NAVY,
        ),
        "cell_head": ParagraphStyle(
            "CellHead",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.white,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=8.5,
            leading=11,
            textColor=TEXT_MUTED,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
    }


def make_callout(text: str, styles: dict, bg=LIGHT_CYAN, border=CYAN) -> Table:
    tbl = Table([[Paragraph(text, styles["callout"])]], colWidths=[17.0 * cm])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, border),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return tbl


def make_table(headers: list[str], rows: list[list[str]], col_widths: list[float], styles: dict) -> Table:
    data = [[Paragraph(h, styles["cell_head"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(c, styles["cell_bold"] if idx == 0 else styles["cell"]) for idx, c in enumerate(row)])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ROW_ALT]),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return tbl


def build_architecture_diagram() -> Drawing:
    """Create a clean vector diagram of the CyberSentinel AI local multi-agent architecture."""
    d = Drawing(480, 215)

    # Outer sovereign perimeter box
    d.add(Rect(4, 4, 472, 207, rx=8, ry=8, fillColor=colors.HexColor("#F8FAFC"), strokeColor=CYAN, strokeWidth=1.2))
    d.add(String(16, 196, "PÉRIMÈTRE LOCAL SOUVERAIN (INFRASTRUCTURE ANC / ENTREPRISE / LABO — 0 € API CLOUD)", fontName="Helvetica-Bold", fontSize=7.5, fillColor=CYAN))

    def box(x, y, w, h, title, sub, fill, stroke, text_col=colors.white, sub_col=colors.HexColor("#CBD5E1")):
        d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1))
        d.add(String(x + w / 2, y + h - 15, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=8, fillColor=text_col))
        if sub:
            d.add(String(x + w / 2, y + 8, sub, textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=sub_col))

    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=SLATE, strokeWidth=1.2))
        if x2 > x1:
            d.add(Polygon([x2, y2, x2 - 5, y2 + 3, x2 - 5, y2 - 3], fillColor=SLATE, strokeColor=SLATE))
        elif y2 < y1:
            d.add(Polygon([x2, y2, x2 - 3, y2 + 5, x2 + 3, y2 + 5], fillColor=SLATE, strokeColor=SLATE))

    # Row 1: Operator UI -> Orchestrator -> Local LLM
    box(16, 146, 126, 38, "Workspace 3 Colonnes", "Plan · Red · Blue · Rapports", NAVY, NAVY)
    box(174, 146, 134, 38, "Orchestrateur IA", "Python / LangGraph / OPPLAN", SLATE, CYAN)
    box(340, 146, 124, 38, "Ollama + Qwen Local", "Inférence sur site (0 € API)", GREEN, GREEN, colors.white, LIGHT_GREEN)
    arrow(142, 165, 174, 165)
    arrow(308, 165, 340, 165)

    # Row 2: 5 Specialist Agents
    agents = [
        ("Plan / RoE", "Périmètre & Risques"),
        ("Recon", "Cartographie"),
        ("Exploit / Audit", "Validation Failles"),
        ("Verifier", "0 Faux Positif"),
        ("Blue Cell SOC", "SIEM / Sigma / WAF"),
    ]
    aw = 84
    gap = 7
    start_x = 16
    for i, (t, s) in enumerate(agents):
        ax = start_x + i * (aw + gap)
        fill = colors.HexColor("#EFF6FF") if i < 4 else LIGHT_GREEN
        stroke = CYAN if i < 4 else GREEN
        box(ax, 82, aw, 38, t, s, fill, stroke, NAVY, TEXT_MUTED)

    arrow(241, 146, 241, 122)

    # Row 3: Execution & Persistence Layer
    box(16, 18, 142, 38, "Sandbox Docker Isolée", "Cibles autorisées & Politiques RoE", colors.white, SLATE, NAVY, TEXT_MUTED)
    box(169, 18, 142, 38, "Persistance & Preuves", "SQLite / Graphe OPPLAN / Logs", colors.white, SLATE, NAVY, TEXT_MUTED)
    box(322, 18, 142, 38, "Livrables & Intégration", "PDF / MD · SIEM · Protocole MCP", colors.white, SLATE, NAVY, TEXT_MUTED)

    arrow(87, 82, 87, 56)
    arrow(240, 82, 240, 56)
    arrow(393, 82, 393, 56)

    return d


def draw_cover_and_chrome(canvas, doc):
    """Draw custom cover page (page 1) and clean header/footer on content pages."""
    W, H = A4
    canvas.saveState()

    if doc.page == 1:
        # Full-bleed dark navy top band
        canvas.setFillColor(NAVY)
        canvas.rect(0, H - 11.2 * cm, W, 11.2 * cm, fill=1, stroke=0)

        # Cyber accent stripe
        canvas.setFillColor(CYAN)
        canvas.rect(0, H - 11.45 * cm, W * 0.65, 0.25 * cm, fill=1, stroke=0)
        canvas.setFillColor(GREEN)
        canvas.rect(W * 0.65, H - 11.45 * cm, W * 0.35, 0.25 * cm, fill=1, stroke=0)

        # Top pill label
        canvas.setFillColor(colors.HexColor("#1E3A5F"))
        canvas.roundRect(2.0 * cm, H - 2.9 * cm, 13.6 * cm, 0.85 * cm, 12, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#7DD3FC"))
        canvas.setFont("Helvetica-Bold", 9.5)
        canvas.drawString(2.45 * cm, H - 2.6 * cm, "DOSSIER TECHNIQUE & ARCHITECTURE  ·  CYBERSÉCURITÉ SOUVERAINE")

        # Main title
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 32)
        canvas.drawString(2.0 * cm, H - 5.1 * cm, "CyberSentinel AI")

        canvas.setFillColor(colors.HexColor("#E2E8F0"))
        canvas.setFont("Helvetica", 14.5)
        canvas.drawString(2.0 * cm, H - 6.2 * cm, "Plateforme Multi-Agents Autonome d'Audit Cyber-Offensif,")
        canvas.drawString(2.0 * cm, H - 7.0 * cm, "de Renforcement des Équipes SOC et d'Analyse de Risques")

        # Highlight badges in cover header
        badges = [
            ("ANC de Djibouti", 2.0 * cm),
            ("Entreprises & PME", 6.2 * cm),
            ("Équipes SOC / Blue", 10.6 * cm),
            ("100 % Local · 0 € API", 15.0 * cm),
        ]
        for label, bx in badges:
            canvas.setFillColor(SLATE)
            canvas.setStrokeColor(CYAN)
            canvas.roundRect(bx, H - 9.4 * cm, 3.8 * cm, 0.85 * cm, 6, fill=1, stroke=1)
            canvas.setFillColor(colors.white)
            canvas.setFont("Helvetica-Bold", 8.5)
            canvas.drawCentredString(bx + 1.9 * cm, H - 9.08 * cm, label)

        # Lower white area: Executive summary metadata box
        canvas.setFillColor(NAVY)
        canvas.setFont("Helvetica-Bold", 12)
        canvas.drawString(2.0 * cm, H - 13.4 * cm, "Objet du document")
        canvas.setFillColor(TEXT_DARK)
        canvas.setFont("Helvetica", 10.2)
        lines = [
            "Ce dossier présente l'architecture technique, le cahier des charges, les spécifications",
            "opérationnelles et les mesures de sécurité de la plateforme CyberSentinel AI.",
            "",
            "Conçue pour l'écosystème numérique de Djibouti — de l'Autorité Nationale de la",
            "Cybersécurité (ANC) aux entreprises numériques et aux PME — la solution combine",
            "une approche cyber-offensive contrôlée (Mode Red), un appui direct aux analystes",
            "SOC (Mode Blue) et une analyse de risques structurée, le tout exécuté 100 % en local",
            "via Ollama et Qwen sans aucune dépendance aux API cloud externes.",
        ]
        yy = H - 14.3 * cm
        for line in lines:
            canvas.drawString(2.0 * cm, yy, line)
            yy -= 0.56 * cm

        # Metadata card at bottom
        canvas.setFillColor(ROW_ALT)
        canvas.setStrokeColor(BORDER_GRAY)
        canvas.roundRect(2.0 * cm, 2.5 * cm, 17.0 * cm, 5.2 * cm, 8, fill=1, stroke=1)
        meta_rows = [
            ("Nom du projet :", "CyberSentinel AI (Architecture Multi-Agents Plan · Red · Blue)"),
            ("Périmètre cible :", "ANC de Djibouti, Entreprises numériques, Opérateurs critiques, PME, Équipes SOC"),
            ("Stack technique :", "Python · LangGraph · Ollama (Qwen local) · Docker Sandbox · SQLite · MCP"),
            ("Contenu du dossier :", "Architecture · Cahier des charges · Spécifications · Analyse de risques · Sécurité"),
            ("Modèle économique :", "100 % Open-Source & Local — 0 € de coût API par requête"),
            ("Statut actuel :", "Prototype local de démonstration (simulation) + Vidéo HD (4 min 37)"),
        ]
        my = 6.95 * cm
        for k, v in meta_rows:
            canvas.setFillColor(NAVY)
            canvas.setFont("Helvetica-Bold", 9.2)
            canvas.drawString(2.5 * cm, my, k)
            canvas.setFillColor(TEXT_DARK)
            canvas.setFont("Helvetica", 9.2)
            canvas.drawString(6.3 * cm, my, v)
            my -= 0.72 * cm

        # Bottom confidentiality line
        canvas.setFillColor(TEXT_MUTED)
        canvas.setFont("Helvetica", 8)
        canvas.drawCentredString(W / 2, 1.3 * cm, "CyberSentinel AI — Dossier Technique & Mesures de Sécurité  |  Document de présentation Master 2 / Pilote Djibouti")
    else:
        # Running header
        canvas.setStrokeColor(BORDER_GRAY)
        canvas.line(2.0 * cm, H - 1.55 * cm, W - 2.0 * cm, H - 1.55 * cm)
        canvas.setFillColor(NAVY)
        canvas.setFont("Helvetica-Bold", 8.5)
        canvas.drawString(2.0 * cm, H - 1.35 * cm, "CYBERSENTINEL AI — DOSSIER TECHNIQUE, ARCHITECTURE & SÉCURITÉ")
        canvas.setFillColor(CYAN)
        canvas.setFont("Helvetica", 8.5)
        canvas.drawRightString(W - 2.0 * cm, H - 1.35 * cm, "ANC Djibouti · Entreprises · PME · SOC")

        # Running footer
        canvas.line(2.0 * cm, 1.55 * cm, W - 2.0 * cm, 1.55 * cm)
        canvas.setFillColor(TEXT_MUTED)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(2.0 * cm, 1.15 * cm, "Inférence 100 % Locale (Ollama + Qwen) · Cadre Éthique & Autorisé")
        canvas.drawRightString(W - 2.0 * cm, 1.15 * cm, f"Page {doc.page}")

    canvas.restoreState()


def build_pdf() -> None:
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2.1 * cm,
        title="CyberSentinel AI — Dossier Technique & Architecture",
        author="CyberSentinel AI",
    )

    story = []
    # Page 1 is drawn entirely by draw_cover_and_chrome
    story.append(PageBreak())

    # SECTION 1
    story.append(Paragraph("1. Résumé Exécutif & Enjeux Stratégiques à Djibouti", styles["h1"]))
    story.append(
        Paragraph(
            "La transformation numérique rapide de Djibouti — portée par les services publics dématérialisés, "
            "les banques, les opérateurs télécoms, les entreprises numériques et les PME — s'accompagne d'une "
            "augmentation mécanique de la surface d'exposition cyber. Or, les organisations font face à trois "
            "obstacles majeurs : la pénurie d'experts en cybersécurité offensive, le coût élevé des audits "
            "répétés et la sensibilité critique des données techniques qui interdit leur envoi vers des "
            "plateformes d'intelligence artificielle hébergées dans un cloud étranger.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>CyberSentinel AI</b> répond directement à ce besoin en proposant une <b>plateforme multi-agents "
            "autonome, 100 % locale et souveraine</b>. Inspirée des architectures Red Team agentiques de "
            "nouvelle génération, elle associe des agents offensifs spécialisés (pour découvrir et prouver "
            "les vulnérabilités sans faux positifs), un module <b>Blue Cell</b> (pour renforcer les équipes SOC "
            "et la détection SIEM/WAF) et un moteur d'<b>analyse de risques</b> actionnable.",
            styles["body"],
        )
    )
    story.append(
        make_callout(
            "<b>Proposition de valeur clé :</b> Détecter et prouver les failles critiques avant les attaquants, "
            "accélérer le travail des équipes SOC et démocratiser l'audit de sécurité pour l'ANC de Djibouti, "
            "les entreprises numériques et les PME — avec <b>0 € de coût API</b> et <b>zéro fuite de données</b>.",
            styles,
        )
    )
    story.append(Spacer(1, 8))

    # SECTION 2
    story.append(Paragraph("2. Cahier des Charges Fonctionnel & Bénéficiaires Cibles", styles["h1"]))
    story.append(
        Paragraph(
            "La plateforme a été pensée pour s'adapter à trois niveaux de maturité cyber au sein de "
            "l'écosystème djiboutien, du niveau institutionnel jusqu'à la petite entreprise :",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Bénéficiaire cible", "Besoins prioritaires", "Apport concret de CyberSentinel AI"],
            [
                [
                    "ANC de Djibouti\n(Autorité Nationale de la Cybersécurité)",
                    "Standardiser les évaluations autorisées, consolider l'état de risque national, garantir une souveraineté totale.",
                    "Déploiement sur site (on-premise) 100 % local, cadrage RoE strict, rapports normalisés (Exécutif + Technique) et traçabilité complète.",
                ],
                [
                    "Entreprises numériques &\nÉquipes SOC / SSI",
                    "Tester les applications avant mise en production, réduire les faux positifs, améliorer la détection SIEM/EDR.",
                    "Boucle Purple Team (Red + Blue) : preuve des vulnérabilités critiques, génération de règles Sigma/WAF et mesure de couverture SOC.",
                ],
                [
                    "PME & Petites\nstructures",
                    "Sécuriser un site web, un portail client ou une API sans disposer d'une équipe cybersécurité interne.",
                    "Audit guidé à coût maîtrisé (via prestataire autorisé ou en interne), plan de remédiation clair priorisé par impact métier.",
                ],
            ],
            [3.8 * cm, 6.2 * cm, 7.0 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 8))

    story.append(Paragraph("2.1 Exigences fonctionnelles et non fonctionnelles", styles["h2"]))
    reqs = [
        "<b>EF-01 · Gouvernance Plan Mode :</b> Définir et verrouiller le périmètre autorisé (Rules of Engagement, exclusions, CONOPS, Deconfliction Plan) avant toute action.",
        "<b>EF-02 · Orchestration Multi-Agents Red :</b> Décomposer automatiquement une mission en graphe de dépendances OPPLAN aligné sur MITRE ATT&amp;CK.",
        "<b>EF-03 · Porte Anti-Faux-Positifs (Zero-False-Positive Gate) :</b> Soumettre chaque constat à un agent Verifier exécutant des contrôles négatifs reproductibles.",
        "<b>EF-04 · Renforcement SOC (Blue Cell) :</b> Analyser les signaux défensifs, identifier les angles morts de détection et générer des règles SIEM / Sigma / WAF.",
        "<b>EF-05 · Analyse de Risques & Restitution :</b> Scorer chaque faille (Critique, Élevé, Moyen, Faible) et exporter un Executive Summary et un Technical Report.",
        "<b>ENF-01 · Souveraineté & 0 € API :</b> Exécution 100 % locale via Ollama (Qwen) sans clé API externe ni transmission de données vers un cloud tiers.",
        "<b>ENF-02 · Isolation & Contrôle Humain :</b> Exécution en conteneurs Docker isolés et validation humaine obligatoire pour toute décision critique.",
    ]
    for r in reqs:
        story.append(Paragraph(f"• {r}", styles["bullet"]))

    # SECTION 3
    story.append(Spacer(1, 6))
    story.append(Paragraph("3. Architecture Technique Multi-Agents (100 % Locale)", styles["h1"]))
    story.append(
        Paragraph(
            "Contrairement à un scanner de vulnérabilités monolithique qui applique des signatures statiques, "
            "CyberSentinel AI repose sur une <b>architecture agentique modulaire</b>. Un orchestrateur central "
            "maintient l'état global de la mission et délègue des tâches ciblées à des spécialistes isolés, "
            "tout en s'appuyant sur un moteur LLM local (Ollama) et une base de persistance SQLite.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 4))
    story.append(build_architecture_diagram())
    story.append(Paragraph("Figure 1 — Architecture souveraine 100 % locale de CyberSentinel AI (Plan · Red · Blue).", styles["caption"]))

    story.append(
        make_table(
            ["Composant", "Technologie", "Rôle dans la plateforme"],
            [
                ["Interface Opérateur", "Workspace Web 3 colonnes (HTML5/JS)", "Navigation latérale, fil d'exécution temps réel (Plan/Red/Blue) et Workbench multi-onglets."],
                ["Orchestrateur", "Python 3 · LangGraph", "Pilote le graphe OPPLAN, gère la mémoire partagée et coordonne les agents spécialisés."],
                ["Moteur IA Local", "Ollama + Qwen (4B / 8B / 30B)", "Raisonnement, Tool Calling et génération de rapports 100 % sur site sans coût par token."],
                ["Sandbox d'Exécution", "Docker + Politiques RoE", "Isole les outils d'évaluation dans des conteneurs dédiés avec filtrage réseau strict."],
                ["Persistance & Audit", "SQLite (évolutif PostgreSQL)", "Stocke les engagements, transcripts des agents, preuves horodatées et constats vérifiés."],
                ["Interopérabilité", "Protocole MCP (Model Context Protocol)", "Permet de piloter les engagements et consulter les rapports depuis des outils opérateurs."],
            ],
            [3.6 * cm, 4.6 * cm, 8.8 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 8))

    # SECTION 4
    story.append(Paragraph("4. Workflow Opérationnel : Plan · Red · Blue (Boucle Purple Team)", styles["h1"]))
    story.append(
        Paragraph(
            "Le cycle complet d'une mission CyberSentinel AI s'articule autour de trois modes complémentaires "
            "réunis dans une seule console, garantissant que l'activité offensive serve directement le "
            "renforcement défensif des équipes SOC.",
            styles["body"],
        )
    )

    story.append(Paragraph("4.1 Mode Plan — Cadrage, Gouvernance et Analyse Initiale", styles["h2"]))
    story.append(
        Paragraph(
            "Avant tout test technique, l'agent de planification conduit un cadrage structuré avec le "
            "responsable sécurité afin de produire trois documents de référence : les <b>Rules of Engagement (RoE)</b> "
            "(cibles autorisées, exclusions strictes, niveau OPSEC), le <b>Concept of Operations (CONOPS)</b> "
            "(objectifs métier et phases) et le <b>Deconfliction Plan</b> (coordination avec le SOC pour "
            "distinguer l'audit d'une attaque réelle).",
            styles["body"],
        )
    )

    story.append(Paragraph("4.2 Mode Red — Évaluation Offensive Multi-Agents & Graphe OPPLAN", styles["h2"]))
    story.append(
        Paragraph(
            "La mission est découpée en un graphe de dépendances <b>OPPLAN</b> aligné sur le référentiel "
            "<b>MITRE ATT&amp;CK</b> et l'<b>OWASP Top 10</b>, exécuté par quatre spécialistes dédiés :",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Agent Spécialiste", "Phase OPPLAN", "Mission & Contrôle Qualité"],
            [
                ["1. Agent Recon", "Reconnaissance", "Cartographie passive/légère de la surface exposée (services, TLS, en-têtes HTTP, endpoints API) et création du modèle de cible."],
                ["2. Agent Exploit / Audit", "Accès Initial & Config", "Évaluation ciblée des vulnérabilités applicatives et de configuration (authentification, CORS, rate-limiting, injections) en labo autorisé."],
                ["3. Agent Post-Exploit", "Impact & Isolation", "Évaluation bornée du rayon d'impact (isolation multi-locataires, contrôle d'accès objet BOLA/IDOR) avec arrêt sur preuve sans action destructive."],
                ["4. Agent Verifier", "Vérification (0 FP)", "Porte anti-faux-positifs : reproduit chaque constat avec des contrôles négatifs (requête non authentifiée, ID inexistant) avant validation finale."],
            ],
            [3.5 * cm, 3.2 * cm, 10.3 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 6))

    story.append(Paragraph("4.3 Mode Blue — Renforcement des Équipes SOC & Détection", styles["h2"]))
    story.append(
        Paragraph(
            "Le mode <b>Blue (Blue Cell)</b> transforme immédiatement les découvertes de la phase Red en "
            "capacités défensives concrètes pour les équipes SOC et les administrateurs systèmes :",
            styles["body"],
        )
    )
    blue_items = [
        "<b>Analyse des logs et événements :</b> Corrélation des traces laissées par les tests autorisés dans les journaux applicatifs, proxy et pare-feu.",
        "<b>Mesure de la couverture de détection :</b> Identification des techniques MITRE ATT&amp;CK passées inaperçues afin de combler les angles morts du SOC.",
        "<b>Génération de règles opérationnelles :</b> Production assistée par IA locale de règles <b>SIEM / Sigma</b>, filtres <b>WAF</b> et configurations de durcissement (Nginx, headers CSP/HSTS, cookies sécurisés).",
        "<b>Boucle d'amélioration continue :</b> Ré-exécution ciblée après correction pour confirmer la fermeture effective de chaque vulnérabilité.",
    ]
    for b in blue_items:
        story.append(Paragraph(f"• {b}", styles["bullet"]))

    # SECTION 5
    story.append(Spacer(1, 6))
    story.append(Paragraph("5. Analyse de Risques & Priorisation des Remédiations", styles["h1"]))
    story.append(
        Paragraph(
            "Pour aider aussi bien les décideurs (DG, RSSI, ANC) que les petites entreprises sans équipe dédiée, "
            "CyberSentinel AI traduit les constats techniques en une <b>analyse de risques structurée</b> "
            "(vraisemblance, impact métier, référentiel OWASP/MITRE et effort de correction). "
            "Le tableau ci-dessous illustre un exemple de restitution validée sur laboratoire isolé :",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["ID", "Sévérité", "Vulnérabilité / Risque identifié", "Impact & Remédiation prioritaire"],
            [
                ["FIND-001", "CRITIQUE", "Contrôle d'accès objet insuffisant (BOLA/IDOR) sur /api/invoices/{id}", "Exposition inter-clients. Vérifier owner_id == user.id côté serveur et adopter des UUID v4."],
                ["FIND-002", "ÉLEVÉ", "Absence de limitation de débit (Rate Limiting) sur /api/auth/login", "Risque de compromission de comptes. Appliquer 5 essais/min + alerte SIEM dédiée."],
                ["FIND-003", "ÉLEVÉ", "Politique CORS trop permissive (wildcard sur routes API)", "Exposition cross-origin. Restreindre Access-Control-Allow-Origin à une liste blanche."],
                ["FIND-004", "MOYEN", "Cookies de session sans attributs Secure ni SameSite=Strict", "Risque CSRF / interception. Activer HttpOnly, Secure et SameSite=Strict."],
                ["FIND-005", "MOYEN", "En-têtes HTTP de sécurité manquants (CSP, HSTS, X-Frame-Options)", "Durcissement navigateur insuffisant. Déployer la politique d'en-têtes sur le reverse proxy."],
                ["FIND-006", "FAIBLE", "Divulgation de version serveur (bannières Nginx / X-Powered-By)", "Facilite le ciblage. Activer server_tokens off et masquer X-Powered-By."],
            ],
            [2.0 * cm, 2.2 * cm, 5.8 * cm, 7.0 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 8))

    # SECTION 6
    story.append(Paragraph("6. Spécifications Techniques, Dimensionnement & Coûts", styles["h1"]))
    story.append(
        Paragraph(
            "Le dimensionnement matériel dépend directement du modèle local Ollama choisi. Contrairement "
            "aux idées reçues, la mémoire vidéo (VRAM) ou la RAM unifiée est le facteur déterminant pour "
            "exécuter un modèle local avec <i>Tool Calling</i> en parallèle des conteneurs Docker :",
            styles["body"],
        )
    )
    story.append(
        make_table(
            ["Profil de déploiement", "Matériel recommandé", "Modèle Ollama adapté", "Usage cible"],
            [
                ["Poste de démonstration /\nPME (Entrée de gamme)", "PC 16 Go RAM\n(CPU ou GPU 6–8 Go)", "Qwen3 4B ou Qwen3 8B\n(quantifié Q4_K_M)", "Prototypage, audits légers en laboratoire, démonstrations hors-ligne."],
                ["Station d'audit /\nEntreprise numérique", "32 Go RAM + GPU 16–24 Go VRAM\n(Ubuntu 22.04+ / WSL2)", "Qwen3 14B ou\nQwen3-Coder 30B (MoE)", "Audits multi-agents fluides, analyse de code et règles SOC avancées."],
                ["Serveur Institutionnel\n(ANC / Grand SOC)", "64 Go+ RAM · GPU 24–48 Go VRAM\nRéseau isolé (air-gapped)", "Qwen3-Coder 30B / 32B\nou Llama 3.3 70B", "Missions multi-équipes simultanées, haute confidentialité sur site."],
            ],
            [3.8 * cm, 4.3 * cm, 4.1 * cm, 4.8 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "<b>Configuration réseau Docker / Ollama :</b> Lorsque les agents s'exécutent en conteneurs Docker, "
            "le service Ollama hôte doit écouter sur l'interface locale appropriée (<code>OLLAMA_HOST=0.0.0.0:11434</code> "
            "avec pare-feu restreint au sous-réseau Docker) et être joint via <code>host.docker.internal</code> "
            "sous Windows/WSL2. Aucune sortie Internet n'est requise une fois le modèle téléchargé.",
            styles["body"],
        )
    )
    story.append(
        make_callout(
            "<b>Modèle économique souverain :</b> Logiciels 100 % open-source (Python, Ollama, Qwen, Docker, SQLite). "
            "<b>0 € de coût API par requête</b> — seuls le matériel initial et l'électricité locale sont à prévoir.",
            styles,
            bg=LIGHT_GREEN,
            border=GREEN,
        )
    )

    # SECTION 7
    story.append(Spacer(1, 6))
    story.append(Paragraph("7. Mesures de Sécurité, Souveraineté & Gouvernance Éthique", styles["h1"]))
    story.append(
        Paragraph(
            "Parce qu'une plateforme d'audit cyber-offensif manipule des informations hautement sensibles, "
            "la sécurité intrinsèque de CyberSentinel AI repose sur cinq verrous non négociables :",
            styles["body"],
        )
    )
    sec_measures = [
        "<b>1. Autorisation écrite et périmètre technique verrouillé (RoE) :</b> Toute cible hors périmètre (ex. portails d'administration ou réseaux tiers) est bloquée au niveau de la passerelle réseau de la sandbox.",
        "<b>2. Zéro fuite de données (Souveraineté stricte) :</b> Les inventaires, preuves de vulnérabilités, logs SOC et rapports restent exclusivement sur l'infrastructure locale. Aucun appel vers OpenAI, Anthropic ou un cloud externe n'est effectué en mode local.",
        "<b>3. Non-destructivité & arrêt sur preuve :</b> Les agents valident l'existence d'une faille de manière bornée et reproductible, sans exfiltration massive ni altération de service.",
        "<b>4. Journalisation immuable et auditabilité :</b> Chaque commande, prompt, réponse d'agent et contrôle négatif est horodaté et conservé dans SQLite pour permettre un audit a posteriori complet.",
        "<b>5. Contrôle humain dans la boucle (Human-in-the-Loop) :</b> CyberSentinel AI assiste et accélère les analystes, mais la validation finale des actions critiques et la priorisation des correctifs restent sous responsabilité humaine.",
    ]
    for m in sec_measures:
        story.append(Paragraph(f"• {m}", styles["bullet"]))
    story.append(Spacer(1, 8))

    # SECTION 8
    story.append(Paragraph("8. État d'Avancement, Indicateurs (KPI) & Feuille de Route", styles["h1"]))
    story.append(
        Paragraph(
            "Le projet se situe actuellement en <b>phase prototype</b> : une console opérateur 3 colonnes "
            "(<i>Plan / Audit / Blue</i>) démontre le parcours complet (graphe OPPLAN interactif, agents "
            "spécialisés, journal d'activité, export des rapports Markdown/PDF et persistance SQLite). "
            "<b>Par transparence, la démonstration présentée fonctionne en simulation sur données fictives : "
            "aucune vulnérabilité réelle n'est revendiquée et aucune connexion Ollama active n'est encore "
            "vérifiée en production</b> ; le connecteur local Ollama est préparé pour la validation en Phase 2.",
            styles["body"],
        )
    )
    story.append(Paragraph("8.1 Indicateurs d'évaluation prévus pour la phase pilote (KPI)", styles["h2"]))
    story.append(
        make_table(
            ["Indicateur (KPI)", "Méthode de mesure", "Objectif pilote"],
            [
                ["Taux de faux positifs", "Pourcentage de constats rejetés lors de la contre-vérification manuelle.", "< 5 % grâce à la porte Verifier"],
                ["Gain de temps d'audit", "Comparaison du temps de reconnaissance, corrélation et rédaction de rapport.", "- 50 % à - 70 % sur tâches répétitives"],
                ["Couverture détection SOC", "Ratio de techniques Red détectées avant vs après règles générées par Blue Cell.", "+ 30 % de couverture SIEM/Sigma"],
                ["Actionnabilité des rapports", "Évaluation par les équipes IT/SSI et PME de la clarté des correctifs proposés.", "> 90 % de recommandations applicables"],
            ],
            [4.2 * cm, 7.6 * cm, 5.2 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 8))

    story.append(Paragraph("8.2 Feuille de route de déploiement à Djibouti", styles["h2"]))
    story.append(
        make_table(
            ["Phase", "Périmètre & Actions clés", "Statut"],
            [
                ["Phase 1 — Prototype (Actuel)", "Console 3 colonnes Plan/Red/Blue, parcours simulé sur labo fictif, rapports exportables et démonstration vidéo (aucune connexion Ollama active vérifiée à ce stade).", "Disponible (Réalisé)"],
                ["Phase 2 — Pilote Laboratoire", "Connexion et validation réelle d'Ollama + Qwen sur serveur local isolé avec cibles d'entraînement autorisées (ex. OWASP Juice Shop) et évaluation SOC.", "Prochaine étape"],
                ["Phase 3 — Déploiement Progressif", "Mise à l'essai encadrée avec l'ANC de Djibouti et des entreprises volontaires (grandes structures et PME) sous cadre légal autorisé.", "À planifier après pilote"],
            ],
            [4.2 * cm, 9.6 * cm, 3.2 * cm],
            styles,
        )
    )
    story.append(Spacer(1, 10))
    story.append(
        make_callout(
            "<b>Conclusion :</b> CyberSentinel AI pose les bases d'une capacité de cybersécurité offensive, "
            "défensive (SOC) et d'analyse de risques <b>autonome, accessible et 100 % souveraine</b>, "
            "directement adaptée aux ambitions numériques de Djibouti et de ses organisations.",
            styles,
        )
    )

    doc.build(story, onFirstPage=draw_cover_and_chrome, onLaterPages=draw_cover_and_chrome)
    print(f"PDF generated: {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
