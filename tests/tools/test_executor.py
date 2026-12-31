import sys
import types
import tempfile
import unittest
from pathlib import Path

# The production project supplies utility.paths; tests use a temporary workspace.
utility_module = types.ModuleType("utility")
paths_module = types.ModuleType("utility.paths")
paths_module.BASE_DIR = Path(tempfile.gettempdir()) / "nova_registry_test_workspace"
paths_module.BASE_DIR.mkdir(exist_ok=True)
sys.modules.setdefault("utility", utility_module)
sys.modules["utility.paths"] = paths_module

from nova_ai.modules.tools.registry import ToolRegistry
from nova_ai.modules.tools.executor import ToolExecutor


class AllowAll:
    def check(self, definition, arguments):
        return "allowed"


class DenyAll:
    def check(self, definition, arguments):
        return "denied"


class NoApprovalHandler:
    def check(self, definition, arguments):
        return "approval_required"


class ApproveAll:
    def __init__(self):
        self.calls = 0

    def check(self, definition, arguments):
        self.calls += 1
        return "allowed"


class ToolExecutorTests(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register(
            "multiply", "Multiply two integers.",
            {
                "type": "object",
                "properties": {"left": {"type": "integer"}, "right": {"type": "integer"}},
                "required": ["left", "right"],
                "additionalProperties": False
            }
        )(lambda left, right: left * right)

    def test_executes_registered_tool(self):
        executor = ToolExecutor(AllowAll(), self.registry)
        result = executor.execute("multiply", {"left": 6, "right": 7})
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 42)

    def test_rejects_missing_arguments(self):
        executor = ToolExecutor(AllowAll(), self.registry)
        result = executor.execute("multiply", {"left": 6})
        self.assertFalse(result["ok"])
        self.assertIn("Missing required", result["error"])

    def test_approved_privileged_operation_runs_after_check(self):
        self.registry.register(
            "privileged", "Privileged operation.", {"type": "object"},
            permission="user_approval"
        )(lambda: "ran")
        approver = ApproveAll()
        executor = ToolExecutor(approver, self.registry)
        result = executor.execute("privileged", {})
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], "ran")
        self.assertEqual(approver.calls, 1)

    def test_privileged_operation_requires_an_approval_handler(self):
        self.registry.register(
            "privileged", "Privileged operation.", {"type": "object"},
            permission="user_approval"
        )(lambda: "should not run")
        executor = ToolExecutor(NoApprovalHandler(), self.registry)
        result = executor.execute("privileged", {})
        self.assertEqual(result["status"], "approval_required")

    def test_denied_operation_is_not_executed(self):
        self.registry.register(
            "privileged", "Privileged operation.", {"type": "object"},
            permission="user_approval"
        )(lambda: "should not run")
        executor = ToolExecutor(DenyAll(), self.registry)
        result = executor.execute("privileged", {})
        self.assertEqual(result["status"], "denied")


if __name__ == "__main__":
    unittest.main()
