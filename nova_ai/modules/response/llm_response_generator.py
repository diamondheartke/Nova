# nova_ai/modules/reponse/llm_response_generator.py

import os
import json

from openai import OpenAI, APIConnectionError

from pathlib import Path

personality_path=r"C:\Users\User\Desktop\project\Nexusai\Nova\configurations\llm_config.json"
llm_path=r"C:\Users\User\Desktop\project\Nexusai\Nova\configurations\personality_config.json"

class LLMResponse:
    def __init__(self, model="nvidia/nemotron-3.5-super-vl-120b-a12b"):
        self.model = model
        
        self.personality = personality_path
        self.llm_config = self.load_json(llm_path)

        api_key = os.environ.get("NVIDIA_API_TOKEN")

        if not api_key:
            raise EnvironmentError(
                "NVIDIA_API_TOKEN environment variable is missing."
            )

        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )

        self.messages = [
                {"role": "system", "content": json.dumps(self.personality, indent=2, ensure_ascii=False)},
            ]
        
    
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

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.llm_config.get("temperature", 1),
                top_p=self.llm_config.get("top_p", 0.95),
                max_tokens=self.llm_config.get("max_tokens", 16384),
                parallel_tool_calls=self.llm_config.get("parallel_tool_calls", True),
                seed=self.llm_config.get("seed", 42),
                extra_body=self.llm_config.get("extra_body"),
                stream=self.llm_config.get("stream", True),
            )

            response = ""

            for chunk in completion:

                if not chunk.choices:
                    continue

                content = chunk.choices[0].delta.content

                if content:
                    response += content

            return response
        except APIConnectionError as e:
            print("[ERROR] Failed to connect to API server!")
        except Exception as e:
            print(f"[ERROR] There was an error trying to connect to nvidia API server: {e}")

    def load_json(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            raise RuntimeError(
                "Failed to load configuration: {}".format(path)
            ) from e