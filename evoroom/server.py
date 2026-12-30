"""Local HTTP server for EvoRoom v0 dual-camera 3D playroom."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import threading

from .world import LAYOUTS, make_layout, snapshot, step_episode, save_replay, frame_sha
from .vision import MODEL_ARMS, VisionEngine, format_episode_history

STATIC_DIR = Path(__file__).parent / "static"
REPLAY_DIR = Path("runs/evoroom-replays")


class RoomApp:
    def __init__(self, vision: VisionEngine | None = None):
        self.lock = threading.Lock()
        self.ep = make_layout("practice-1")
        self.vision = vision or VisionEngine()
        self.frame_history = []

    def reset(self, layout_id: str) -> dict:
        with self.lock:
            self.ep = make_layout(layout_id)
            self.frame_history.clear()
            return {"state": snapshot(self.ep)}

    def step(self, raw_action: str, meta: dict | None = None) -> dict:
        with self.lock:
            res = step_episode(self.ep, raw_action, meta=meta)
            if self.ep.done and self.ep.split != "protected":
                path = save_replay(self.ep, REPLAY_DIR)
                res["saved_replay"] = path.name
            return res

    def vision_step(
        self,
        image_data: str,
        max_new_tokens: int = 12,
        mentor_tip: str = "",
        model_arm: str = "stock",
    ) -> dict:
        with self.lock:
            if self.ep.done:
                return {"ok": False, "feedback": "Episode already ended.", "state": snapshot(self.ep)}
            img, blob = self.vision.decode_image(image_data)
            episode_history = format_episode_history(self.ep.trace)
            prior_images = tuple(self.frame_history)
            v = self.vision.act(
                img,
                self.ep.goal_text,
                last_feedback=self.ep.last_feedback,
                holding=self.ep.agent.holding,
                max_new_tokens=max_new_tokens,
                mentor_tip=mentor_tip,
                model_arm=model_arm,
                episode_history=episode_history,
                prior_images=prior_images,
            )
            v["episode_history_steps"] = len(self.ep.trace)
            v["frame_sha256"] = frame_sha(blob)
            action = v.get("action", v["text"])
            res = step_episode(self.ep, action, meta=v)
            self.frame_history.append(img.copy())
            del self.frame_history[:-2]
            res["vision"] = v
            if self.ep.done and self.ep.split != "protected":
                path = save_replay(self.ep, REPLAY_DIR)
                res["saved_replay"] = path.name
            return res

    def list_replays(self) -> list[str]:
        if not REPLAY_DIR.exists():
            return []
        return sorted((p.name for p in REPLAY_DIR.glob("*.json")), reverse=True)[:30]

    def load_replay(self, name: str) -> dict:
        safe = Path(name).name
        p = REPLAY_DIR / safe
        if not p.is_file():
            raise FileNotFoundError(safe)
        return json.loads(p.read_text(encoding="utf8"))


def make_handler(app: RoomApp):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, body: bytes, content_type: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code: int, payload: dict) -> None:
            self._send(code, json.dumps(payload).encode("utf8"), "application/json")

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                html = (STATIC_DIR / "index.html").read_bytes()
                return self._send(200, html, "text/html; charset=utf-8")
            if path == "/api/state":
                with app.lock:
                    return self._json(200, {"state": snapshot(app.ep), "layouts": list(LAYOUTS)})
            if path == "/api/replays":
                return self._json(200, {"replays": app.list_replays()})
            if path.startswith("/api/replay/"):
                try:
                    data = app.load_replay(path.removeprefix("/api/replay/"))
                    return self._json(200, data)
                except FileNotFoundError:
                    return self._json(404, {"error": "Replay not found"})
            return self._json(404, {"error": "Not found"})

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw.decode("utf8"))
            except json.JSONDecodeError:
                return self._json(400, {"error": "Invalid JSON"})
            path = urlparse(self.path).path
            try:
                if path == "/api/reset":
                    return self._json(200, app.reset(body.get("layout_id", "practice-1")))
                if path == "/api/step":
                    return self._json(200, app.step(body.get("action", "")))
                if path == "/api/save":
                    with app.lock:
                        if app.ep.split == "protected":
                            return self._json(403, {"error": "Protected episodes are not saved as replays"})
                        p = save_replay(app.ep, REPLAY_DIR)
                        return self._json(200, {"saved_replay": p.name})
                if path == "/api/vision_step":
                    mentor_tip = body.get("mentor_tip", "")
                    if not isinstance(mentor_tip, str) or len(mentor_tip) > 1000:
                        return self._json(400, {"error": "mentor_tip must be text no longer than 1000 characters"})
                    model_arm = body.get("model_arm", "stock")
                    if model_arm not in MODEL_ARMS:
                        return self._json(400, {"error": "Unknown model_arm"})
                    return self._json(200, app.vision_step(
                        body.get("image", ""),
                        int(body.get("max_new_tokens", 12)),
                        mentor_tip=mentor_tip,
                        model_arm=model_arm,
                    ))
                return self._json(404, {"error": "Not found"})
            except Exception as exc:
                return self._json(500, {"error": str(exc)})

        def log_message(self, fmt: str, *args) -> None:
            pass

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    app = RoomApp()
    server = ThreadingHTTPServer((host, port), make_handler(app))
    print(f"EvoRoom v0 listening at http://{host}:{port}", flush=True)
    server.serve_forever()
