"""CyberSentinel AI — Local Web Server & API (zero external dependencies)."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from agents import (
    build_default_engagement,
    generate_executive_report,
    generate_technical_report,
    handle_blue_message,
    handle_plan_message,
    load_engagement,
    run_multi_agent_audit,
    save_engagement,
)
from ollama_client import DEFAULT_OLLAMA_URL, check_ollama

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


class CyberSentinelHandler(BaseHTTPRequestHandler):
    server_version = "CyberSentinel-Local/1.0"

    def log_message(self, format: str, *args: object) -> None:
        sys.stdout.write(f"[HTTP] {self.address_string()} - {format % args}\n")
        sys.stdout.flush()

    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_text(self, content: str, content_type: str = "text/markdown; charset=utf-8", filename: str | None = None) -> None:
        data = content.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {}

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/status":
            ollama = check_ollama(DEFAULT_OLLAMA_URL)
            state = load_engagement()
            self._send_json(
                {
                    "app": "CyberSentinel AI",
                    "version": "1.0.0",
                    "ollama": ollama,
                    "active_model": state.get("active_model"),
                    "llm_mode": state.get("llm_mode"),
                }
            )
            return

        if path == "/api/engagement":
            state = load_engagement()
            state["reports"] = {
                "executive": generate_executive_report(state),
                "technical": generate_technical_report(state),
            }
            self._send_json(state)
            return

        if path == "/api/report/executive":
            state = load_engagement()
            self._send_text(generate_executive_report(state), filename="executive-summary.md")
            return

        if path == "/api/report/technical":
            state = load_engagement()
            self._send_text(generate_technical_report(state), filename="technical-report.md")
            return

        # Serve static frontend files
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (STATIC_DIR / rel).resolve()
        if not str(file_path).startswith(str(STATIC_DIR.resolve())) or not file_path.is_file():
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        mime, _ = mimetypes.guess_type(str(file_path))
        content_type = mime or "application/octet-stream"
        if content_type.startswith(("text/", "application/javascript")):
            content_type = f"{content_type}; charset=utf-8"
        raw = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._read_json_body()

        if path == "/api/plan/chat":
            msg = str(body.get("message", "")).strip()
            if not msg:
                self._send_json({"error": "Message requis"}, status=HTTPStatus.BAD_REQUEST)
                return
            result = handle_plan_message(msg, model=body.get("model"))
            result["state"]["reports"] = {
                "executive": generate_executive_report(result["state"]),
                "technical": generate_technical_report(result["state"]),
            }
            self._send_json(result)
            return

        if path == "/api/blue/chat":
            msg = str(body.get("message", "")).strip()
            if not msg:
                self._send_json({"error": "Message requis"}, status=HTTPStatus.BAD_REQUEST)
                return
            result = handle_blue_message(msg, model=body.get("model"))
            self._send_json(result)
            return

        if path == "/api/audit/run":
            result = run_multi_agent_audit(target=body.get("target"), model=body.get("model"))
            result["state"]["reports"] = {
                "executive": generate_executive_report(result["state"]),
                "technical": generate_technical_report(result["state"]),
            }
            self._send_json(result)
            return

        if path == "/api/engagement/reset":
            state = build_default_engagement()
            save_engagement(state)
            state["reports"] = {
                "executive": generate_executive_report(state),
                "technical": generate_technical_report(state),
            }
            self._send_json({"ok": True, "state": state})
            return

        self._send_json({"error": "Endpoint inconnu"}, status=HTTPStatus.NOT_FOUND)


def main() -> None:
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer((host, port), CyberSentinelHandler)
    print(f"CyberSentinel AI running at http://{host}:{port}")
    print(f"Ollama target URL: {DEFAULT_OLLAMA_URL}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down CyberSentinel AI...")
        server.server_close()


if __name__ == "__main__":
    main()
