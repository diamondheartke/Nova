# modules/reponse/llm_response_generator.py

import os
import json

from pathlib import Path
from settings import BASE_DIR
from openai import OpenAI

config_path = Path.joinpath(BASE_DIR, "configurations")

client = OpenAI(
    base_url = "https://integrate.api.nvidia.com/v1",
    api_key = os.environ["NVIDIA_API_TOKEN"]
)

class LLMResponse:
    def __init__(self, model="nvidia/nemotron-3.5-super-vl-120b-a12b"):
        self.model = model
        
        self.personality = self.load_json(Path.joinpath(BASE_DIR, "personality_config.json"))
        self.llm_config = self.load_json(Path.joinpath(BASE_DIR, "llm_config.json"))
        
    def generate(self, user_input, context=None):
        self.completion = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.personality},
                {"role": "system", "content": self.llm_config},

                {context if context}, # will it even work - will context populate this field?

                {"role": "user", "content": user_input}
            ],
            temperature=1,
            top_p=0.95,
            max_tokens=16384,

            parallel_tool_calls=True,



            seed=42,
            extra_body={"chat_template_kwargs": {"enable_thinking": True}},
            stream=True
        )

        # Now what?
    def load_json(self, path):
        try:
            with open(path) as f:
                return json.load(f)
        except Exception as e:
            with open(path, 'w') as f:
                return json.dump(f, "{}")