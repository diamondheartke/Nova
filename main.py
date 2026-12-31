import time
import random
import sys

from pathlib import Path
from functools import wraps

BASE_DIR = Path(__file__).resolve().parent

from nova_ai.modules.response.llm_response_generator import LLMResponse
from nova_ai.modules.response.rule_response_generator import RuleResponseGenerator


class MainLoop:
    def __init__(self):
        self.model_type = "rule"
        self.model = self.get_model()

    def get_model(self):
        while True:
            prompt = input("Do you want to use the NVIDIA model? (Y|N): ").lower().strip()
            if prompt == "y":
                self.model_type = "llm"
                # The terminal has an interactive approval prompt for privileged tools.
                return LLMResponse(interactive_approval=True)
            if prompt == "n":
                return RuleResponseGenerator()
            print("Please enter Y or N.")

    def fake_stream(self, function):
        @wraps(function)
        def decorated(*args, **kwargs):
            if self.model_type == "llm":
                return function(*args, **kwargs)
            min_chunk, max_chunk, min_delay, max_delay = 2, 3, 0.03, 0.2
            text = args[0]
            index = 0
            while index < len(text):
                chunk_size = random.randint(min_chunk, max_chunk)
                chunk = text[index:index + chunk_size]
                sys.stdout.write(chunk)
                sys.stdout.flush()
                index += chunk_size
                time.sleep(random.uniform(min_delay, max_delay))
            print("\n")
            return None
        return decorated

    def main(self):
        conversation_history = []
        while True:
            user_input = input("\nYou> ")
            conversation_history.append({"role": "user", "content": user_input})

            if "\\exit" in user_input:
                response = self.model.generate(user_input)
                print("\n\n(byee... ) Nova>", response)
                break

            response = self.model.generate(user_input, context=conversation_history)
            conversation_history.append({"role": "assistant", "content": response})
            output = self.fake_stream(print)
            output("\n\nNova> {}".format(response))


if __name__ == "__main__":
    print("-" * 5, "Starting Nova", "-" * 5)
    main_loop = MainLoop()
    main_loop.main()
    print("\n", "-" * 5, "Stopping Nova", "-" * 5)
