import subprocess

result=subprocess.run(["ls", "nova_ai"], check=True, text=True)

print(result)