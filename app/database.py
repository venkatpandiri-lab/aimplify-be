from pathlib import Path
import os

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.database import Database

_env_loaded = False
_client: AsyncIOMotorClient | None = None
_db: Database | None = None


def _load_backend_env() -> None:
    """Load backend/.env; override=True so Atlas in .env wins over stale shell/user env."""
    global _env_loaded
    if _env_loaded:
        return
    _env_loaded = True
    try:
        from dotenv import load_dotenv

        env_path = Path(__file__).resolve().parent.parent / ".env"
        load_dotenv(env_path, override=True)
    except ImportError:
        pass


def get_db() -> Database:
    global _client, _db
    _load_backend_env()
    if _db is None:
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        db_name = os.getenv("MONGODB_DB", "aimplify")
        _client = AsyncIOMotorClient(uri)
        _db = _client[db_name]
    return _db
