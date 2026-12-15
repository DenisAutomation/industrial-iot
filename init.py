"""Generate local lab credentials once. Never overwrite an existing .env."""
import os
import secrets

with os.fdopen(os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as env:
    for key in ("DB_PASSWORD", "DB_TOKEN", "GRAFANA_PASSWORD"):
        print(f"{key}={secrets.token_hex(32)}", file=env)
print("Saved .env. Use admin and GRAFANA_PASSWORD for Grafana.")
