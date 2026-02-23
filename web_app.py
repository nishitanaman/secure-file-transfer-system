"""
Web interface for Secure File Transfer System.
Provides browser-based authentication and file uploads using Python stdlib only.
"""

import cgi
import html
import os
import secrets
from datetime import datetime
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from auth import PasswordManager
from logger_utils import TransferLogger


HOST = "0.0.0.0"
PORT = 8000
CREDENTIALS_FILE = "server_credentials.bin"
RECEIVE_DIR = "received_files"
MAX_CONTENT_LENGTH = 50 * 1024 * 1024

password_manager = PasswordManager()
logger = TransferLogger()
sessions: dict[str, dict[str, str]] = {}


def ensure_app_setup() -> None:
    Path(RECEIVE_DIR).mkdir(parents=True, exist_ok=True)
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(
            "Missing server_credentials.bin. Run server.py once to create credentials first."
        )


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def render_page(title: str, content: str) -> bytes:
    return f"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="/static/styles.css" />
</head>
<body>
  <header class="topbar">
    <h1>🔒 Secure File Transfer</h1>
    <a class="button muted" href="/logout">Logout</a>
  </header>
  <main class="container">
    {content}
  </main>
</body>
</html>
""".encode("utf-8")


class WebHandler(BaseHTTPRequestHandler):
    server_version = "SecureFileTransferWeb/1.0"

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self.redirect("/dashboard" if self.session_id() in sessions else "/login")
        if path == "/login":
            return self.respond_html(self.login_form())
        if path == "/dashboard":
            return self.handle_dashboard()
        if path == "/logout":
            return self.handle_logout()
        if path == "/static/styles.css":
            return self.serve_css()

        self.send_error(404, "Not found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/login":
            return self.handle_login()
        if path == "/upload":
            return self.handle_upload()
        self.send_error(404, "Not found")

    def session_id(self) -> str | None:
        raw_cookie = self.headers.get("Cookie")
        if not raw_cookie:
            return None
        jar = cookies.SimpleCookie()
        jar.load(raw_cookie)
        morsel = jar.get("session_id")
        return morsel.value if morsel else None

    def authenticated(self) -> bool:
        sid = self.session_id()
        return bool(sid and sid in sessions)

    def set_session_cookie(self, sid: str) -> None:
        self.send_header("Set-Cookie", f"session_id={sid}; HttpOnly; SameSite=Lax; Path=/")

    def clear_session_cookie(self) -> None:
        self.send_header("Set-Cookie", "session_id=; Max-Age=0; HttpOnly; SameSite=Lax; Path=/")

    def respond_html(self, body: str, status: int = 200, extra_headers: list[tuple[str, str]] | None = None):
        payload = render_page("Secure File Transfer", body)
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        if extra_headers:
            for key, value in extra_headers:
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(payload)

    def redirect(self, location: str, headers: list[tuple[str, str]] | None = None):
        self.send_response(302)
        self.send_header("Location", location)
        if headers:
            for key, value in headers:
                self.send_header(key, value)
        self.end_headers()

    def parse_form_urlencoded(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0"))
        raw_data = self.rfile.read(length).decode("utf-8")
        parsed = parse_qs(raw_data)
        return {key: values[0] for key, values in parsed.items()}

    def login_form(self, error_message: str = "") -> str:
        alert = f'<div class="flash error">{escape(error_message)}</div>' if error_message else ""
        return f"""
<section class="card auth-card">
  {alert}
  <h2>Web Login</h2>
  <p>Authenticate with the same password used by <code>server.py</code>.</p>
  <form method="post" action="/login" class="form-grid">
    <label for="password">Password</label>
    <input id="password" name="password" type="password" required />
    <button class="button" type="submit">Login</button>
  </form>
