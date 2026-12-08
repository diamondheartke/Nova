from nova_ai.modules.response.llm_response_generator import LLMResponse
from nova_ai.modules.response.rule_response_generator import RuleResponseGenerator

class MainLoop:
    def __init__(self):
        self.model = self.get_model()

    def get_model(self):
        prompt = input("Do you want to use the NVDIA model?(Y|N): ").lower()
        if prompt == "y":
            return LLMResponse()
        elif prompt=="n":
            return RuleResponseGenerator()
        else:
            return RuleResponseGenerator()

    def main(self):
        while True:
            user_input=input("You> ")
            res = self.model.generate(user_input)

            print("Nova> ", res)

if __name__ == "__main__":
    print("-"*5, "Starting Nova", "-"*5)
    ml = MainLoop()
    print("-"*5, "Stopping Nova", "-"*5)