"""Issue an admin JWT for the admin dashboard (report 5.8: issued manually).

Usage (from backend/):  .venv/bin/python -m scripts.issue_admin_token --name <your-name> --hours 168
Uses JWT_SECRET from the environment / .env, so run it with the production secret.
"""

import argparse

from app.config import get_settings
from app.security import create_access_token

parser = argparse.ArgumentParser()
parser.add_argument("--name", required=True, help="Who the token is for (stored as the token subject).")
parser.add_argument("--hours", type=int, default=24)
args = parser.parse_args()

print(create_access_token(get_settings(), f"admin:{args.name}", role="admin", hours=args.hours))
