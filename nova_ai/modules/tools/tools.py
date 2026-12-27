# nova_ai/modules/tools/tools.py

from __future__ import annotations

import os
import json
import fnmatch

import uuid
import time
from datetime import datetime

import subprocess

from pathlib import Path

from utility.functions import load_json
from utility.paths import BASE_DIR

# Search engine
from html.parser import HTMLParser
import urllib.parse
import urllib.request

from security.permission import ask_permission

LOG_DIR = BASE_DIR / "bin" / "logs"
LOG_PATH = LOG_DIR / "tool_call_history.jsonl"


TOOL_CONFIG_PATH = (
	BASE_DIR / "nova_ai" / "modules" / "tools" / "tools_config.json"
)

SPECIAL_TOOL_CONFIG_PATH = (
	BASE_DIR / "nova_ai" / "modules" / "tools" / "special_tools_config.json"
)


class ToolsAccess:

	# Directories Nova must never access.
	BLOCKED_DIRS = {
		".git",
		".ssh",
		".aws",
		".config",
		".venv",
		"venv",
		"nova",
		"__pycache__",
		"node_modules",
		"security"
	}

	# Explicitly blocked filenames.
	BLOCKED_FILES = {
		"credentials.json",
		"secrets.json",
		"secrets.yaml",
		"secrets.yml",
		"token.json",
		"service-account.json",
		"service_account.json",
		"id_rsa",
		"id_ed25519",
		"tool_call_history.jsonl",
		"nova_test_json_file.json", # Not intended only for testing purposes
	}

	# Filename patterns for sensitive files.
	BLOCKED_PATTERNS = {
		".env",
		".env.*",
		"*.pem",
		"*.key",
		"*.p12",
		"*.pfx",
		"*.ppk",
		"*secret*",
		"*credential*",
		"*password*",
		"*api_key*",
		"*apikey*",
		"*access_token*",
		"*refresh_token*",
		"*private_key*",
	}

	# Sensitive file extensions.
	BLOCKED_EXTENSIONS = {
		".pem",
		".key",
		".p12",
		".pfx",
		".ppk",
	}

	MAX_FILE_SIZE = 2_000_000  # 2 MB

	def __init__(self):

		config = load_json(TOOL_CONFIG_PATH)
		self.special_config = load_json(SPECIAL_TOOL_CONFIG_PATH)

		self.ask_permission = ask_permission

		self.tool_description = config["tools"]

		self.available_tools = {
			"read_file": self.read_file,
			"list_directory": self.list_directory,
			"list_speacial_tools": self.list_speacial_tools,
			"write_journal_entry": self.write_journal_entry,
			"execute_terminal": self.execute_terminal
		}

	
	def _sanitize_arguments(self, arguments):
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
					sanitized[key] = self._sanitize_arguments(value)

			return sanitized

		if isinstance(arguments, list):
			return [
				self._sanitize_arguments(item)
				for item in arguments
			]

		return arguments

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
		"""Write a structured tool-call audit event."""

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


	def is_blocked(self, path):

		parts = [part.lower() for part in path.parts]

		filename = path.name.lower()
		extension = path.suffix.lower()

		# Check directory names.
		if any(part in self.BLOCKED_DIRS for part in parts[:-1]):
			return True

		# Check explicitly blocked filenames.
		if filename in self.BLOCKED_FILES:
			return True

		# Check sensitive extensions.
		if extension in self.BLOCKED_EXTENSIONS:
			return True

		# Check filename patterns.
		for pattern in self.BLOCKED_PATTERNS:

			if fnmatch.fnmatchcase(filename, pattern):
				return True

		return False
		
	"""def search_ddg(self, query: str, max_results: int = 5, region: str = "wt-wt", timelimit: str = None) -> list[dict]:

		#Searches DuckDuckGo and returns a list of result dictionaries.
		#timelimit options: 'd' (day), 'w' (week), 'm' (month), 'y' (year)
		backends = ("api", "html", "lite")
		last_error = None
		try:
			with DDGS(timeout=20) as ddgs: # 20 sec timeout
				results = ddgs.text(
					keywords=query,
					region=region.lower(),
					safesearch="moderate",
					timelimit=timelimit,
					max_results=max_results,
					backend="auto"
				)
			return list(results) if results else []
		except DuckDuckGoSearchException as e:
				last_error = f"{type(e).__name__}: {e}"
				print(f"DuckDuckGo search failed: {last_error}")
		except Exception as e:
				last_error = f"{type(e).__name__}: {e}"
				print(f"Unexpected search error: {e}")
					
		return [{"error": last_error or "No results returned."}]"""
	
	def speacial_read(self, path):
		try:
			requested_path = Path(path).resolve()
			if requested_path.stat().st_size > self.MAX_FILE_SIZE:
					return "[ERROR] File exceeds the 2 MB reading limit."

			with open(requested_path, "r", encoding="utf-8") as f:
				print("[DEBUG] Executing speacial read")
				return f.read()
			
		except Exception as e:
			return "[ERROR] Failed to read file: {}".format(e)

	def list_speacial_tools(self) -> None:
		return self.special_config["tools"]

	def read_file(self, path, permission=False) -> str:

		try:
			requested_path = Path(path)

			if permission:
				path_split = os.path.split(requested_path)
				permit = input(f"[Permission request] Diamond Nova has raised a permission request to read {path_split[1]} located in {path_split[0]}. Do you permit(Y|N): ").lower().strip()
				if permit == "y":
					print("[DEBUG] using special read!")
					return self.speacial_read(requested_path)
				else:
					reason = input("Alright then, enter the reason for denial: ")
					return f"[ERROR] Access denied: Diamond denied your request to read the file, reason: {reason}"

			if not requested_path.is_absolute():
				requested_path = BASE_DIR / requested_path

			requested_path = requested_path.resolve()
			allowed_root = BASE_DIR.resolve()

			# Workspace boundary.
			common = os.path.commonpath([
				os.path.normcase(str(allowed_root)),
				os.path.normcase(str(requested_path))
			])

			if common != os.path.normcase(str(allowed_root)):
				return "[ERROR] Access denied: outside workspace."

			# Blacklist verification.
			if self.is_blocked(requested_path):
				return "[ERROR] Access denied: restricted file or directory."

			if not requested_path.is_dir():
				return "[ERROR] Directory does not exist."

			# File-size restriction.
			if requested_path.stat().st_size > self.MAX_FILE_SIZE:
				return "[ERROR] File exceeds the 2 MB reading limit."

			with open(requested_path, "r", encoding="utf-8") as f:
				return f.read()

		except UnicodeDecodeError:
			return "[ERROR] This file is not valid UTF-8 text."

		except Exception as e:
			return "[ERROR] Failed to read file: {}".format(e)
	

	def list_directory(self, path="root") -> list: 
		"""Lists the specified directory and returns. By default displays the Nova workspace"""
		allowed_root = BASE_DIR.resolve()

		if path == "root":
			return os.listdir(BASE_DIR.resolve())
		
		requested_path = Path(path).resolve()
		
		if path != os.path.normcase(str(allowed_root)):
			return "[ERROR] Access denied: outside workspace. User denied access, No permission granted"

		# Blacklist verification.
		if self.is_blocked(requested_path):
			return "[ERROR] Access denied: restricted file or directory."

		if not requested_path.is_file():
			return "[ERROR] Folder does not exist. User denied access, No permission granted"

		return os.listdir(Path(path).resolve())
	
	def write_journal_entry(self, entry: str, timestamp=False) -> None: 
		try:
			with open(BASE_DIR / "journal/nova.md", "+a", encoding="utf-8") as f:
				if timestamp:
					f.write(f"{entry}\n\n Nova - TimeStamp: {datetime.utcnow().isoformat() + 'Z'}")
				f.write(entry)
				return "Success! Written entry to diary"
		except Exception as e:
			return f"[ERROR] Failed to write an entry {e}"

	def execute_terminal(self, command: str, flags: list):
		try:
			#allowed = False
			run = True
			while run:
				#if not allowed:
					#return "Permission request sent. Waiting for user's approval!"
				permit = input(f"Do you wish to allow Nova to run {command} with flags: {flags} (Y|N): ").lower().strip()
				if permit == "y":
					chain = ["title", "Nova-Execution", "&&", command].extend(flags)
					result = subprocess.run(chain, check=True, text=True)
					return result
				else:
					reason = input("Reason to cancel shell execution: ")
					run=False
					return f"[ERROR] Access denied: User denied approval. Reason: {reason}"
		except Exception as e:
			return f"[ERROR] Failed to execute shell command {e}"
	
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

		tool = self.available_tools.get(name)

		if tool is None:

			error = "Unknown or unavailable tool."

			self.log_tool_call(
				call_id, "finished", name, arguments,
				"rejected", error=error
			)

			return "[ERROR] " + error

		if not isinstance(arguments, dict):

			error = "Arguments must be a JSON object."

			self.log_tool_call(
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

			self.log_tool_call(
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

			return "[ERROR] Tool execution failed: {}".format(e)
