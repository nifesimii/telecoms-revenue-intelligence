"""Application configuration.

Loads all environment variables defined in .env.example into module-level
constants. Resolves sample data CSV paths against the project root so tests
work regardless of the current working directory.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# backend/config.py -> project root is one level up from this file's parent.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load .env from the project root if present. ``override=True`` makes the
# file the source of truth even if an earlier process or test left a stale
# value in os.environ (this bit us once with an empty ANTHROPIC_API_KEY).
load_dotenv(PROJECT_ROOT / ".env", override=True)

# --- Anthropic ---
ANTHROPIC_API_KEY: str | None = os.getenv("ANTHROPIC_API_KEY")

# --- Presto / Trino ---
PRESTO_HOST: str | None = os.getenv("PRESTO_HOST")
PRESTO_PORT: int = int(os.getenv("PRESTO_PORT", "8080"))
PRESTO_USER: str | None = os.getenv("PRESTO_USER")
PRESTO_PASSWORD: str | None = os.getenv("PRESTO_PASSWORD")
PRESTO_CATALOG: str = os.getenv("PRESTO_CATALOG", "hive5")
PRESTO_SCHEMA: str = os.getenv("PRESTO_SCHEMA", "development")

# --- Mode flag ---
USE_SAMPLE_DATA: bool = os.getenv("USE_SAMPLE_DATA", "true").lower() == "true"

# --- Payment Intelligence source ---
# "simulated" (default) → read from backend/data/samples/payment_simulation.csv
# "apdp"                → read from APDP Postgres normalized.partner_settlements
# Anything else is treated as "simulated" for safety.
# "fbb-preview" is the pre-rename dashboard name; keep it until the Render
# service rename has deployed.
_PREVIEW_SERVICE_NAMES = ("atlas", "fbb-preview")


def _resolve_payment_source(requested: str, render_service_name: str) -> str:
    source = requested.lower()
    if source not in ("simulated", "apdp"):
        source = "simulated"
    # The atlas service (formerly fbb-preview) is the deterministic GM environment. Render dashboard
    # variables can drift from render.yaml, so enforce the preview contract at
    # the application boundary. A separately named Render service can still
    # opt into APDP for integration testing.
    if render_service_name in _PREVIEW_SERVICE_NAMES:
        return "simulated"
    return source


PAYMENT_SOURCE: str = _resolve_payment_source(
    os.getenv("PAYMENT_SOURCE", "simulated"),
    os.getenv("RENDER_SERVICE_NAME", ""),
)

# --- APDP Postgres (only used when PAYMENT_SOURCE=apdp) ---
# Keep the raw explicit values so the audit connection can distinguish a real
# deployment binding from the local APDP defaults below.
_APDP_PG_HOST_ENV = os.getenv("APDP_PG_HOST")
_APDP_PG_PORT_ENV = os.getenv("APDP_PG_PORT")
_APDP_PG_DB_ENV = os.getenv("APDP_PG_DB")
_APDP_PG_USER_ENV = os.getenv("APDP_PG_USER")
_APDP_PG_PASSWORD_ENV = os.getenv("APDP_PG_PASSWORD")

APDP_PG_HOST: str = _APDP_PG_HOST_ENV or "localhost"
APDP_PG_PORT: int = int(_APDP_PG_PORT_ENV or "5432")
APDP_PG_DB: str = _APDP_PG_DB_ENV or "payment_platform"
APDP_PG_USER: str = _APDP_PG_USER_ENV or "platform_user"
APDP_PG_PASSWORD: str = _APDP_PG_PASSWORD_ENV or "platform_pass"

# --- FBB audit Postgres (dedicated, separate from APDP) ---
# Holds the zero-commission verification trails. See docker-compose.yml
# (fbb-postgres) and infra/postgres/audit_init.sql. Host port defaults to
# 5544 to avoid clashing with APDP's 5432 / a local Postgres.
# Render's demo intentionally stores the ``audit`` and ``normalized`` schemas
# in one managed database. A service created outside the Blueprint may have
# only APDP_PG_* linked; in that case reuse those *explicit* bindings instead
# of silently trying the container's localhost:5544. With no explicit APDP
# binding, local development retains the dedicated Docker defaults.
FBB_AUDIT_PG_HOST: str = os.getenv("FBB_AUDIT_PG_HOST") or _APDP_PG_HOST_ENV or "localhost"
FBB_AUDIT_PG_PORT: int = int(os.getenv("FBB_AUDIT_PG_PORT") or _APDP_PG_PORT_ENV or "5544")
FBB_AUDIT_PG_DB: str = os.getenv("FBB_AUDIT_PG_DB") or _APDP_PG_DB_ENV or "fbb_audit"
FBB_AUDIT_PG_USER: str = os.getenv("FBB_AUDIT_PG_USER") or _APDP_PG_USER_ENV or "fbb_audit"
FBB_AUDIT_PG_PASSWORD: str = (
    os.getenv("FBB_AUDIT_PG_PASSWORD")
    or _APDP_PG_PASSWORD_ENV
    or "fbb_audit_pass"
)

# --- CORS ---
CORS_ORIGINS: list[str] = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

# --- Demo logins (see backend/auth/session.py) ---
# Without both values nobody can sign in; the application never falls back to open.
DEMO_LOGINS: str = os.getenv("DEMO_LOGINS", "")
DEMO_SESSION_SECRET: str = os.getenv("DEMO_SESSION_SECRET", "")
HOSTED_DEPLOYMENT: bool = bool(os.getenv("RENDER_SERVICE_NAME"))

# --- Sample data CSVs (absolute paths, used when USE_SAMPLE_DATA=true) ---
#
# Some sources are partitioned by mon_period (one CSV per month) and are
# represented as ``{period: Path}`` dicts. Single-file sources stay as plain
# ``Path`` objects. The data layer (backend/db/queries.py) handles both shapes
# transparently via its ``_load_csv`` helper.
SAMPLE_DATA_PATHS: dict[str, Path | dict[str, Path]] = {
    "fbb_comm_dev_act": {
        "202601": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202601.csv",
        "202604": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202604.csv",
        "202605": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202605.csv",
        "202606": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202606.csv",
        "202603": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202603.csv",
        "202602": PROJECT_ROOT / "data" / "samples" / "fbb_comm_dev_act_202602.csv",
    },
    "fbb_comm_orsc": {
        "202601": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_202601.csv",
        "202604": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_202604.csv",
        "202605": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_202605.csv",
        "202606": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_202606.csv",
        # Synthetic March demo fixture; see data/samples/README.md.
        "202603": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_202603.csv",
        "202602": PROJECT_ROOT / "data" / "samples" / "fbb_comm_orsc_sample.csv",
    },
    "usp_dimension": PROJECT_ROOT / "data" / "samples" / "usp_dimension_sample.csv",
    # Phase 3 — Inventory Assurance source: IFS invoice history with implied units.
    "ifs_invoice_history": PROJECT_ROOT / "data" / "samples" / "ifs_invoice_history.csv",
    # Fictional shared purchase snapshots; never source invoices or live data.
    "inventory_demo_scenarios": PROJECT_ROOT / "data" / "samples" / "inventory_demo_scenarios.csv",
    # Phase 4 — Payment Intelligence: simulated payment dataset generated by
    # backend/data/generate_payment_simulation.py.
    "subscription_commission_demo": PROJECT_ROOT / "data" / "samples" / "subscription_commission_demo.csv",
    "payment_simulation": PROJECT_ROOT / "data" / "samples" / "payment_simulation.csv",
}
