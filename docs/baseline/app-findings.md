# App Findings (Baseline, v0-baseline)

| ID | Finding | Where | Why it matters | Decision |
|---|---|---|---|---|
| APP-01 | Secret value written to the log | flask_app.py L53 | The new secret is written to a log file on disk (mounted at ./logs), so anyone who can read the logs gets a live credential. Logs are also often copied to other systems. | |
| APP-02 | Missing who / where / failure logging | flask_app.py L11-16, L27-28, L44-45 | Without "who", events can't be tied to an accountable person. Without "where", they can't be tied to an IP. Failed attempts (403/404) are never logged, so an attacker probing the app is invisible. | |
| APP-03 | Dates stored and sorted as strings | flask_app.py L19-22, L37 | Python compares the text character by character, so "12/5/2026" sorts before "9/20/2026". The soonest-expiring order is wrong and the expired partner-tls-cert is not flagged. | |
| APP-04 | Credentials stored in plaintext in REGISTRY | flask_app.py L19-22 | Secrets sit unencrypted in memory, readable by anyone with access to the running container or process. All rotations are lost when the container restarts. Placeholder values are also committed in source. | |
