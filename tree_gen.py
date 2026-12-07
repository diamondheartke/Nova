import os

EXCLUDED_DIRS = {"__pycache__", "Lib", "Scripts", ".git", "nova"}
EXCLUDED_FILES = {".env"}
EXCLUDED_PATHS = {
    os.path.normpath("soulnote/Lib"),
    os.path.normpath("soulnote/Scripts"),
    os.path.normpath("soulnote/.env"),
}

def generate_tree(root=".", output="tree.txt"):
    root = os.path.abspath(root)

    with open(output, "w", encoding="utf-8") as out:
        for current, dirs, files in os.walk(root):
            dirs[:] = [
                d for d in dirs
                if d not in EXCLUDED_DIRS
                and os.path.normpath(os.path.join(current, d)) not in EXCLUDED_PATHS
            ]

            relative = os.path.relpath(current, root)
            if relative != ".":
                out.write(f"{relative}/\n")

            for file in sorted(files):
                full_path = os.path.normpath(os.path.join(current, file))
                relative_file = os.path.relpath(full_path, root)

                if file == ".env" and relative_file.replace("\\", "/") == "soulnote/.env":
                    continue

                out.write(f"    {relative_file}\n")

    print(f"Directory listing saved to {output}")

generate_tree()
