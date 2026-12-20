"""Deploy the backend to a Hugging Face Space (Docker).

First log in once in your own terminal (paste your HF *write* token there, never in chat):
    ../ml/.venv/bin/hf auth login

Then, from backend/:
    ../ml/.venv/bin/python scripts/deploy_hf_space.py                 # code + settings only
    ../ml/.venv/bin/python scripts/deploy_hf_space.py --copy-secrets  # also copy secrets from .env

--copy-secrets reads MONGODB_URI, JWT_SECRET, EMAIL_PEPPER and GEMINI_API_KEY from backend/.env and
stores them as private Space secrets. Their values are never printed. Without the flag, add them by
hand in the Space's Settings -> Variables and secrets.

The Space is public (needed so the app can reach it without a token); secrets stay private.
"""

import argparse
from pathlib import Path

from huggingface_hub import HfApi

BACKEND = Path(__file__).resolve().parent.parent
HF_DIR = BACKEND / "deploy" / "hf_space"
SECRETS = ["MONGODB_URI", "JWT_SECRET", "EMAIL_PEPPER", "GEMINI_API_KEY"]
VARIABLES = {
    "ENV": "production",
    "DB_BACKEND": "mongo",
    "MONGODB_DB": "hamdard",
    "LLM_PROVIDER": "gemini",
    "LLM_FALLBACK_PROVIDER": "offline",  # no Groq key: fall back to the built-in offline replies
    "GEMINI_MODEL": "gemini-3.5-flash-lite",
    "GEMINI_FALLBACK_MODEL": "gemini-3.5-flash",
}
UPLOAD = [
    "app/**/*.py",
    "knowledge_base/chunks/*.jsonl",
    "knowledge_base/source/*.py",
    "knowledge_base/__init__.py",
    "models/**",
    "scripts/*.py",
    "requirements.txt",
    "requirements-ml.txt",
]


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
    ap.add_argument("--name", default="hamdard-api", help="Space name (default: hamdard-api)")
    ap.add_argument("--copy-secrets", action="store_true", help="copy secrets from backend/.env (values never shown)")
    args = ap.parse_args()

    api = HfApi()
    user = api.whoami()["name"]
    repo_id = f"{user}/{args.name}"
    api.create_repo(repo_id, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    print(f"Space: https://huggingface.co/spaces/{repo_id}")

    for k, v in VARIABLES.items():
        api.add_space_variable(repo_id, k, v)
    print(f"set {len(VARIABLES)} settings: {', '.join(VARIABLES)}")

    if args.copy_secrets:
        env = read_env()
        missing = [k for k in SECRETS if not env.get(k)]
        if missing:
            raise SystemExit(f"missing in .env: {', '.join(missing)}")
        for k in SECRETS:
            api.add_space_secret(repo_id, k, env[k])
        print(f"copied {len(SECRETS)} secrets from .env (values not shown): {', '.join(SECRETS)}")
    else:
        print(f"add these secrets in the Space settings: {', '.join(SECRETS)}")

    api.upload_folder(
        repo_id=repo_id, repo_type="space", folder_path=BACKEND, allow_patterns=UPLOAD,
        ignore_patterns=["**/__pycache__/**", "**/.index/**"], commit_message="Upload Ham-Dard backend",
    )
    for name in ("Dockerfile", "README.md"):
        api.upload_file(path_or_fileobj=HF_DIR / name, path_in_repo=name, repo_id=repo_id, repo_type="space",
                        commit_message=f"Add {name}")
    host = repo_id.replace("/", "-").replace("_", "-").lower()
    print(f"uploaded. Building now; follow logs at https://huggingface.co/spaces/{repo_id}?logs=build")
    print(f"API URL once running: https://{host}.hf.space   (health: https://{host}.hf.space/health)")


if __name__ == "__main__":
    main()
