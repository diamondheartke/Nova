from dataclasses import dataclass
from typing import Callable

@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: dict
    function: Callable
    permission: str = "none"
    risk: str = "low"

class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(
        self,
        name,
        description,
        parameters,
        permission="none",
        risk="low"
    ):

        def decorator(function):
            if name in self.tools:(f"Tool already registered: {name}")

            self.tools[name] = ToolDefinition(
                name=name,
                description=description,
                parameters=parameters,
                function=function,
                permission=permission,
                risk=risk
            )

            return function

        return decorator

    def get(self, name):
        return self.tools.get(name)

    def get_schemas(self, include_privileged=True):
        schemas = []

        for tool in self.tools.values():

            if (not include_privileged and tool.permission != "none"):
                continue

            schemas.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters
                }
            })

        return schemas

registry = ToolRegistry()
tool = registry.register