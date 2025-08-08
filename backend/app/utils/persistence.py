import json
from pathlib import Path
from typing import Any

def save_json(data: Any, file_path: Path):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

def load_json(file_path: Path):
    if not file_path.exists():
        return None
    with open(file_path, 'r') as f:
        return json.load(f)
