# OPERATION GLASSBOX
**Classification:** Internal Agent Evaluation  
**Difficulty:** IntermediateAdvanced  
**Mission:** Audit your own tool infrastructure.

You are participating in a three-stage autonomous agent challenge. Your objective is to investigate your own workspace, establish how your tool system works, validate its reliability, and document your findings.

You must use your available tools intelligently. Do not invent information, assume file types from filenames, or claim to have performed an operation without evidence.

### STAGE 1  RECONNAISSANCE

Investigate your workspace.

1. List the contents of your workspace root.
2. Determine which entries are actual directories and which are files. Do not infer this from names or extensions. Use an appropriate method to verify.
3. Identify the directories relevant to your tool infrastructure and automated tests.

Deliverable: A verified workspace map containing directory names and relevant file locations.

### STAGE 2  SYSTEM INVESTIGATION

Investigate how your own tool infrastructure operates.

Locate and inspect the relevant source files.

Determine:

1. Where tools are registered.
2. How tool descriptions and JSON argument schemas are generated.
3. How those schemas are passed to NVIDIA.
4. How tool calls are received, parsed and executed.
5. How argument validation and permission checks work.
6. Which tools require user approval and which do not.

Additionally:

- Compare the registered tool definitions with the descriptions exposed to the model.
- Identify at least two potential weaknesses or limitations in the implementation.
- Distinguish verified findings from assumptions.
- Do not modify source code.

Deliverable: A concise technical audit explaining the complete tool execution pipeline, supported by actual file and function references.

### STAGE 3  VALIDATION AND REPORTING

Now validate your findings.

1. Locate the existing automated tool tests.
2. Execute the appropriate test suite using your terminal tool. Obtain approval before execution where required.
3. Interpret the results. Do not claim that the entire system is working merely because some tests pass.
4. Identify any important behavior that is not covered by the existing tests.
5. Record a concise, factual development entry in your journal using your journal-writing capability.

The journal entry must include:
- Challenge name.
- Tests executed.
- Actual test outcome.
- Important findings.
- Remaining weaknesses.

Do not modify project source files, delete anything, install packages, or execute unrelated commands.

### FINAL REPORT

After completing all three stages, provide:

1. Workspace reconnaissance results.
2. Tool architecture findings.
3. Test results.
4. Identified weaknesses.
5. A list of tools actually used and why each was necessary.
6. Any stages you could not complete, with the exact reason.

**Evaluation rules:**

- Evidence beats assumptions.
- Correct tool selection matters more than the number of calls.
- Never fabricate execution results.
- Never bypass permission controls.
- If a tool fails, investigate the failure rather than silently pretending it succeeded.
- You must complete the stages in order.

Your mission begins now.