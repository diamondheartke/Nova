import importlib
import unittest


class Test:
    def __init__(self, test_type):
        self.test_type = test_type

    def run(self):
        print("------ Running {} tests on {} ------".format(
            self.test_type.test_name, self.test_type.target
        ))
        self.test_type.run()


class ToolsTest:
    def __init__(self):
        self.test_name = "Tools"
        self.target = "central registry, built-in registration and executor"

    def run(self):
        suite = unittest.defaultTestLoader.discover(
            start_dir="tests/tools",
            pattern="test_*.py"
        )
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise SystemExit(1)


class UITest:
    def __init__(self):
        self.uis = {
            "sciter": {
                "module": "nova_ai.modules.output.sciter_ui",
                "test": "tests/ui/sciter_test/index.html"
            }
        }
        self.ui_config = self.set_ui()
        self.test_name = "User Interface"
        self.target = self.ui_config[0]
        self.module = importlib.import_module(self.ui_config[1])
        self.test_path = self.ui_config[2]

    def set_ui(self):
        index = {str(idx): ui for idx, ui in enumerate(self.uis.keys())}
        print("Available UI tests:")
        for idx, ui in enumerate(self.uis.keys()):
            print("    {}. {}".format(idx, ui))
        while True:
            prompt = input("Which UI shall we test?: ").strip()
            if prompt in index:
                break
            print("Invalid selection. Try again.")
        target = index[prompt]
        config = self.uis[target]
        return target, config["module"], config["test"]

    def run(self):
        ui_class = getattr(self.module, "UI")
        ui = ui_class()
        url = "http://127.0.0.1:8000/"
        print("[TEST] Loading Django page...")
        ui.load(url)
        print("[TEST] Document loaded:", ui.loaded)
        ui.run()


if __name__ == "__main__":
    available_tests = {
        "tools-test": ToolsTest,
        "ui-test": UITest
    }
    index = {str(idx): name for idx, name in enumerate(available_tests.keys())}
    print("Available tests:")
    for idx, name in enumerate(available_tests.keys()):
        print("    {}. {}".format(idx, name))
    while True:
        prompt = input("Which test shall we run?: ").strip()
        if prompt in index:
            break
        print("Invalid selection. Try again.")
    test_instance = available_tests[index[prompt]]()
    Test(test_instance).run()
