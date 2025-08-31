import os, json, socket, traceback, base64
from datetime import datetime, timezone
from flask import Flask, request, render_template, jsonify

app = Flask(__name__)

USERNAME = os.environ.get("USERNAME", "admin")
PASSWORD = os.environ.get("PASSWORD", "labubu123")
FLAG     = os.environ.get("FLAG", "FLAG{you_found_the_meta_credentials}")
LOG_HOST = os.environ.get("LOG_HOST", "127.0.0.1")
LOG_PORT = int(os.environ.get("LOG_PORT", "9009"))

os.makedirs("/logs", exist_ok=True)
APP_LOG_FILE = "/logs/app.log"

def write_app_log(message):
    print(message)
    try:
        with open(APP_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(message + "\n")
            f.flush()
    except Exception as e:
        print(f"Failed to write to app log file: {e}")

def tcp_send(payload: dict):
    try:
        with socket.create_connection((LOG_HOST, LOG_PORT), timeout=1.5) as s:
            s.sendall((json.dumps(payload) + "\n").encode())
        log_msg = f"[TCP-LOG] Sent: {payload['event']}"
        write_app_log(log_msg)
    except Exception as e:
        error_msg = f"[TCP-LOG] Failed to send log: {e}"
        write_app_log(error_msg)
        pass

@app.before_request
def log_request():
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "request",
        "method": request.method,
        "path": request.path,
        "ip": request.remote_addr,
        "headers": dict(request.headers),
    }
    if request.method in ("POST", "PUT", "PATCH"):
        payload["body"] = request.get_data(as_text=True)[:2000]
    tcp_send(payload)

@app.after_request
def log_response(resp):
    tcp_send({
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "response",
        "status": resp.status_code,
        "path": request.path,
    })
    return resp

@app.errorhandler(Exception)
def log_error(e):
    tcp_send({
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "error",
        "path": request.path if request else "",
        "error": str(e),
        "trace": traceback.format_exc()[-2000:],
    })
    return "internal error", 500

@app.errorhandler(404)
def not_found(e):
    tcp_send({
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "404_error",
        "path": request.path,
        "method": request.method,
        "ip": request.remote_addr,
        "error": "Not Found"
    })
    return "Not Found", 404

@app.errorhandler(500)
def internal_error(e):
    tcp_send({
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": "500_error", 
        "path": request.path,
        "method": request.method,
        "ip": request.remote_addr,
        "error": "Internal Server Error"
    })
    return "Internal Server Error", 500

@app.get("/")
def index():
    enc_user = base64.b64encode(USERNAME.encode()).decode()
    enc_pass = base64.b64encode(PASSWORD.encode()).decode()
    return render_template("index.html", enc_username=enc_user, enc_password=enc_pass)

@app.post("/login")
def login():
    user = request.form.get("username", "")
    pwd = request.form.get("password", "")
    if user == USERNAME and pwd == PASSWORD:
        return jsonify({"ok": True, "flag": FLAG})
    return jsonify({"ok": False, "msg": "wrong username or password"}), 401

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
