import json
import uuid
import time
from datetime import datetime

from nova_ai.modules.tools.registry import registry

from utility.paths import BASE_DIR

LOG_DIR = BASE_DIR / "bin" / "logs"
LOG_PATH = LOG_DIR / "tool_call_history.jsonl"

class PermissionRequired(Exception):
    def __init__(self, tool, arguments):
        self.tool = tool
        self.arguments = arguments

class ToolExecutor:
    def __init__(self, permission_manager):
        self.permission_manager = permission_manager
		
    def log_tool_call(
		self,
		call_id,
		event,
		tool_name,
		arguments,
		status,
		duration_ms=None,
		error=None
	):
		"""Write a structured tool-call audit event"""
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
			"type": "normal"
		}

		with open(LOG_PATH, "a", encoding="utf-8") as log_file:
			log_file.write(
				json.dumps(entry, ensure_ascii=False) + "\n"
			)
			
    def validate(self, definition, arguments):
        # JSON Schema validation goes here.
        pass

    def execute(self, name, arguments):
		call_id = str(uuid.uuid4())
		start_time = time.time()

		# Record the attempt before executing anything.
		self.log_tool_call(
			call_id=call_id,
			event="started",
			tool_name=name,
			arguments=arguments,
			status="pending"
		)


		definition = registry.get(name)

		if definition is None:

			error = "Unknown or unavailable tool."

			self.log_tool_call(
				call_id, "finished", name, arguments,
				"rejected", error=error
			)

			return {
				"ok": False,
				"error": error
            }

		if not isinstance(arguments, dict):

			error = "Arguments must be a JSON object."

			self.log_tool_call(
				call_id, "finished", name, arguments,
				"rejected", error=error
			)

			return {
				"ok": False,
				"error": error
            }

		try:
			# Validate arguments before permission checks.
            # Replace this with actual JSON Schema validation.
            self.validate(definition, arguments)

            # Ask permission manager whether execution
            # is allowed or requires user approval.
            decision = self.permission_manager.check(
                definition,
                arguments
            )

            if decision == "denied":
                return {
                    "ok": False,
                    "error": "Permission denied."
                }

            if decision == "approval_required":
                return {
                    "ok": False,
                    "status": "approval_required",
                    "tool": name,
                    "arguments": arguments
                }

            # Only execute after authorization.
			result = definition(**arguments)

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

			self.log_tool_call(
				call_id=call_id,
				event="finished",
				tool_name=name,
				arguments=arguments,
				status=status,
				duration_ms=duration,
				error=result if status == "completed_with_error" else None
			)

			return {
                "ok": True,
                "status": "completed",
                "result": result
            }

		except TypeError as e:

			error = "Invalid tool arguments: {}".format(e)

			self.log_tool_call(
				call_id, "finished", name, arguments,
				"failed",
				duration_ms=round((time.time() - start_time) * 1000, 2),
				error=error
			)

			return "[ERROR] " + error

		except Exception as e:

			error = "{}: {}".format(type(e).__name__, e)

			self.log_tool_call(
				call_id, "finished", name, arguments,
				"failed",
				duration_ms=round((time.time() - start_time) * 1000, 2),
				error=error
			)

			return {
                "ok": False,
                "status": "failed",
                "error": str(error)
            }
