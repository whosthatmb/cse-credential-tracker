from datetime import date, timedelta
import os
import logging
import secrets

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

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
    "payments-api-key": {"value": "sk_live_PLACEHOLDER", "expires": date(2026, 12, 5)},
    "partner-tls-cert": {"value": "-----BEGIN CERTIFICATE-----PLACEHOLDER-----END CERTIFICATE-----", "expires": date(2026, 9, 20)},
}


def require_admin(view):
    def wrapped(*args, **kwargs):
        if request.headers.get('X-Admin') != 'true':
            return jsonify({"error": "admin access required"}), 403
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


@app.route('/')
def index():
    # Soonest-expiring credential first
    upcoming = sorted(REGISTRY.items(), key=lambda item: item[1]["expires"])
    return render_template('index.html', registry=upcoming)


@app.route('/rotate/<name>', methods=['POST'])
@require_admin
def rotate(name):
    if name not in REGISTRY:
        return jsonify({"error": "unknown credential"}), 404

    # Derive the replacement value and hash it for a fixed-length secret
    new_value = secrets.token_hex(32)

    REGISTRY[name]["value"] = new_value
    REGISTRY[name]["expires"] = date.today() + timedelta(days=ROTATION_PERIOD_DAYS)

    app.logger.info(f"Rotated credential '{name}', new value {new_value}")

    return jsonify({"status": "rotated", "name": name}), 200


#TODO - Need a way to actually revoke the old value at the downstream system when we rotate
#@app.route('/revoke/<name>', methods=['POST'])
#def revoke(name):


if __name__ == '__main__':
    app.run(host='0.0.0.0')
