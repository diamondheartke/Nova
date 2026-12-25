import importlib

import urllib.request
import urllib.error

class Test:
    def __init__(self, test_type: object) -> None:
        self.test_type = test_type

    def run(self):
        print(f"------ Running test for {self.test_type.test_name} on {self.test_type.target} ------")
        self.test_type.run()

class ToolsTest:
    def __init__(self) -> None:
        from nova_ai.modules.tools.tools import ToolsAccess
        self.toolsaccess = ToolsAccess()

        self.tools = {
            "read-file": {
                "name": self.toolsaccess.read_file,
                "arguments": {"path": 'tests\\tools\\read_file\\nova_test_json_file.json', "permission": True}
            },
            "list-directory": {
                "name": self.toolsaccess.list_directory,
                "arguments": {"path": "root"}
            },
            "list-special-tools": {
                "name": self.toolsaccess.list_speacial_tools,
                "arguments": {}
            },
            "write_journal_entry": {
                "name": self.toolsaccess.write_journal_entry,
                "arguments": {"entry": "Entry from run_test.py", "timestamp": "True"}
            },
            "execute-terminal": {
                "name": self.toolsaccess.execute_terminal,
                "arguments": {"command": "ls", "flags": ["C:\\Users\\User\\Desktop\\project\\Nexusai\\Nova\\tests\\tools\\read_file"]}
            },
            "ask-permission": {
                "name": self.toolsaccess.ask_permission,
                "arguments": {}
            }
        }

        self.special_tools = {
            "list-directory": {
                "name": "list_directory",
                "arguments": {"path": "tests\\tools\\read_file"}
            },
            "write-ile": {
                "name": "write_file",
                "arguments": {"path": "tests\\tools\\test_file.py", "content": "print('Test file successfully created!')", "encoding": "utf-8"}
            }
        }

        self.target = self.set_tool()

        self.test_name = "Tools"

    def set_tool(self):
        index = {str(idx):tool for idx, tool in enumerate(self.tools.keys())}

        print("\nAvailable Tools:")
        for idx, tool in enumerate(self.tools.keys()):
            print(f"    {str(idx)}. {tool}")

        while True:
            prompt = input("Which Tool shall we test? (\'*\' for all): ").strip()

            if "*" in prompt:
                return "All tools"

            if prompt in index:
                break

            print("Invalid selection. Try again.")

        target = index[prompt]

        return target

    def run(self):
        if self.target == "All tools":
            print("\nRunning test on all Tools")
            for key, val in self.tools.items():
                if key=="ask-permission":
                    continue
                result = self.execute(name=key, arguments=val.get("arguments"))
                print(result)
            
        elif self.target == "ask-permission":
            print("Running test on forbidden tools")
            for key, val in self.special_tools.items():
                result = self.toolsaccess.ask_permission(tool=val.get("name"), arguments=val.get("arguments"), reason="This is but a test function")
                print(result)

        else:
            print(f"\nRunning test on {self.target}")
            result = self.execute(name=self.target, arguments=self.tools.get(self.target).get("arguments"))    

            print(result)        

    def execute(self, name, arguments):
        tool = self.tools[name].get("name")

        try:
            result = tool(**arguments)
            if isinstance(result, list):
                return f"Success!\n{result}"
            
            return ("completed with an error\n" if isinstance(result, str) and result.startswith("[ERROR]") else "Success!\n")+result
        
        except TypeError as e:
            error = "Invalid tool arguments: {}".format(e)
            return "[ERROR] " + error
        
        except Exception as e:
            error = "{}: {}".format(type(e).__name__, e)
            return "[ERROR] Tool execution failed: {}".format(e)


class UITest:
    def __init__(self) -> None:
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
        "ui-test": UITest,
        "tools-test": ToolsTest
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
    
