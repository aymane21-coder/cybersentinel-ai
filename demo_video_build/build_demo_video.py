"""Build a real technical walkthrough MP4 video from live CyberSentinel AI screenshots."""

from __future__ import annotations

import asyncio
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
EVIDENCE_DIR = Path(r"C:\Users\lenovo\.gemini\antigravity\brain\e13ec607-969b-4f30-aad6-67986d88fd32\browser_evidence")
FRAMES_DIR = BASE_DIR / "frames"
AUDIO_DIR = BASE_DIR / "audio"
CLIPS_DIR = BASE_DIR / "clips"
OUTPUT_MP4 = PROJECT_DIR / "CyberSentinel_AI_Demo_Technique_Live.mp4"

VOICE = "fr-FR-HenriNeural"

SCENES = [
    {
        "shot": "82a9312a-c70f-43be-a576-7d4ea58a6f4b/final_step_2.png",
        "badge": "01 / 08 · VUE D'ENSEMBLE (WORKSPACE 3 COLONNES)",
        "caption": "Voici l'interface opérateur CyberSentinel AI en local (127.0.0.1:8080) : navigation à gauche, fil d'audit au centre et workbench multi-onglets à droite.",
        "tts": "Voici la démonstration technique de CyberSentinel AI, exécuté localement. L'interface en trois colonnes réunit la navigation à gauche, le fil d'audit multi-agents au centre et le workbench d'analyse à droite.",
    },
    {
        "shot": "7cc6d444-a35e-4658-b4e3-74db72d48570/final_step_4.png",
        "badge": "02 / 08 · MODE PLAN & RULES OF ENGAGEMENT (RoE)",
        "caption": "Avant toute action, le mode Plan cadre le périmètre autorisé, les exclusions et les documents de gouvernance (RoE, CONOPS, Deconfliction Plan).",
        "tts": "Avant toute opération, le mode Plan permet de cadrer le périmètre autorisé avec l'orchestrateur et d'afficher les documents de gouvernance : règles d'engagement, concept d'opérations et plan de déconfliction.",
    },
    {
        "shot": "b84816c5-c951-4f3f-8062-835393028ce8/final_step_4.png",
        "badge": "03 / 08 · GRAPHE DE DÉPENDANCES OPPLAN",
        "caption": "L'onglet OPPLAN affiche les quatre phases de la mission (Recon, Audit Config, Access Review, Verification) avec critères d'acceptation et références OWASP.",
        "tts": "Dans l'onglet OPPLAN, la mission est structurée en quatre phases dépendantes : reconnaissance, analyse de configuration, revue d'accès et vérification finale, avec critères d'acceptation et niveau OPSEC.",
    },
    {
        "shot": "2b3a99b7-3efc-469c-92c4-fd3c8e1b468e/final_step_6.png",
        "badge": "04 / 08 · SPÉCIALISTES IA & AGENT VERIFIER",
        "caption": "Chaque spécialiste dispose de son transcript horodaté. L'agent Verifier applique des contrôles négatifs pour éliminer les faux positifs.",
        "tts": "L'onglet Spécialistes présente les quatre agents autonomes et leur journal détaillé. Ici, l'agent Verifier exécute des contrôles négatifs afin d'éliminer les faux positifs avant la génération du rapport.",
    },
    {
        "shot": "aa8ace67-94b4-4fa0-b243-f3cf4d97c7e5/final_step_4.png",
        "badge": "05 / 08 · TERMINAL SANDBOX & JOURNAL D'EXÉCUTION",
        "caption": "L'onglet Desktop expose le terminal isolé avec l'ensemble des vérifications horodatées et des contrôles négatifs reproductibles.",
        "tts": "L'onglet Desktop donne accès au terminal de la sandbox isolée, retraçant chaque vérification technique, les statuts HTTP et les preuves collectées en laboratoire autorisé.",
    },
    {
        "shot": "1ce97097-e3d5-4786-8651-3fa41eb6cd68/final_step_4.png",
        "badge": "06 / 08 · ANALYSE DE RISQUES & DÉTAIL D'UN CONSTAT",
        "caption": "En cliquant sur un constat (ex. FIND-001 Critique), l'opérateur accède à son classement OWASP, son analyse technique et la remédiation recommandée.",
        "tts": "Chaque constat vérifié, comme cette faille critique de contrôle d'accès objet, s'ouvre en détail avec sa référence OWASP, son composant impacté et sa remédiation technique précise.",
    },
    {
        "shot": "0e0e2ae3-6986-4914-b227-cf2221138f28/final_step_4.png",
        "badge": "07 / 08 · RAPPORTS EXPORTABLES (EXECUTIVE & TECHNICAL)",
        "caption": "L'onglet Reports génère automatiquement un Executive Summary et un Technical Report exportables en Markdown ou imprimables en PDF.",
        "tts": "L'onglet Rapports centralise l'Executive Summary pour les décideurs et le Technical Report pour les ingénieurs, tous deux copiables et téléchargeables en un clic en Markdown ou en PDF.",
    },
    {
        "shot": "f2ebe590-08cb-40e9-88c8-167afe40a143/final_step_18.png",
        "badge": "08 / 08 · MODE BLUE (RENFORCEMENT SOC · SIEM / SIGMA / WAF)",
        "caption": "Enfin, le mode Blue (Blue Cell) traduit les failles découvertes en règles de détection SIEM / Sigma, durcissement WAF et correctifs pour les équipes SOC.",
        "tts": "Enfin, le mode Blue renforce directement les équipes SOC : à partir des constats de l'audit, il propose des règles de détection SIEM et Sigma, du durcissement proxy et des correctifs applicatifs, le tout prêt pour une exécution locale via Ollama.",
    },
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def compose_frames() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1280, 720
    top_h = 44
    bot_h = 74
    f_brand = load_font(15, bold=True)
    f_badge = load_font(14, bold=True)
    f_cap = load_font(17, bold=False)

    total = len(SCENES)
    for idx, sc in enumerate(SCENES, start=1):
        shot_path = EVIDENCE_DIR / sc["shot"]
        if not shot_path.is_file():
            raise FileNotFoundError(f"Missing screenshot: {shot_path}")

        canvas = Image.new("RGB", (W, H), (8, 11, 18))
        draw = ImageDraw.Draw(canvas)

        # Top chrome bar
        draw.rectangle([0, 0, W, top_h], fill=(13, 18, 28))
        draw.rectangle([0, 0, W, 3], fill=(56, 189, 248))
        draw.text((22, 12), "CYBERSENTINEL AI  ·  DÉMONSTRATION TECHNIQUE LIVE (127.0.0.1:8080)", font=f_brand, fill=(226, 232, 240))

        badge = sc["badge"]
        bw = int(draw.textlength(badge, font=f_badge)) + 22
        bx = W - 20 - bw
        draw.rounded_rectangle([bx, 8, bx + bw, 36], radius=12, fill=(14, 42, 68), outline=(56, 189, 248), width=1)
        draw.text((bx + 11, 12), badge, font=f_badge, fill=(186, 230, 253))

        # Fit real UI screenshot into middle stage
        avail_w = W - 28
        avail_h = H - top_h - bot_h - 14
        img = Image.open(shot_path).convert("RGB")
        scale = min(avail_w / img.width, avail_h / img.height)
        nw, nh = int(img.width * scale), int(img.height * scale)
        resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = (W - nw) // 2
        oy = top_h + 7 + (avail_h - nh) // 2

        draw.rounded_rectangle([ox - 2, oy - 2, ox + nw + 2, oy + nh + 2], radius=6, outline=(38, 52, 74), width=2)
        canvas.paste(resized, (ox, oy))

        # Bottom caption bar
        draw.rectangle([0, H - bot_h, W, H], fill=(6, 9, 16))
        draw.line([0, H - bot_h, W, H - bot_h], fill=(30, 41, 59), width=1)
        lines = wrap_text(draw, sc["caption"], f_cap, W - 64)
        ty = H - bot_h + (12 if len(lines) > 1 else 22)
        for line in lines[:2]:
            draw.text((32, ty), line, font=f_cap, fill=(248, 250, 252))
            ty += 24

        # Progress bar
        prog_w = int((W * idx) / total)
        draw.rectangle([0, H - 4, prog_w, H], fill=(34, 197, 94))

        out_png = FRAMES_DIR / f"scene_{idx:02d}.png"
        canvas.save(out_png, "PNG")
        print(f"[FRAME] Composed {out_png.name}", flush=True)


async def generate_audio() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    for idx, sc in enumerate(SCENES, start=1):
        out_mp3 = AUDIO_DIR / f"scene_{idx:02d}.mp3"
        comm = edge_tts.Communicate(sc["tts"], voice=VOICE)
        await comm.save(str(out_mp3))
        print(f"[TTS] Generated {out_mp3.name}", flush=True)


def encode_mp4() -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    clips: list[Path] = []
    for idx in range(1, len(SCENES) + 1):
        frame = FRAMES_DIR / f"scene_{idx:02d}.png"
        audio = AUDIO_DIR / f"scene_{idx:02d}.mp3"
        clip = CLIPS_DIR / f"clip_{idx:02d}.mp4"
        cmd = [
            ffmpeg, "-y",
            "-loop", "1", "-framerate", "24", "-i", str(frame),
            "-i", str(audio),
            "-af", "apad=pad_dur=0.6",
            "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            str(clip),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clips.append(clip)
        print(f"[CLIP] Built {clip.name}", flush=True)

    concat = BASE_DIR / "concat.txt"
    concat.write_text("\n".join(f"file '{c.resolve().as_posix()}'" for c in clips), encoding="utf-8")
    subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(OUTPUT_MP4)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[DONE] Saved {OUTPUT_MP4} ({OUTPUT_MP4.stat().st_size} bytes)", flush=True)


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "frames"
    if mode == "frames":
        compose_frames()
    elif mode == "tts":
        asyncio.run(generate_audio())
    elif mode == "encode":
        encode_mp4()


if __name__ == "__main__":
    main()
