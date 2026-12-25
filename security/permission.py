import os
import os
import json
import uuid
import time
from datetime import datetime

from pathlib import Path

from utility.paths import BASE_DIR

# Not sure why allow isn't accessible for changes in ask_permission?
global allow

allow=False

LOG_DIR = BASE_DIR / "bin" / "logs"
LOG_PATH = LOG_DIR / "tool_call_history.jsonl"

#### FUNCTIONS ####

def list_directory(path="root"):
    #if allow != True:
        #return "[ERROR] Nice try ask for permission first!"
    if path == "root":
        return os.listdir(BASE_DIR.resolve())
    return os.listdir(Path(path).resolve())

def write_file(path, content="PLaceholder file created!", encoding="utf-8"):
    try:
        requested_path = Path(path).resolve()

        if not requested_path.is_absolute():
            requested_path = BASE_DIR / requested_path

        if not requested_path.is_file():
            with open(requested_path, "w", encoding=encoding) as f:
                f.write(content)
            return f"Successfully created {path} with {content[:20]}(20 characters the rest sliced)"
        
        with open(requested_path, "+a", encoding=encoding) as f:
              f.write(content)
        return f"Successfully written to {path}"
    except Exception as e:
        return f"[ERROR] Failed to create {e.filename} {e}"

available_tools = {
        "list_directory": list_directory,
        "write_file": write_file
    }

def _sanitize_arguments(arguments):
		"""Redact potentially sensitive argument values."""

		sensitive_keys = (
			"password",
			"secret",
			"token",
			"api_key",
			"apikey",
			"credential",
			"private_key"
		)

		if isinstance(arguments, dict):

			sanitized = {}

			for key, value in arguments.items():

				key_lower = str(key).lower()

				if any(item in key_lower for item in sensitive_keys):
					sanitized[key] = "[REDACTED]"
				else:
					sanitized[key] = _sanitize_arguments(value)

			return sanitized

		if isinstance(arguments, list):
			return [
				_sanitize_arguments(item)
				for item in arguments
			]

		return arguments

def log_tool_call(
		call_id,
		event,
		tool_name,
		arguments,
		status,
		duration_ms=None,
		error=None
	):
		"""Write a structured tool-call audit event."""

		LOG_DIR.mkdir(parents=True, exist_ok=True)

		entry = {
			"timestamp": datetime.utcnow().isoformat() + "Z",
			"call_id": call_id,
			"event": event,
			"tool": tool_name,
			"arguments": _sanitize_arguments(arguments),
			"status": status,
			"duration_ms": duration_ms,
			"error": error,
            "type": "Permission-restricted"
		}

		with open(LOG_PATH, "a", encoding="utf-8") as log_file:
			log_file.write(
				json.dumps(entry, ensure_ascii=False) + "\n"
			)

def ask_permission(tool, arguments, reason: str):
    permit = input(f"Nova is trying to use {tool}. Purpose: {reason}. Do you wish to allow(Y|N): ").lower().strip()
    if permit == "y":
        return execute(tool, arguments)
    else:
        reason = input("Give a reason for denail of request: ")
        return f"[ERROR] User rejected your request!, reason: {reason}"

def execute( name, arguments):
    call_id = str(uuid.uuid4())
    start_time = time.time()

    # Record the attempt before executing anything.
    log_tool_call(
        call_id=call_id,
        event="started",
        tool_name=name,
        arguments=arguments,
        status="pending"
    )

    tool = available_tools.get(name)

    if tool is None:

        error = "Unknown or unavailable tool."

        log_tool_call(
            call_id, "finished", name, arguments,
            "rejected", error=error
        )

        return "[ERROR] " + error

    if not isinstance(arguments, dict):

        error = "Arguments must be a JSON object."

        log_tool_call(
            call_id, "finished", name, arguments,
            "rejected", error=error
        )

        return "[ERROR] " + error

    try:

        result = tool(**arguments)

        duration = round(
            (time.time() - start_time) * 1000,
            2
        )

        status = (
            "completed_with_error"
            if isinstance(result, str)
            and result.startswith("[ERROR]")
            else "success"
        )

        log_tool_call(
            call_id=call_id,
            event="finished",
            tool_name=name,
            arguments=arguments,
            status=status,
            duration_ms=duration,
            error=result if status == "completed_with_error" else None
        )

        return result

    except TypeError as e:

        error = "Invalid tool arguments: {}".format(e)

        log_tool_call(
            call_id, "finished", name, arguments,
            "failed",
            duration_ms=round((time.time() - start_time) * 1000, 2),
            error=error
        )

        return "[ERROR] " + error

    except Exception as e:

        error = "{}: {}".format(type(e).__name__, e)

        log_tool_call(
            call_id, "finished", name, arguments,
            "failed",
            duration_ms=round((time.time() - start_time) * 1000, 2),
            error=error
        )

        return "[ERROR] Tool execution failed: {}".format(e)