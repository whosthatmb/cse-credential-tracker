from datetime import date, timedelta
import os
import logging
import secrets
import base64
import hashlib
import hmac
import struct
import time
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, abort, flash, send_from_directory
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
TOTP_SECRET = os.environ["TOTP_SECRET"]
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)
ADMIN_PASSWORD_HASH = os.environ["ADMIN_PASSWORD_HASH"]
#TODO - Need to check what the logging requirements for the STIG are
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s %(levelname)s %(name)s %(threadName)s : %(message)s',
                    handlers=[
                        logging.FileHandler("/app/logs/flask_app.log"),
                        logging.StreamHandler()
                    ])

#credential are rotated every 90 days
ROTATION_PERIOD_DAYS = 90
# In-memory registry of tracked credentials (PoC only)
REGISTRY = {
    "payments-api-key": {"value": os.environ["PAYMENTS_API_KEY"], "expires": date(2026, 12, 5), "status": "active"},
    "partner-tls-cert": {"value": os.environ["PARTNER_TLS_CERT"], "expires": date(2026, 9, 20), "status": "active"},
}

def csrf_token():
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_hex(32)
    return session['_csrf_token']

def audit(action, outcome, credential=None):
    user = 'admin' if session.get('admin') else 'anonymous'
    ip = request.headers.get('X-Real-IP', request.remote_addr)
    app.logger.info(f"AUDIT user={user} ip={ip} action={action} credential={credential!r} outcome={outcome}")
MAX_FAILURES = 3
LOCKOUT_SECONDS = 900
FAILURES = {}


def client_ip():
    return request.headers.get('X-Real-IP', request.remote_addr)


def locked_out(ip):
    entry = FAILURES.get(ip)
    return bool(entry and entry['count'] >= MAX_FAILURES and time.time() < entry['until'])


def record_failure(ip):
    entry = FAILURES.get(ip, {'count': 0, 'until': 0})
    if entry['count'] >= MAX_FAILURES and time.time() >= entry['until']:
        entry = {'count': 0, 'until': 0}
    entry['count'] += 1
    if entry['count'] >= MAX_FAILURES:
        entry['until'] = time.time() + LOCKOUT_SECONDS
    FAILURES[ip] = entry


def clear_failures(ip):
    FAILURES.pop(ip, None)
def done(message, payload):
    if request.accept_mimetypes.best_match(['application/json', 'text/html']) == 'text/html':
        flash(message)
        return redirect(url_for('index'))
    return jsonify(payload), 200
LAST_TOTP = {'counter': 0}


def totp(secret, counter):
    key = base64.b32decode(secret, casefold=True)
    digest = hmac.new(key, struct.pack('>Q', counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return '{:06d}'.format(value % 1000000)


def verify_totp(code):
    now = int(time.time() // 30)
    for counter in (now - 1, now, now + 1):
        if counter > LAST_TOTP['counter'] and hmac.compare_digest(totp(TOTP_SECRET, counter), code):
            LAST_TOTP['counter'] = counter
            return True
    return False
@app.before_request
def check_csrf():
    if request.method == 'POST':
        expected = session.get('_csrf_token')
        sent = request.form.get('csrf_token', '')
        if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
            abort(403)

app.jinja_env.globals['csrf_token'] = csrf_token

def require_admin(view):
    def wrapped(*args, **kwargs):
        if not session.get('admin'):
            audit(view.__name__, 'denied', kwargs.get('name'))
            if request.accept_mimetypes.best_match(['application/json', 'text/html']) == 'text/html':
                flash('Please log in as admin to do that.')
                return redirect(url_for('login'))
            return jsonify({"error": "admin access required"}), 403
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


@app.route('/')
def index():
    # Soonest-expiring credential first
    upcoming = sorted(REGISTRY.items(), key=lambda item: item[1]["expires"])
    return render_template('index.html', registry=upcoming)

@app.route('/style.css')
def stylesheet():
    return send_from_directory('templates', 'style.css', mimetype='text/css')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        ip = client_ip()
        if locked_out(ip):
            audit('login', 'locked_out')
            return render_template('login.html', error='Too many failed attempts. Try again later.'), 429
        if check_password_hash(ADMIN_PASSWORD_HASH, request.form.get('password', '')):
            session.clear()
            session['mfa_pending'] = time.time()
            audit('login', 'password_ok')
            return redirect(url_for('mfa'))
        record_failure(ip)
        audit('login', 'failure')
        return render_template('login.html', error='Invalid password'), 401
    return render_template('login.html')

@app.route('/mfa', methods=['GET', 'POST'])
def mfa():
    started = session.get('mfa_pending')
    if not started or time.time() - started > 300:
        session.pop('mfa_pending', None)
        flash('Please log in again.')
        return redirect(url_for('login'))
    if request.method == 'POST':
        ip = client_ip()
        if locked_out(ip):
            audit('mfa', 'locked_out')
            return render_template('mfa.html', error='Too many failed attempts. Try again later.'), 429
        code = request.form.get('code', '').strip()
        if code.isascii() and code.isdigit() and verify_totp(code):
            clear_failures(ip)
            session.clear()
            session['admin'] = True
            audit('mfa', 'success')
            return redirect(url_for('index'))
        record_failure(ip)
        audit('mfa', 'failure')
        return render_template('mfa.html', error='Invalid code'), 401
    return render_template('mfa.html')


@app.route('/logout', methods=['POST'])
def logout():
    audit('logout', 'success')
    session.clear()
    flash('Logged out.')
    return redirect(url_for('index'))

@app.route('/rotate/<name>', methods=['POST'])
@require_admin
def rotate(name):
    if name not in REGISTRY:
        audit('rotate', 'unknown_credential', name)
        return jsonify({"error": "unknown credential"}), 404

    # Derive the replacement value and hash it for a fixed-length secret
    new_value = secrets.token_hex(32)

    REGISTRY[name]["value"] = new_value
    REGISTRY[name]["expires"] = date.today() + timedelta(days=ROTATION_PERIOD_DAYS)
    REGISTRY[name]["status"] = "active"

    audit('rotate', 'success', name)

    return done("Credential '" + name + "' rotated. New expiry: " + str(REGISTRY[name]["expires"]), {"status": "rotated", "name": name})

@app.route('/revoke/<name>', methods=['POST'])
@require_admin
def revoke(name):
    if name not in REGISTRY:
        audit('revoke', 'unknown_credential', name)
        return jsonify({"error": "unknown credential"}), 404

    REGISTRY[name]["status"] = "revoked"
    audit('revoke', 'success', name)
    return done("Credential '" + name + "' revoked.", {"status": "revoked", "name": name})


#TODO - Need a way to actually revoke the old value at the downstream system when we rotate
#@app.route('/revoke/<name>', methods=['POST'])
#def revoke(name):


if __name__ == '__main__':
    app.run(host='0.0.0.0')
