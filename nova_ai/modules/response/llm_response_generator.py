
import json
import os
import time

from openai import OpenAI, APIConnectionError

from utility.functions import load_json
from utility.paths import BASE_DIR
from nova_ai.modules.tools import builtin  # noqa: F401 - decorator registration side effects
from nova_ai.modules.tools.registry import registry
from nova_ai.modules.tools.executor import ToolExecutor
from security.permission import PermissionManager, console_approval

CONFIG_DIR = BASE_DIR / "configurations"
PERSONALITY_PATH = CONFIG_DIR / "personality_config.json"
LLM_CONFIG_PATH = CONFIG_DIR / "llm_config.json"
TOOL_POLICY_PATH = (
    BASE_DIR / "nova_ai" / "modules" / "tools" / "TOOL_USE_POLICY.txt"
)

# Tool execution limits per generate() invocation.
MAX_TOOL_ROUNDS = 30
MAX_TOOL_CALLS = 50


class LLMResponse:
    def __init__(
        self,
        model="nvidia/nemotron-3.5-super-vl-120b-a12b",
        interactive_approval=False
    ):
        self.model = model

        approval_handler = (
            console_approval if interactive_approval else None
        )

        self.tool_executor = ToolExecutor(
            PermissionManager(approval_handler)
        )

        self.tool_description = registry.get_schemas(
            include_privileged=True
        )

        self.personality = load_json(PERSONALITY_PATH)
        self.llm_config = load_json(LLM_CONFIG_PATH)

        api_key = os.environ.get("NVIDIA_API_TOKEN")

        if not api_key:
            raise EnvironmentError(
                "NVIDIA_API_TOKEN environment variable is missing."
            )

        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )

        personality_prompt = (
            "You are Nova, an AI desktop assistant. The following JSON defines "
            "your identity, personality, user context, communication style, "
            "and behavioral rules. Follow it.\n\n"
            + json.dumps(
                self.personality,
                indent=2,
                ensure_ascii=False
            )
        )

        self.messages = [
            {
                "role": "system",
                "content": "Welcome Nova, boot time is {}".format(
                    self.get_time()
                )
            },
            {
                "role": "system",
                "content": personality_prompt
            }
        ]

        try:
            with open(
                str(TOOL_POLICY_PATH),
                "r",
                encoding="utf-8"
            ) as handle:
                self.messages.append({
                    "role": "system",
                    "content": handle.read()
                })

        except OSError:
            pass

    def get_time(self):
        return time.strftime("%d/%m/%Y-%H:%M:%S")

    def _tool_result_text(self, result):
        if isinstance(result, str):
            return result

        return json.dumps(
            result,
            ensure_ascii=False
        )

    def _build_request_messages(
        self,
        user_input=None,
        context=None,
        messages=None
    ):
        request_messages = list(self.messages)

        # Django supplies complete history through messages.
        # The terminal interface supplies history through context.
        history = messages if messages is not None else context

        if history is not None:
            if not isinstance(history, list):
                raise TypeError(
                    "Conversation history must be a list of messages"
                )

            request_messages.extend(history)

            if user_input is not None:
                last_message = history[-1] if history else {}

                if (
                    last_message.get("role") != "user"
                    or last_message.get("content") != user_input
                ):
                    request_messages.append({
                        "role": "user",
                        "content": user_input
                    })

        elif user_input is not None:
            request_messages.append({
                "role": "user",
                "content": user_input
            })

        else:
            raise ValueError(
                "Provide user_input, context, or messages."
            )

        return request_messages

    def _build_api_params(self, request_messages):
        params = {
            "model": self.model,
            "messages": request_messages,
            "temperature": self.llm_config.get("temperature", 1),
            "top_p": self.llm_config.get("top_p", 0.95),
            "max_tokens": self.llm_config.get("max_tokens", 16384),
            "stream": False,
            "tools": self.tool_description,
            "tool_choice": "auto"
        }

        for key in (
            "parallel_tool_calls",
            "seed",
            "extra_body"
        ):
            value = self.llm_config.get(key)

            if value is not None:
                params[key] = value

        return params

    def generate(
        self,
        user_input=None,
        context=None,
        messages=None
    ):
        request_messages = self._build_request_messages(
            user_input=user_input,
            context=context,
            messages=messages
        )

        tool_rounds = 0
        tool_calls_executed = 0

        try:
            while True:
                params = self._build_api_params(
                    request_messages
                )

                completion = (
                    self.client.chat.completions.create(**params)
                )

                assistant_message = (
                    completion.choices[0].message
                )

                # No tool call: Nova has completed her response.
                if not assistant_message.tool_calls:
                    return assistant_message.content or ""

                # Preserve the assistant's tool-call request.
                request_messages.append(
                    assistant_message.model_dump(
                        exclude_none=True
                    )
                )

                # Stop if the round budget is exhausted.
                if tool_rounds >= MAX_TOOL_ROUNDS:
                    return (
                        "[INCOMPLETE] Maximum tool execution rounds "
                        "reached. Some requested operations may remain "
                        "unfinished. Report completed work and "
                        "outstanding tasks honestly."
                    )

                tool_rounds += 1

                for tool_call in assistant_message.tool_calls:

                    # Stop if the individual execution budget is exhausted.
                    if tool_calls_executed >= MAX_TOOL_CALLS:
                        return (
                            "[INCOMPLETE] Maximum individual tool "
                            "execution limit reached. Some requested "
                            "operations may remain unfinished. Report "
                            "completed work and outstanding tasks honestly."
                        )

                    tool_name = tool_call.function.name

                    try:
                        arguments = json.loads(
                            tool_call.function.arguments
                        )

                    except (
                        json.JSONDecodeError,
                        TypeError
                    ):
                        arguments = None

                    result = self.tool_executor.execute(
                        tool_name,
                        arguments
                    )

                    tool_calls_executed += 1

                    request_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": self._tool_result_text(result)
                    })

        except APIConnectionError as exc:
            raise RuntimeError(
                "Failed to connect to NVIDIA API."
            ) from exc

        except Exception as exc:
            raise RuntimeError(
                "Error generating Nova's response: {}".format(exc)
            ) from exc
