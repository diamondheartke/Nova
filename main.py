import time
import random
import sys

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

from nova_ai.modules.response.llm_response_generator import LLMResponse
from nova_ai.modules.response.rule_response_generator import RuleResponseGenerator

from functools import wraps

class MainLoop:
    def __init__(self):
        self.model_type = "rule"
        self.model = self.get_model()

    def get_model(self):
        while True:
            prompt = input("Do you want to use the NVDIA model?(Y|N): ").lower()
            if prompt == "y":
                self.model_type="llm"
                return LLMResponse()
            elif prompt=="n":
                return RuleResponseGenerator()
            else:
                return RuleResponseGenerator()
            
    def fake_stream(self, f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if self.model_type =="llm":
                return f(*args, **kwargs)
            min_chunk, max_chunk, min_delay, max_delay=2, 3, 0.03, 0.2

            i=0
            while i<len(*args):
                text=args[0]
                chunk_size=random.randint(min_chunk, max_chunk)
                chunk=text[i:i+chunk_size]

                sys.stdout.write(chunk)
                sys.stdout.flush()

                i+=chunk_size
                time.sleep(random.uniform(min_delay, max_delay))

            print("\n")
            return None

        return decorated

    def main(self):
        conversation_history = []

        while True:
            user_input=input("\nYou> ")

            conversation_history.append({"role": "user", "content": user_input})

            if "\\exit" in user_input:
                res = self.model.generate(user_input)
                
                print("\n\n(byee... ) Nova>", res)
                break
            
            res = self.model.generate(user_input, context=conversation_history)

            conversation_history.append({"role": "assistant", "content": res})

            output = self.fake_stream(print)
            output(f"\n\nNova> {res}")

if __name__ == "__main__":
    
    print("-"*5, "Starting Nova", "-"*5)
    ml = MainLoop()
    ml.main()
    print("\n", "-"*5, "Stopping Nova", "-"*5)
