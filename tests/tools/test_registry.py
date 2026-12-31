import unittest

from nova_ai.modules.tools.registry import ToolRegistry


class ToolRegistryTests(unittest.TestCase):
    def test_decorator_registers_callable_and_schema(self):
        registry = ToolRegistry()

        @registry.register(
            name="echo",
            description="Return the supplied text.",
            parameters={
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
                "additionalProperties": False
            }
        )
        def echo(text):
            return text

        definition = registry.get("echo")
        self.assertIsNotNone(definition)
        self.assertIs(definition.function, echo)
        self.assertEqual(definition.function("hello"), "hello")
        self.assertEqual(registry.get_schemas()[0]["function"]["name"], "echo")

    def test_duplicate_registration_is_rejected(self):
        registry = ToolRegistry()
        decorator = registry.register("echo", "Echo", {"type": "object"})
        decorator(lambda: None)
        with self.assertRaises(ValueError):
            registry.register("echo", "Echo again", {"type": "object"})(lambda: None)

    def test_privileged_tools_are_included_by_default(self):
        registry = ToolRegistry()
        registry.register("safe", "Safe", {"type": "object"})(lambda: None)
        registry.register("danger", "Danger", {"type": "object"}, permission="user_approval")(lambda: None)
        self.assertEqual(len(registry.get_schemas()), 2)
        self.assertEqual(len(registry.get_schemas(include_privileged=False)), 1)


if __name__ == "__main__":
    unittest.main()
