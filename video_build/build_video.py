"""Generate French neural voiceover via edge-tts and assemble HD MP4 via ffmpeg."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
SLIDES_PATH = BASE_DIR / "slides.json"
FRAMES_DIR = BASE_DIR / "frames"
AUDIO_DIR = BASE_DIR / "audio"
CLIPS_DIR = BASE_DIR / "clips"
OUTPUT_MP4 = PROJECT_DIR / "CyberSentinel_AI_RedTeam_Presentation.mp4"

VOICE = "fr-FR-HenriNeural"
RATE = "+0%"


async def generate_all_audio(slides: list[dict]) -> list[Path]:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for idx, s in enumerate(slides, start=1):
        out_mp3 = AUDIO_DIR / f"slide_{idx:02d}.mp3"
        communicate = edge_tts.Communicate(s["tts"], voice=VOICE, rate=RATE)
        await communicate.save(str(out_mp3))
        paths.append(out_mp3)
        print(f"[TTS] Generated {out_mp3.name}", flush=True)
    return paths


def assemble_video(slides: list[dict], audio_paths: list[Path]) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    clip_paths: list[Path] = []

    for idx, audio_path in enumerate(audio_paths, start=1):
        frame_path = FRAMES_DIR / f"slide_{idx:02d}.png"
        clip_path = CLIPS_DIR / f"clip_{idx:02d}.mp4"
        if not frame_path.is_file():
            raise FileNotFoundError(f"Missing slide image: {frame_path}")

        # Add 0.7s trailing silence so every sentence finishes cleanly before switching slide
        cmd = [
            ffmpeg,
            "-y",
            "-loop", "1",
            "-framerate", "24",
            "-i", str(frame_path),
            "-i", str(audio_path),
            "-af", "apad=pad_dur=0.7",
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-shortest",
            "-movflags", "+faststart",
            str(clip_path),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clip_paths.append(clip_path)
        print(f"[CLIP] Built {clip_path.name}", flush=True)

    concat_file = BASE_DIR / "concat.txt"
    concat_lines = [f"file '{p.resolve().as_posix()}'" for p in clip_paths]
    concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

    cmd_concat = [
        ffmpeg,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(OUTPUT_MP4),
    ]
    subprocess.run(cmd_concat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[DONE] Final video saved to: {OUTPUT_MP4} ({OUTPUT_MP4.stat().st_size} bytes)", flush=True)


def main() -> None:
    slides = json.loads(SLIDES_PATH.read_text(encoding="utf-8"))
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"

    if mode in ("tts", "all"):
        audio_paths = asyncio.run(generate_all_audio(slides))
    else:
        audio_paths = [AUDIO_DIR / f"slide_{idx:02d}.mp3" for idx in range(1, len(slides) + 1)]

    if mode in ("encode", "all"):
        assemble_video(slides, audio_paths)


if __name__ == "__main__":
    main()
