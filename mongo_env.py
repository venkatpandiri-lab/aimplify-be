"""Load backend/.env into os.environ before Mongo connection settings are read."""
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

if load_dotenv:
    # override=True: backend/.env must win over a leftover MONGODB_URI=localhost in the shell
    load_dotenv(Path(__file__).resolve().parent / ".env", override=True)
