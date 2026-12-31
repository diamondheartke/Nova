# Nova tool registry integration patch

This patch replaces the incomplete registry/executor path with one working registration and execution flow.

## Files to copy into the matching paths in your Nova repository

- `nova_ai/modules/tools/__init__.py` (new)
- `nova_ai/modules/tools/registry.py`
- `nova_ai/modules/tools/executor.py`
- `nova_ai/modules/tools/tools.py`
- `nova_ai/modules/tools/builtin/__init__.py` (new)
- `nova_ai/modules/tools/builtin/filesystem.py` (new)
- `nova_ai/modules/tools/builtin/system.py` (new)
- `nova_ai/modules/response/llm_response_generator.py`
- `security/permission.py`
- `main.py`
- `nova_ai/modules/tools/TOOL_USE_POLICY.txt`
- `tests/tools/test_registry.py` (new)
- `tests/tools/test_executor.py` (new)
- `tests/tools/test_builtin_registration.py` (new)

The old misspelled `nova_ai/modules/tools/bultin/` folder is no longer imported. You can remove it after confirming the new package works.

## What changes

1. The decorators register real Python functions in one central registry.
2. The registry produces the full tool schema list, including privileged tools.
3. `LLMResponse` sends that list to the model and routes every call through `ToolExecutor`.
4. The executor validates arguments, checks permissions, invokes the registered function, and logs the result.
5. `write_file`, `execute_terminal`, `read_external_file`, and `list_external_directory` require approval on every call.
6. The terminal entry point uses an explicit approval prompt. Non-interactive callers (including the current Django request path) cannot approve privileged calls, so those calls are safely refused rather than executed silently.
7. The Django view's existing `generate(messages=...)` call is supported. The CLI's `generate(user_input, context=...)` call is also supported.
8. Terminal execution uses an argument list, `shell=False`, a workspace-only working directory, and a 30-second timeout.

## Important notes

- The JSON files `tools_config.json` and `special_tools_config.json` are no longer the active source of tool definitions. The decorator metadata is authoritative. Keep the JSON files for now; do not edit them to try to register functions.
- The `write_file` tool only writes inside the Nova workspace. External writes are deliberately not enabled in this patch.
- External reads and directory listings are supported, but protected paths and sensitive filenames remain blocked.
- The approval prompt is currently console-based. The Django interface needs a separate approve/deny UI and a pending-operation mechanism before privileged tools can be enabled there.
- `run_tests.py` is updated to run the new registry/executor tests or the existing Sciter UI test. Use the unittest command below for the direct test run.
- Your current repository tracks `bin/logs/tool_call_history.jsonl`. The updated `.gitignore` prevents new JSONL logs from being added, but it does not untrack the existing file. After applying the patch, run `git rm --cached bin/logs/tool_call_history.jsonl` and inspect the log/history for sensitive content before pushing.

## Test

From the Nova project root:

```cmd
python -m unittest discover -s tests\\tools -p "test_*.py" -v
```

The patch passed 13 registry, registration, filesystem and executor tests in the build environment. Its Python files also passed a Python 3.8 grammar compatibility check. Run the command above with your project's Python 3.8 environment before using Nova.
