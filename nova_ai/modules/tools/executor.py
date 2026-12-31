"""Single execution path for all registered Nova tools."""

import json
import time
import uuid
from datetime import datetime

from utility.paths import BASE_DIR
from nova_ai.modules.tools.registry import registry as default_registry
from security.permission import PermissionManager

LOG_DIR = BASE_DIR / "bin" / "logs"
LOG_PATH = LOG_DIR / "tool_call_history.jsonl"


class ToolExecutor:
    def __init__(self, permission_manager=None, tool_registry=None):
        self.permission_manager = permission_manager or PermissionManager()
        self.registry = tool_registry or default_registry

    def _sanitize_arguments(self, value):
        sensitive = ("password", "secret", "token", "api_key", "apikey", "credential", "private_key", "content", "api_token", "api_tokens")
        if isinstance(value, dict):
            cleaned = {}
            for key, item in value.items():
                if any(word in str(key).lower() for word in sensitive):
                    cleaned[key] = "[REDACTED]"
                else:
                    cleaned[key] = self._sanitize_arguments(item)
            return cleaned
        if isinstance(value, list):
            return [self._sanitize_arguments(item) for item in value]
        return value

    def log_tool_call(self, call_id, event, tool_name, arguments, status,
                      duration_ms=None, error=None, permission="none"):
        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            entry = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "call_id": call_id,
                "event": event,
                "tool": tool_name,
                "arguments": self._sanitize_arguments(arguments),
                "status": status,
                "duration_ms": duration_ms,
                "error": error,
                "permission": permission
            }
            with open(str(LOG_PATH), "a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            # Logging failure must not silently change the tool's result.
            pass

    def validate(self, definition, arguments):
        schema = definition.parameters
        properties = schema.get("properties", {})
        required = schema.get("required", [])

        missing = [key for key in required if key not in arguments]
        if missing:
            raise ValueError("Missing required argument(s): {}".format(", ".join(missing)))

        if schema.get("additionalProperties", True) is False:
            unknown = [key for key in arguments if key not in properties]
            if unknown:
                raise ValueError("Unexpected argument(s): {}".format(", ".join(unknown)))
        
        expected_types = {
            "string": str,
            "boolean": bool,
            "integer": int,
            "number": (int, float),
            "object": dict,
            "array": list
        }
        for key, value in arguments.items():
            spec = properties.get(key)
            if not spec:
                continue
            expected = spec.get("type")
            python_type = expected_types.get(expected)
            if python_type is not None:
                if expected == "integer" and isinstance(value, bool):
                    raise ValueError("Argument '{}' must be an integer.".format(key))
                if not isinstance(value, python_type):
                    raise ValueError("Argument '{}' must be of type {}.".format(key, expected))
            if "enum" in spec and value not in spec["enum"]:
                raise ValueError("Argument '{}' must be one of: {}".format(key, spec["enum"]))
            if expected == "array" and "items" in spec:
                item_type = expected_types.get(spec["items"].get("type"))
                if item_type and not all(isinstance(item, item_type) for item in value):
                    raise ValueError("Every item in '{}' must be {}.".format(key, spec["items"].get("type")))

    def execute(self, name, arguments):
        call_id = str(uuid.uuid4())
        started = time.time()
        definition = self.registry.get(name)

        if definition is None:
            return {"ok": False, "status": "rejected", "error": "Unknown or unavailable tool."}
        if not isinstance(arguments, dict):
            return {"ok": False, "status": "rejected", "error": "Arguments must be a JSON object."}

        self.log_tool_call(call_id, "started", name, arguments, "pending", permission=definition.permission)
        try:
            self.validate(definition, arguments)
            decision = self.permission_manager.check(definition, arguments)
            if decision == "approval_required":
                error = "This interface cannot approve privileged operations. The operation was not executed."
                self.log_tool_call(call_id, "finished", name, arguments, "approval_required",
                                   round((time.time() - started) * 1000, 2), error, definition.permission)
                return {"ok": False, "status": "approval_required", "error": error}
            if decision != "allowed":
                error = "User denied permission for this operation."
                self.log_tool_call(call_id, "finished", name, arguments, "denied",
                                   round((time.time() - started) * 1000, 2), error, definition.permission)
                return {"ok": False, "status": "denied", "error": error}

            result = definition.function(**arguments)
            failed = isinstance(result, str) and result.startswith("[ERROR]")
            if isinstance(result, dict) and result.get("success") is False:
                failed = True
            status = "completed_with_error" if failed else "success"
            self.log_tool_call(
                call_id, "finished", name, arguments, status,
                round((time.time() - started) * 1000, 2),
                str(result) if failed else None, definition.permission
            )
            return {"ok": not failed, "status": status, "result": result}
        except Exception as exc:
            error = "{}: {}".format(type(exc).__name__, exc)
            self.log_tool_call(
                call_id, "finished", name, arguments, "failed",
                round((time.time() - started) * 1000, 2), error, definition.permission
            )
            return {"ok": False, "status": "failed", "error": error}
