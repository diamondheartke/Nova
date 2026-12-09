class ToolsAcess:
    def __init__(self):
        pass

    def read_file(self, path):
        try:
            with open(path) as f:
                res = f.read()
        except FileNotFoundError as e:
            res = f"[ERROR] The file {e.filename} does not exist!"
        except Exception as e:
            res = f"[ERROR] Failed to red {e.filename}, error: {e}"

        return res