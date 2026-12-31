"""Journal and subprocess tools."""

import subprocess
from datetime import datetime
from pathlib import Path

from utility.paths import BASE_DIR
from nova_ai.modules.tools.registry import tool


@tool(
    name="write_journal_entry",
    description=("Append a concise, factual development entry to journal/nova.md. Use for meaningful "
                 "progress, decisions, bugs, completed work and technical lessons, not ordinary conversation. "
                 "This tool only appends; it does not replace existing journal content."),
    permission="none",
    risk="low",
    parameters={
        "type": "object",
        "properties": {
            "entry": {"type": "string", "description": "Complete journal entry."},
            "timestamp": {"type": "boolean", "description": "Append a UTC timestamp; defaults to false."}
        },
        "required": ["entry"],
        "additionalProperties": False
    }
)
def write_journal_entry(entry, timestamp=False):
    journal_path = BASE_DIR / "journal" / "nova.md"
    try:
        with open(str(journal_path), "a", encoding="utf-8") as handle:
            handle.write(entry.rstrip() + "\n")
            if timestamp:
                handle.write("Nova - Timestamp: {}\n".format(datetime.utcnow().isoformat() + "Z"))
        return "Successfully appended the journal entry."
    except OSError as exc:
        return "[ERROR] Failed to append journal entry: {}".format(exc)


@tool(
    name="execute_terminal",
    description=("Run one operating-system program with separate arguments. Every call requires explicit "
                 "user approval. Do not use shell operators, pipes, redirection or command chaining. "
                 "The working directory must be inside Nova's workspace. Execution has a 30-second timeout."),
    permission="user_approval",
    risk="high",
    parameters={
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "Executable name, e.g. python or git."},
            "args": {"type": "array", "items": {"type": "string"}, "description": "Individual command arguments."},
            "working_directory": {"type": "string", "description": "Workspace-relative directory; defaults to '.'."}
        },
        "required": ["command", "args"],
        "additionalProperties": False
    }
)
def execute_terminal(command, args, working_directory="."):
    cwd = Path(working_directory)
    if not cwd.is_absolute():
        cwd = BASE_DIR / cwd
    cwd = cwd.resolve()
    root = BASE_DIR.resolve()
    try:
        if __import__("os").path.commonpath([str(root).lower(), str(cwd).lower()]) != str(root).lower():
            return "[ERROR] Working directory must be inside Nova's workspace."
    except ValueError:
        return "[ERROR] Invalid working directory."
    if not cwd.exists() or not cwd.is_dir():
        return "[ERROR] Working directory does not exist."
    if not isinstance(args, list) or not all(isinstance(item, str) for item in args):
        return "[ERROR] args must be an array of strings."
    try:
        completed = subprocess.run(
            [command] + args,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            shell=False,
            timeout=30
        )
        output = (completed.stdout or "") + (completed.stderr or "")
        output = output[-20000:]
        return {
            "return_code": completed.returncode,
            "output": output,
            "success": completed.returncode == 0
        }
    except subprocess.TimeoutExpired:
        return "[ERROR] Command exceeded the 30-second timeout."
    except OSError as exc:
        return "[ERROR] Could not start command: {}".format(exc)
