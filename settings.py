# copies djangos settings, I found it easier to work with

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Configuration paths
config_path = BASE_DIR / "configurations"

personality_path = config_path / "personality_config.json"
llm_path = config_path / "llm_config.json"

# Memory paths
history_file = BASE_DIR / "database" / "conversations" / "sqlite_db.db"
