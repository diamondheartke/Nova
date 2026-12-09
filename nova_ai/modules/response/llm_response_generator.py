
import os
import json

from pathlib import Path
from openai import OpenAI, APIConnectionError


# Project root: Nova/
BASE_DIR = Path(__file__).resolve().parents[3]

CONFIG_DIR = BASE_DIR / "configurations"

PERSONALITY_PATH = CONFIG_DIR / "personality_config.json"
LLM_CONFIG_PATH = CONFIG_DIR / "llm_config.json"


class LLMResponse:

    def __init__(self, model="nvidia/nemotron-3.5-super-vl-120b-a12b"):
        self.model = model

        # Load both configurations independently
        self.personality = self.load_json(PERSONALITY_PATH)
        self.llm_config = self.load_json(LLM_CONFIG_PATH)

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
                "content": personality_prompt
            }
        ]

    def generate(self, user_input, context=None):
        messages = self.messages.copy()

        if context is not None:

            if not isinstance(context, list):
                raise TypeError(
                    "context must be a list of messages"
                )

            messages.extend(context)

        messages.append({
            "role": "user",
            "content": user_input
        })

        try:

            # Generation parameters
            params = {
                "model": self.model,
                "messages": messages,
                "temperature": self.llm_config.get("temperature", 1),
                "top_p": self.llm_config.get("top_p", 0.95),
                "max_tokens": self.llm_config.get("max_tokens", 16384),
                "stream": self.llm_config.get("stream", True),
            }

            # Optional parameters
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

            # Handle streaming responses
            if params["stream"]:

                response = ""

                for chunk in completion:

                    if not chunk.choices:
                        continue

                    content = chunk.choices[0].delta.content

                    if content:
                        response += content

                return response

            # Handle non-streaming responses
            return completion.choices[0].message.content

        except APIConnectionError as e:

            raise RuntimeError(
                "Failed to connect to NVIDIA API."
            ) from e

        except Exception as e:

            raise RuntimeError(
                f"Error generating Nova's response: {e}"
            ) from e

    @staticmethod
    def load_json(path):

        try:

            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)

        except (FileNotFoundError, json.JSONDecodeError) as e:

            raise RuntimeError(
                f"Failed to load configuration: {path}"
            ) from e
