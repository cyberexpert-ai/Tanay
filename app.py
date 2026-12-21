import os, secrets, logging
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
import requests
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true")
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("osint-web")

@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return resp

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify(status="ok", service="OSINT Web")

@app.post("/api/ifsc")
def ifsc_lookup():
    data = request.get_json(silent=True) or {}
    code = str(data.get("ifsc", "")).strip().upper()
    import re
    if not re.fullmatch(r"[A-Z]{4}0[A-Z0-9]{6}", code):
        return jsonify(error="Enter a valid 11-character IFSC code."), 400
    try:
        r = requests.get(f"https://ifsc.razorpay.com/{code}", timeout=8)
        if r.status_code == 404:
            return jsonify(error="No bank branch was found for this IFSC."), 404
        r.raise_for_status()
        d = r.json()
        # Only return public branch/bank metadata.
        fields = ("BANK", "IFSC", "BRANCH", "ADDRESS", "CITY", "DISTRICT", "STATE",
                  "MICR", "CONTACT", "RTGS", "NEFT", "IMPS", "UPI", "CENTRE", "SWIFT")
        return jsonify({k.lower(): d.get(k) for k in fields if d.get(k) not in (None, "")})
    except requests.Timeout:
        return jsonify(error="The verification service timed out. Please try again."), 504
    except requests.RequestException:
        log.exception("IFSC provider request failed")
        return jsonify(error="The verification service is temporarily unavailable."), 502

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@app.get("/admin/login")
def admin_login():
    return render_template("admin_login.html")

@app.post("/admin/login")
def admin_login_post():
    username = os.getenv("ADMIN_USERNAME", "")
    password_hash = os.getenv("ADMIN_PASSWORD_HASH", "")
    entered_user = request.form.get("username", "")
    entered_pass = request.form.get("password", "")
    if username and password_hash and secrets.compare_digest(entered_user, username) and check_password_hash(password_hash, entered_pass):
        session.clear()
        session["admin"] = True
        return redirect(url_for("admin"))
    flash("Invalid admin credentials.")
    return redirect(url_for("admin_login"))

@app.get("/admin")
@admin_required
def admin():
    return render_template("admin.html")

@app.post("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("home"))

@app.errorhandler(404)
def not_found(_):
    return render_template("index.html"), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
