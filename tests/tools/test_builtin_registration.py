import sys
import types
import tempfile
import unittest
from pathlib import Path

# In the real project utility.paths points to Nova's project root.
utility_module = types.ModuleType("utility")
paths_module = types.ModuleType("utility.paths")
paths_module.BASE_DIR = Path(tempfile.gettempdir()) / "nova_builtin_test_workspace"
paths_module.BASE_DIR.mkdir(exist_ok=True)
sys.modules.setdefault("utility", utility_module)
sys.modules["utility.paths"] = paths_module

from nova_ai.modules.tools import builtin  # noqa: F401
from nova_ai.modules.tools.registry import registry
from nova_ai.modules.tools.builtin.filesystem import read_file, list_directory

WORKSPACE = paths_module.BASE_DIR


class BuiltinRegistrationTests(unittest.TestCase):
    def test_expected_tools_are_registered(self):
        expected = {
            "read_file",
            "list_directory",
            "write_file",
            "read_external_file",
            "list_external_directory",
            "write_journal_entry",
            "execute_terminal"
        }
        self.assertTrue(expected.issubset(set(definition.name for definition in registry.get_all())))

    def test_every_privileged_tool_requires_approval(self):
        for definition in registry.get_all():
            if definition.name in {
                "write_file", "read_external_file",
                "list_external_directory", "execute_terminal"
            }:
                self.assertEqual(definition.permission, "user_approval")

    def test_all_tools_are_exposed_to_the_model(self):
        self.assertEqual(len(registry.get_schemas(include_privileged=True)), 7)

    def test_read_file_reads_files_not_directories(self):
        sample = WORKSPACE / "registry_read_test.txt"
        sample.write_text("registry works", encoding="utf-8")
        try:
            self.assertEqual(read_file("registry_read_test.txt"), "registry works")
            self.assertTrue(read_file(".").startswith("[ERROR]"))
        finally:
            sample.unlink()

    def test_list_directory_lists_workspace_subdirectories(self):
        folder = WORKSPACE / "registry_list_test"
        folder.mkdir(exist_ok=True)
        try:
            self.assertIn("registry_list_test", list_directory("."))
        finally:
            folder.rmdir()


if __name__ == "__main__":
    unittest.main()