</section>
"""

    def handle_login(self):
        form = self.parse_form_urlencoded()
        password = form.get("password", "")
        client_ip = self.client_address[0]

        try:
            hashed, salt = password_manager.load_credentials(CREDENTIALS_FILE)
            if password_manager.verify_password(password, hashed, salt):
                sid = secrets.token_urlsafe(24)
                sessions[sid] = {"login_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                logger.log_authentication(client_ip, "AUTH_SUCCESS", "Web login success")
                return self.redirect("/dashboard", headers=[(
                    "Set-Cookie", f"session_id={sid}; HttpOnly; SameSite=Lax; Path=/"
                )])

            logger.log_authentication(client_ip, "AUTH_FAILED", "Web login wrong password")
            return self.respond_html(self.login_form("Authentication failed. Please try again."), status=401)
        except Exception as exc:
            logger.log_error(f"Web authentication error: {exc}", client_ip)
            return self.respond_html(self.login_form("Authentication service unavailable."), status=500)

    def handle_logout(self):
        sid = self.session_id()
        if sid:
            sessions.pop(sid, None)
        return self.redirect("/login", headers=[(
            "Set-Cookie", "session_id=; Max-Age=0; HttpOnly; SameSite=Lax; Path=/"
        )])

    def handle_dashboard(self):
        if not self.authenticated():
            return self.redirect("/login")

        sid = self.session_id()
        login_time = sessions.get(sid, {}).get("login_time", "-")
        summary = logger.get_transfer_summary()

        file_rows = []
        files = sorted(Path(RECEIVE_DIR).glob("*"), key=lambda item: item.stat().st_mtime, reverse=True)
        for file in files[:25]:
            file_rows.append(
                f"<tr><td>{escape(file.name)}</td><td>{file.stat().st_size / 1024:.2f}</td>"
                f"<td>{datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}</td></tr>"
            )

        table_body = "\n".join(file_rows) if file_rows else "<tr><td colspan='3'>No files uploaded yet.</td></tr>"
        content = f"""
<section class="grid stats-grid">
  <article class="card"><h3>Total Transfers</h3><p class="metric">{summary.get('total_transfers', 0)}</p></article>
  <article class="card"><h3>Successful</h3><p class="metric success">{summary.get('successful', 0)}</p></article>
  <article class="card"><h3>Failed</h3><p class="metric error">{summary.get('failed', 0)}</p></article>
  <article class="card"><h3>Data Volume</h3><p class="metric">{summary.get('total_size_kb', 0):.2f} KB</p></article>
</section>

<section class="card">
  <h2>Upload Files</h2>
  <p>Max request size: {MAX_CONTENT_LENGTH // (1024 * 1024)} MB.</p>
  <form method="post" action="/upload" enctype="multipart/form-data" class="form-grid">
    <label for="files">Choose files</label>
    <input id="files" name="files" type="file" multiple required />
    <button class="button" type="submit">Upload</button>
  </form>
  <p class="muted">Logged in since: {escape(login_time)}</p>
</section>

<section class="card">
  <h2>Recent Received Files</h2>
  <table>
    <thead><tr><th>Filename</th><th>Size (KB)</th><th>Last Modified</th></tr></thead>
    <tbody>{table_body}</tbody>
  </table>
</section>
"""
        return self.respond_html(content)

    def handle_upload(self):
        if not self.authenticated():
            return self.redirect("/login")

        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length > MAX_CONTENT_LENGTH:
            return self.respond_html("<section class='card'><div class='flash error'>Request too large.</div></section>", status=413)

        form_data = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={
                "REQUEST_METHOD": "POST",
                "CONTENT_TYPE": self.headers.get("Content-Type"),
            },
        )

        uploaded = form_data["files"] if "files" in form_data else []
        if not isinstance(uploaded, list):
            uploaded = [uploaded]

        success_count = 0
        failure_count = 0
        client_ip = self.client_address[0]

        for item in uploaded:
            filename = secure_filename(item.filename or "")
            if not filename or not item.file:
                continue

            output_path = Path(RECEIVE_DIR) / filename
            try:
                with open(output_path, "wb") as handle:
                    handle.write(item.file.read())

                file_size = output_path.stat().st_size
                logger.log_transfer(filename, file_size, client_ip, "SUCCESS", "Uploaded via web UI")
                success_count += 1
            except Exception as exc:
                failure_count += 1
                logger.log_transfer(filename, 0, client_ip, "FAILED", f"Web upload error: {exc}")

        notice = (
            f"<section class='card'><div class='flash success'>Uploaded {success_count} file(s).</div>"
            f"<div class='flash error'>Failed {failure_count} file(s).</div></section>"
        )
        return self.respond_html(notice + "<script>setTimeout(()=>window.location='/dashboard',800);</script>")

    def serve_css(self):
        css_path = Path("static") / "styles.css"
        if not css_path.exists():
            return self.send_error(404, "Missing stylesheet")
        payload = css_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/css; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def secure_filename(filename: str) -> str:
    """Safe filename sanitizer compatible with simple upload workflows."""
    cleaned = filename.replace("\\", "/").split("/")[-1].strip()
    allowed = "-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(char for char in cleaned if char in allowed)


def run() -> None:
    ensure_app_setup()
    server = ThreadingHTTPServer((HOST, PORT), WebHandler)
    print(f"Web dashboard running on http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    run()
