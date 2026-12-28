
from nova_ai.modules.tools.registry import tool
from pathlib import Path

@tool(
    name="read_file",
    description="Read a text file inside Nova's workspace.",
    permission="workspace_read",
    risk="low",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string"}
        },
        "required": ["path"],
        "additionalProperties": False
    }
)
def read_file(path: str):

    # Actual filesystem implementation goes here.
    return f"Reading: {path}"

@tool(
    name="write_file",
    description="Create or modify a text file.",
    permission="user_approval",
    risk="elevated",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"}
        },
        "required": ["path", "content"],
        "additionalProperties": False
    }
)
def write_file(path: str, content: str):

    # Actual secure writing implementation goes here.
    return f"Written: {path}"