"""Create a timestamped backup of the configured SQLite database."""
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
from dotenv import load_dotenv

loadenv = load_dotenv(root / "backend" / ".env")
database_url = os.getenv("DATABASE_URL", "sqlite:///memora.db")

if not database_url.startswith("sqlite"):
    raise SystemExit("Backup script currently supports SQLite only. PostgreSQL: use pg_dump.")

value = database_url.split(":", 1)[1].lstrip("/")
source = Path(value)
if not source.is_absolute():
    source = root / "backend" / source

if not source.exists():
    raise SystemExit(f"Database not found: {source}")

backup_dir = root / "backups"
backup_dir.mkdir(parents=True, exist_ok=True)
stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
destination = backup_dir / f"{source.stem}-{stamp}{source.suffix}"
shutil.copy2(source, destination)
print(destination)
