import importlib

import urllib.request
import urllib.error

class Test:
    def __init__(self, test_type: object) -> None:
        self.test_type = test_type

    def run(self):
        print(f"------ Running test for {self.test_type.test_name} on {self.test_type.target} ------")
        self.test_type.run()

class UITest:
    def __init__(self) -> None:
        self.uis = {
            "sciter": {
                "module": "nova_ai.modules.output.sciter_ui",
                "test": "tests/ui/sciter_test/index.html"
                }
            }
        
        self.ui_config = self.set_ui()

        self.test_name = "UI Test"

        self.target = self.ui_config[0]
        self.module = importlib.import_module(self.ui_config[1])

        self.test_path = self.ui_config[2]
    
    def set_ui(self):
        index = {str(idx):ui for idx, ui in enumerate(self.uis.keys())}

        print("Available UI tests:")
        for idx, ui in enumerate(self.uis.keys()):
            print(f"    {str(idx)}. {ui}")

        while True:
            prompt = input("Which UI shall we test?: ").strip()

            if prompt in index:
                break

            print("Invalid selection. Try again.")

        target = index[prompt]
        config = self.uis[target]

        return (
            target, 
            config["module"], 
            config["test"]
        )
    
    def run(self):
        ui_class = getattr(self.module, "UI")

        ui = ui_class()

        url = "http://127.0.0.1:8000/"

        print("[TEST] Loading Django page...")

        ui.load(url)

        print("[TEST] Document loaded:", ui.loaded)

        ui.run()

if __name__ == "__main__":
    available_test = {
        "ui-test": UITest
    }
    index = {str(idx):test for idx, test in enumerate(available_test.keys())}

    print("Available tests:")
    for idx, test in enumerate(available_test):
        print(f"    {str(idx)}. {test}")

    while True:
        prompt = input("Which Test shall we run?: ").strip()

        if prompt in index:
            break

        print("Invalid selection. Try again.")

    test_type = available_test[index[prompt]]

    test_class = test_type()

    test = Test(test_type=test_class)

    test.run()
    
