
import os
import json

import time

from openai import OpenAI, APIConnectionError

from utility.functions import load_json
from utility.paths import BASE_DIR

from nova_ai.modules.tools.tools import ToolsAccess

CONFIG_DIR = BASE_DIR / "configurations"

PERSONALITY_PATH = CONFIG_DIR / "personality_config.json"
LLM_CONFIG_PATH = CONFIG_DIR / "llm_config.json"


class LLMResponse:

    def __init__(self, model="nvidia/nemotron-3.5-super-vl-120b-a12b"):
        self.model = model

        self.tools = ToolsAccess()
        self.tool_description = self.tools.tool_description

        # Load both configurations independently
        self.personality = load_json(PERSONALITY_PATH)
        self.llm_config = load_json(LLM_CONFIG_PATH)

        # API authentication
        api_key = os.environ.get("NVIDIA_API_TOKEN")

        if not api_key:
            raise EnvironmentError(
                "NVIDIA_API_TOKEN environment variable is missing."
            )

        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )

        # Initialize the system personality
        personality_prompt = (
            "You are Nova, an AI desktop assistant. "
            "The following JSON defines your identity, personality, "
            "user context, communication style, and behavioral rules. "
            "Follow these instructions throughout the conversation.\n\n"
            + json.dumps(
                self.personality,
                indent=2,
                ensure_ascii=False
            )
        )

        self.messages = [
            {
                "role": "system",
                "content": f"Welcome Nova, boot time is {self.get_time()}"
            },
            {
                "role": "system",
                "content": personality_prompt
            },
            {
                "role": "system",
                "content": "Before anything else Read journal/user.md compare it to your own journal in journal/nova.md and append missing details neccessary for your continuity. Talk to Diamond about what is new in his own entry."
            }
        ]

    def get_time(self):
        return time.strftime("%d/%m/%Y-%H:%M:%S")

    def generate(self, user_input, context=None):
        messages = self.messages.copy()

        if context is not None:
            if not isinstance(context, list):
                raise TypeError("context must be a list of messages")

            messages.extend(context)

        messages.append({
            "role": "user",
            "content": user_input
        })

        max_tool_rounds = 5

        try:

            for round_index in range(max_tool_rounds + 1):

                params = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": self.llm_config.get("temperature", 1),
                    "top_p": self.llm_config.get("top_p", 0.95),
                    "max_tokens": self.llm_config.get("max_tokens", 16384),
                    "stream": False,
                    "tools": self.tool_description,
                    "tool_choice": "auto"
                }

                optional_params = [
                    "parallel_tool_calls",
                    "seed",
                    "extra_body"
                ]

                for key in optional_params:
                    value = self.llm_config.get(key)

                    if value is not None:
                        params[key] = value

                completion = self.client.chat.completions.create(
                    **params
                )

                assistant_message = completion.choices[0].message

                # No tool requested: return the final response.
                if not assistant_message.tool_calls:
                    return assistant_message.content or ""

                # Preserve the assistant's tool-call message.
                messages.append(
                    assistant_message.model_dump(exclude_none=True)
                )

                if round_index == max_tool_rounds:
                        return "[ERROR] Maximum tool execution rounds reached."

                # Execute each requested tool.
                for tool_call in assistant_message.tool_calls:

                    tool_name = tool_call.function.name

                    try:
                        arguments = json.loads(
                            tool_call.function.arguments
                        )
                    except (json.JSONDecodeError, TypeError):
                        arguments = None

                    if tool_name == "ask_permission":
                        result = self.tools.ask_permission(
                            tool_name,
                            **arguments
                        )

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": str(result)
                        })

                    result = self.tools.execute(
                        tool_name,
                        arguments
                    )

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })

        except APIConnectionError as e:
            raise RuntimeError(
                "Failed to connect to NVIDIA API."
            ) from e

        except Exception as e:
            raise RuntimeError(
                "Error generating Nova's response: {}".format(e)
            ) from e
