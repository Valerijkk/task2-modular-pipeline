from pathlib import Path

from app.kernel import create_app

app = create_app(Path("config/modules.json"))
