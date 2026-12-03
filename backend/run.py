import os
import sys
from pathlib import Path

from dotenv import load_dotenv


BACKEND_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_ROOT.parent
load_dotenv(BACKEND_ROOT / ".env")
if "--production" in sys.argv:
    os.environ["NODE_ENV"] = "production"
sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn

from backend.airea_api.core.config import HOST, IS_PRODUCTION, PORT


def main() -> None:
    development_server = os.getenv("AIREA_DEV_SERVER", "").lower() == "true"
    certfile = os.getenv("TLS_CERT_FILE")
    keyfile = os.getenv("TLS_KEY_FILE")
    if bool(certfile) != bool(keyfile):
        raise RuntimeError("Configura TLS_CERT_FILE y TLS_KEY_FILE juntos.")
    if certfile and keyfile:
        certfile = str((PROJECT_ROOT / certfile).resolve()) if not Path(certfile).is_absolute() else certfile
        keyfile = str((PROJECT_ROOT / keyfile).resolve()) if not Path(keyfile).is_absolute() else keyfile

    uvicorn.run(
        "backend.airea_api.main:app",
        host=HOST,
        port=PORT,
        reload=not IS_PRODUCTION and not development_server,
        proxy_headers=True,
        forwarded_allow_ips=os.getenv("FORWARDED_ALLOW_IPS", "127.0.0.1"),
        ssl_certfile=certfile,
        ssl_keyfile=keyfile,
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
    )


if __name__ == "__main__":
    main()
