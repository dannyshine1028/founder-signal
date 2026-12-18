"""Run the Learn2Decide browser app and local session API."""

import argparse
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
from threading import Lock

from learning import ModelError, Session, course_public, health
from explorer import analyze as analyze_exploration, approve as approve_exploration, public_sample


ROOT = Path(__file__).resolve().parent
SESSIONS = {}
EXPLORATIONS = {}
STORE_LOCK = Lock()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "web"), **kwargs)

    def reply(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def list_directory(self, path):
        self.send_error(404)

    def do_GET(self):
        if self.path == "/api/course":
            return self.reply(course_public())
        if self.path == "/api/health":
            return self.reply(health())
        if self.path == "/api/explorer":
            return self.reply(public_sample())
        if self.path.startswith("/api/explorer/context/"):
            identifier = self.path.rsplit("/", 1)[-1]
            with STORE_LOCK:
                entry = EXPLORATIONS.get(identifier)
                approved = entry.get("approved") if entry else None
            if not approved:
                return self.reply({"error":"Approved exploration plan is unavailable. Return to the explorer to create a new plan."}, 404)
            return self.reply(approved)
        if self.path.startswith("/api/"):
            return self.reply({"error":"Unknown route."}, 404)
        return super().do_GET()

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65536:
                raise ValueError("Invalid request size.")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Provide a JSON object.")
            if self.path == "/api/explorer/analyze":
                result = analyze_exploration(payload)
                identifier = secrets.token_urlsafe(20)
                with STORE_LOCK:
                    EXPLORATIONS[identifier] = {"result":result, "approved":None}
                return self.reply({"id":identifier, **result})
            if self.path == "/api/explorer/approve":
                with STORE_LOCK:
                    entry = EXPLORATIONS.get(payload.get("id"))
                    if not entry:
                        return self.reply({"error":"Exploration plan expired. Analyze again."}, 404)
                    approved = approve_exploration(entry["result"],payload)
                    entry["approved"] = approved
                return self.reply({**approved,"lab_url":"/?exploration="+payload["id"]})
            if self.path == "/api/session":
                exploration = None
                if payload.get("exploration"):
                    with STORE_LOCK:
                        entry = EXPLORATIONS.get(payload["exploration"])
                        exploration = entry.get("approved") if entry else None
                    if not exploration:
                        raise ValueError("Approved exploration plan is unavailable. Start a new plan or open the pricing lab directly.")
                session = Session(payload.get("mode"),exploration)
                identifier = secrets.token_urlsafe(20)
                with STORE_LOCK:
                    SESSIONS[identifier] = (session, Lock())
                return self.reply({"id":identifier, **session.snapshot()})
            parts = self.path.split("/")
            if len(parts) != 5 or parts[1:3] != ["api", "session"]:
                return self.reply({"error":"Unknown route."}, 404)
            with STORE_LOCK:
                found = SESSIONS.get(parts[3])
            if not found:
                return self.reply({"error":"Session expired or missing. Start a new study session."}, 404)
            session, lock = found
            with lock:
                action = parts[4]
                if action == "diagnostic":
                    session.submit_diagnostic(payload.get("answers"))
                elif action == "practice":
                    session.practice(payload.get("concept"), payload.get("answer"))
                elif action == "start-assessment":
                    session.start_assessment()
                elif action == "assessment":
                    session.submit_assessment(payload.get("answers"))
                elif action == "decision":
                    session.submit_decision(payload)
                elif action == "export":
                    return self.reply({"markdown":session.export()})
                else:
                    return self.reply({"error":"Unknown action."}, 404)
                return self.reply(session.snapshot())
        except (ValueError, TypeError, UnicodeError) as exc:
            self.reply({"error":str(exc)}, 400)
        except ModelError as exc:
            self.reply({"error":str(exc)}, 503)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8095)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Learn2Decide running at http://127.0.0.1:{args.port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
