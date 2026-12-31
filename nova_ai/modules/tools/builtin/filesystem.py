"""Workspace and explicitly approved external filesystem tools."""

import fnmatch
import os
from pathlib import Path

from utility.paths import BASE_DIR
from nova_ai.modules.tools.registry import tool

MAX_FILE_SIZE = 2_000_000
BLOCKED_DIRS = {
    ".git", ".ssh", ".aws", ".config", ".venv", "venv",
    "__pycache__", "node_modules", "security"
}
BLOCKED_FILES = {
    "credentials.json", "secrets.json", "secrets.yaml", "secrets.yml",
    "token.json", "service-account.json", "service_account.json",
    "id_rsa", "id_ed25519", "tool_call_history.jsonl"
}
BLOCKED_PATTERNS = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.ppk",
    "*secret*", "*credential*", "*password*", "*api_key*", "*apikey*",
    "*access_token*", "*refresh_token*", "*private_key*"
)


def _resolve_path(path):
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = BASE_DIR / candidate
    return candidate.resolve()


def _is_inside_workspace(path):
    root = os.path.normcase(str(BASE_DIR.resolve()))
    target = os.path.normcase(str(path))
    try:
        return os.path.commonpath([root, target]) == root
    except ValueError:
        return False


def _is_blocked(path):
    parts = [part.lower() for part in path.parts]
    if any(part in BLOCKED_DIRS for part in parts):
        return True
    filename = path.name.lower()
    if filename in BLOCKED_FILES:
        return True
    return any(fnmatch.fnmatchcase(filename, pattern) for pattern in BLOCKED_PATTERNS)


def _check_file(path):
    if _is_blocked(path):
        raise PermissionError("Access denied: this file or directory is restricted.")
    if not path.exists() or not path.is_file():
        raise FileNotFoundError("The requested file does not exist or is not a file.")
    if path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 2 MB reading limit.")


def _check_directory(path):
    if _is_blocked(path):
        raise PermissionError("Access denied: this directory is restricted.")
    if not path.exists() or not path.is_dir():
        raise FileNotFoundError("The requested directory does not exist.")


@tool(
    name="read_file",
    description=("Read the UTF-8 text contents of an existing file inside Nova's workspace. "
                 "Use a workspace-relative path such as 'README.md' or 'nova_ai/modules/tools/tools.py'. "
                 "Do not pass a directory. Restricted files, blocked folders, files outside the workspace, "
                 "and files larger than 2 MB are rejected. Use list_directory to discover unknown paths."),
    permission="workspace_read",
    risk="low",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Workspace-relative file path."}},
        "required": ["path"],
        "additionalProperties": False
    }
)
def read_file(path):
    try:
        target = _resolve_path(path)
        if not _is_inside_workspace(target):
            return "[ERROR] Access denied: file is outside Nova's workspace."
        _check_file(target)
        with open(str(target), "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, ValueError, PermissionError) as exc:
        return "[ERROR] {}".format(exc)


@tool(
    name="list_directory",
    description=("List entries in a directory inside Nova's workspace. Use '.' for the workspace root "
                 "or a relative path such as 'nova_ai/modules/tools'. This lists names only; use read_file "
                 "to inspect a file. Restricted folders and paths outside the workspace are rejected."),
    permission="workspace_read",
    risk="low",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Workspace-relative directory; defaults to '.'."}},
        "required": [],
        "additionalProperties": False
    }
)
def list_directory(path="."):
    try:
        target = _resolve_path(path)
        if not _is_inside_workspace(target):
            return "[ERROR] Access denied: directory is outside Nova's workspace."
        _check_directory(target)
        return sorted(os.listdir(str(target)))
    except (OSError, ValueError, PermissionError) as exc:
        return "[ERROR] {}".format(exc)


@tool(
    name="write_file",
    description=("Create or replace a UTF-8 text file inside Nova's workspace. This is privileged and "
                 "requires explicit user approval for every call. Supply the exact destination and complete "
                 "content. Existing files are replaced, not appended. Paths outside the workspace and "
                 "protected files are rejected."),
    permission="user_approval",
    risk="medium",
    parameters={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Workspace-relative destination path."},
            "content": {"type": "string", "description": "Complete UTF-8 text to write."},
            "encoding": {"type": "string", "enum": ["utf-8"]}
        },
        "required": ["path", "content"],
        "additionalProperties": False
    }
)
def write_file(path, content, encoding="utf-8"):
    try:
        target = _resolve_path(path)
        if not _is_inside_workspace(target):
            return "[ERROR] Writing outside Nova's workspace is not enabled."
        if _is_blocked(target):
            return "[ERROR] Access denied: destination is restricted."
        if not target.parent.exists() or not target.parent.is_dir():
            return "[ERROR] Destination directory does not exist."
        with open(str(target), "w", encoding=encoding) as handle:
            handle.write(content)
        return "Successfully wrote {} characters to {}.".format(len(content), target.relative_to(BASE_DIR.resolve()))
    except (OSError, ValueError) as exc:
        return "[ERROR] Failed to write file: {}".format(exc)


@tool(
    name="read_external_file",
    description=("Read a UTF-8 text file outside Nova's workspace. Every call requires explicit user approval. "
                 "Provide the exact absolute path. Protected files, secrets, blocked directories and files "
                 "larger than 2 MB remain inaccessible."),
    permission="user_approval",
    risk="high",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Exact absolute path to the file."}},
        "required": ["path"],
        "additionalProperties": False
    }
)
def read_external_file(path):
    try:
        target = _resolve_path(path)
        if _is_inside_workspace(target):
            return "[ERROR] Use read_file for files inside Nova's workspace."
        _check_file(target)
        with open(str(target), "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, ValueError, PermissionError) as exc:
        return "[ERROR] {}".format(exc)


@tool(
    name="list_external_directory",
    description=("List entries in a directory outside Nova's workspace. Every call requires explicit user "
                 "approval. Provide the exact absolute directory path. Restricted folders remain inaccessible."),
    permission="user_approval",
    risk="high",
    parameters={
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Exact absolute directory path."}},
        "required": ["path"],
        "additionalProperties": False
    }
)
def list_external_directory(path):
    try:
        target = _resolve_path(path)
        if _is_inside_workspace(target):
            return "[ERROR] Use list_directory for directories inside Nova's workspace."
        _check_directory(target)
        return sorted(os.listdir(str(target)))
    except (OSError, ValueError, PermissionError) as exc:
        return "[ERROR] {}".format(exc)
