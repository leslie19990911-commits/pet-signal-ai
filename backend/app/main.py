import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from backend.app import database
from backend.app.ai_report import generate_reports
from backend.app.risk_engine import analyze_risk


ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"


def _json_response(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json(handler):
    length = int(handler.headers.get("Content-Length") or 0)
    raw = handler.rfile.read(length).decode("utf-8")
    return json.loads(raw or "{}")


class PetSignalHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/api/health":
            return _json_response(self, 200, {"ok": True})

        if path == "/api/ai-status":
            return _json_response(
                self,
                200,
                {
                    "enabled": bool(os.getenv("PET_SIGNAL_AI_API_KEY", "").strip()),
                    "model": os.getenv("PET_SIGNAL_AI_MODEL", "deepseek-chat"),
                },
            )

        if path == "/api/pets":
            return _json_response(self, 200, {"pets": database.list_pets()})

        if path == "/api/records":
            pet_id = int(query.get("pet_id", ["0"])[0] or 0)
            return _json_response(self, 200, {"records": database.get_records(pet_id)})

        if path == "/":
            path = "/index.html"
        file_path = (FRONTEND / path.lstrip("/")).resolve()
        if FRONTEND.resolve() not in file_path.parents and file_path != FRONTEND.resolve():
            self.send_error(403)
            return
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404)
            return

        content_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".svg": "image/svg+xml",
        }
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_types.get(file_path.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            data = _read_json(self)
            if parsed.path == "/api/pets":
                if not data.get("name"):
                    return _json_response(self, 400, {"error": "请填写宠物名"})
                return _json_response(self, 201, {"pet": database.create_pet(data)})

            if parsed.path == "/api/records":
                pet = database.get_pet(int(data["pet_id"]))
                if not pet:
                    return _json_response(self, 404, {"error": "宠物档案不存在"})
                history = list(reversed(database.get_records(pet["id"], limit=7)))
                today = {
                    "record_date": data["record_date"],
                    "food": data["food"],
                    "water": data["water"],
                    "litter_count": int(data["litter_count"]),
                    "urine_size": data["urine_size"],
                    "energy": data["energy"],
                    "vomit": data["vomit"],
                    "note": data.get("note", ""),
                }
                risk = analyze_risk(pet, history, today)
                reports = generate_reports(pet, history, today, risk)
                record = database.create_record(data, risk, reports["daily_report"], reports["doctor_report"])
                record["report_source"] = reports["source"]
                return _json_response(self, 201, {"record": record})

            return _json_response(self, 404, {"error": "接口不存在"})
        except Exception as exc:
            return _json_response(self, 500, {"error": str(exc)})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path.startswith("/api/pets/"):
                pet_id = int(parsed.path.rsplit("/", 1)[1])
                deleted = database.delete_pet(pet_id)
                if not deleted:
                    return _json_response(self, 404, {"error": "宠物档案不存在"})
                return _json_response(self, 200, {"ok": True})
            return _json_response(self, 404, {"error": "接口不存在"})
        except Exception as exc:
            return _json_response(self, 500, {"error": str(exc)})


def run(host="127.0.0.1", port=8765):
    host = os.getenv("PET_SIGNAL_HOST", host)
    port = int(os.getenv("PET_SIGNAL_PORT", port))
    database.init_db()
    server = ThreadingHTTPServer((host, port), PetSignalHandler)
    print(f"PetSignal local MVP running at http://{host}:{port}")
    print("AI key env: PET_SIGNAL_AI_API_KEY")
    server.serve_forever()


if __name__ == "__main__":
    run()
