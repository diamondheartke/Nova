"""Central registry for Nova's callable tools (Python 3.8 compatible)."""

import copy
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional


@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: Dict[str, Any]
    function: Callable
    permission: str = "none"
    risk: str = "low"


class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, name, description, parameters,
                 permission="none", risk="low"):
        if not isinstance(name, str) or not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name):
            raise ValueError("Tool name must be a valid Python-style identifier.")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("Tool description cannot be empty.")
        if not isinstance(parameters, dict) or parameters.get("type") != "object":
            raise ValueError("Tool parameters must be a JSON Schema object.")
        if permission not in ("none", "workspace_read", "user_approval"):
            raise ValueError("Unsupported permission level: {}".format(permission))
        if risk not in ("low", "medium", "high", "elevated"):
            raise ValueError("Unsupported risk level: {}".format(risk))

        def decorator(function):
            if name in self.tools:
                raise ValueError("Tool already registered: {}".format(name))
            if not callable(function):
                raise TypeError("Registered tool must be callable.")
            self.tools[name] = ToolDefinition(
                name=name,
                description=description.strip(),
                parameters=copy.deepcopy(parameters),
                function=function,
                permission=permission,
                risk=risk
            )
            return function
        return decorator

    def get(self, name):
        return self.tools.get(name)

    def get_all(self):
        return list(self.tools.values())

    def get_schemas(self, include_privileged=True):
        schemas = []
        for definition in self.tools.values():
            if not include_privileged and definition.permission == "user_approval":
                continue
            schemas.append({
                "type": "function",
                "function": {
                    "name": definition.name,
                    "description": definition.description,
                    "parameters": copy.deepcopy(definition.parameters)
                }
            })
        return schemas


registry = ToolRegistry()
tool = registry.register
