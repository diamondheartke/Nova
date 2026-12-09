# utility/functions.py

import json

def load_json(path):

    try:

        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    except (FileNotFoundError, json.JSONDecodeError) as e:

        raise RuntimeError(
            f"Failed to load configuration: {path}"
        ) from e