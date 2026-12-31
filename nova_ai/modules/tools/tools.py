"""Compatibility facade; all tool calls pass through ToolExecutor."""

from nova_ai.modules.tools import builtin  # noqa: F401 - register built-ins
from nova_ai.modules.tools.registry import registry
from nova_ai.modules.tools.executor import ToolExecutor
from security.permission import PermissionManager


class ToolsAccess:
    def __init__(self):
        self.executor = ToolExecutor(PermissionManager())
        self.tool_description = registry.get_schemas(include_privileged=True)
        self.available_tools = {}
        for definition in registry.get_all():
            self.available_tools[definition.name] = self._wrapper(definition.name)

    def _wrapper(self, name):
        def invoke(**arguments):
            response = self.execute(name, arguments)
            if response.get("ok"):
                return response.get("result")
            return "[ERROR] {}".format(response.get("error", "Tool execution failed."))
        return invoke

    def execute(self, name, arguments):
        return self.executor.execute(name, arguments)

    def __getattr__(self, name):
        if registry.get(name) is None:
            raise AttributeError(name)
        return self._wrapper(name)
