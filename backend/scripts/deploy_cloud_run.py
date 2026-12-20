"""Deploy the backend to Google Cloud Run (free tier friendly: scales to zero, max 2 instances).

Needs the gcloud CLI, logged in, with a project that has billing enabled:
    gcloud auth login
    gcloud config set project <PROJECT_ID>

Run (from backend/):
    ../ml/.venv/bin/python scripts/deploy_cloud_run.py

What it does:
1. Copies only what the server needs (app, knowledge base, trained models, scripts, requirements) plus
   deploy/cloudrun/Dockerfile into a temporary folder. .env, .venv and tests are never uploaded.
2. Writes the settings and the secrets from backend/.env (MONGODB_URI, JWT_SECRET, EMAIL_PEPPER,
   GEMINI_API_KEY) to a temporary env file outside that folder; values are never printed. The file
   is deleted afterwards. On Cloud Run they are environment variables visible only to the project's
   owners.
3. Runs `gcloud run deploy --source`, which builds the image with Cloud Build and starts the service.
"""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
SECRETS = ["MONGODB_URI", "JWT_SECRET", "EMAIL_PEPPER", "GEMINI_API_KEY"]
SETTINGS = {
    "ENV": "production",
    "DB_BACKEND": "mongo",
    "MONGODB_DB": "hamdard",
    "LLM_PROVIDER": "gemini",
    "LLM_FALLBACK_PROVIDER": "offline",  # no Groq key: fall back to the built-in offline replies
    "GEMINI_MODEL": "gemini-3.5-flash-lite",
    "GEMINI_FALLBACK_MODEL": "gemini-3.5-flash",
}
COPY = ["app", "knowledge_base", "models", "scripts", "requirements.txt", "requirements-ml.txt"]
SKIP = shutil.ignore_patterns("__pycache__", ".index", "*.pyc", ".DS_Store")


def read_env() -> dict[str, str]:
    vals = {}
    for line in (BACKEND / ".env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--service", default="hamdard-api")
    ap.add_argument("--region", default="us-central1")
    args = ap.parse_args()

    env = read_env()
    missing = [k for k in SECRETS if not env.get(k)]
    if missing:
        raise SystemExit(f"missing in .env: {', '.join(missing)}")

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "src"
        stage.mkdir()
        for name in COPY:
            src = BACKEND / name
            (shutil.copytree(src, stage / name, ignore=SKIP) if src.is_dir() else shutil.copy2(src, stage / name))
        shutil.copy2(BACKEND / "deploy" / "cloudrun" / "Dockerfile", stage / "Dockerfile")
        assert not (stage / ".env").exists()

        env_file = Path(tmp) / "env.json"  # outside the uploaded folder
        env_file.write_text(json.dumps({**SETTINGS, **{k: env[k] for k in SECRETS}}))
        env_file.chmod(0o600)

        cmd = [
            "gcloud", "run", "deploy", args.service,
            "--source", str(stage),
            "--region", args.region,
            "--allow-unauthenticated",  # the app calls it without Google login; the API has its own auth
            "--memory", "2Gi", "--cpu", "1", "--cpu-boost",
            "--min-instances", "0", "--max-instances", "2",  # scale to zero when idle; caps cost
            "--concurrency", "20", "--timeout", "60",
            "--env-vars-file", str(env_file),
            "--quiet",
        ]
        print(f"deploying {args.service} to Cloud Run ({args.region}); settings: {', '.join(SETTINGS)}; "
              f"secrets from .env (values not shown): {', '.join(SECRETS)}")
        subprocess.run(cmd, check=True)

    url = subprocess.run(
        ["gcloud", "run", "services", "describe", args.service, "--region", args.region, "--format", "value(status.url)"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    print(f"\nAPI URL: {url}\nhealth:  {url}/health")


if __name__ == "__main__":
    main()
