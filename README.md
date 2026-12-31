# CyberSentinel AI — Prototype Local Multi-Agents (Master 2 Cybersécurité)

Prototype local d'audit de cybersécurité défensive à architecture multi-agents, **100 % local et gratuit** (Python standard + SQLite + intégration native **Ollama**).

## Fonctionnalités
- **Workspace 3 colonnes en mode sombre** :
  - **Mode Plan** : cadrage du périmètre avec l'agent Orchestrateur + documents de gouvernance (*Rules of Engagement*, *Concept of Operations*, *Deconfliction Plan*).
  - **Mode Audit** : exécution multi-agents rejouable en direct (`Rejouer la démo` / `Lancer l'audit IA`) avec 4 agents spécialisés (*Recon*, *Audit Config*, *Access Review*, *Verifier*).
  - **Mode Blue** : assistant défensif *Blue Cell* pour générer des règles SIEM/Sigma, du durcissement Nginx et des correctifs applicatifs.
  - **Workbench multi-onglets** : *Summary*, graphe de dépendances *OPPLAN*, transcripts des *Specialists*, *Sandbox Terminal*, *Rapports* (*Executive Summary* & *Technical Report* téléchargeables en `.md` ou imprimables en PDF) et *Docs RoE*.
- **Connexion native à Ollama** : détecte automatiquement les modèles installés sur `http://127.0.0.1:11434` (ex. `qwen3:8b`, `qwen2.5-coder:7b`, `llama3.2`) et bascule proprement en **Mode Démo Hors-Ligne** si Ollama n'est pas lancé.
- **Zéro dépendance externe** : fonctionne directement avec Python 3 (`http.server`, `sqlite3`, `urllib`).

## Démarrage rapide (Windows PowerShell)

```powershell
cd C:\Users\lenovo\.gemini\antigravity\scratch\cybersentinel-ai
python server.py
```

Puis ouvre ton navigateur sur : **http://127.0.0.1:8080**

## Activer l'IA 100 % locale avec Ollama (optionnel)

1. Installer [Ollama](https://ollama.com/download).
2. Télécharger un modèle léger adapté à un PC portable (8 à 16 Go RAM) :
   ```powershell
   ollama pull qwen3:8b
   ```
   *(ou `ollama pull qwen3:4b` si tu as 8 Go de RAM)*
3. Lancer Ollama, puis cliquer sur le bouton **↻** en haut à droite de l'interface CyberSentinel AI : le badge passe au vert (`Ollama : Connecté`).
