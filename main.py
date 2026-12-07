
import json
import os
from pathlib import Path

from modules.input_processor import InputProcessor
from modules.tts import TTS

from modules.response.rule_response_generator import RuleResponseGenerator
from modules.response.llm_response_generator import LLMResponse


class ChatBot:

    def __init__(self, name):
        self.name = name
        print("{} Loading {} {}".format("-" * 5, name, "-" * 5))

        self.processor = InputProcessor()
        self.resgen = self.response_type()
        self.engine = TTS()

        self.username = self.load_username()

    def response_type(self):

        while True:
            prompt = input("Use LLM API? (y|n): ").lower().strip()

            if prompt == "y":
                return LLMResponse()

            elif prompt == "n":
                return RuleResponseGenerator()

            print("Invalid input. Please enter y or n.")

    def load_username(self):

        path = Path("database/users/user_info.json")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data["name"]

    def mainloop(self):

        print("Type 'q' to quit and 'help' for help")

        while True:

            user_input = input("You> ")

            text = self.processor.basic_processor(
                user_input
            )["cleaned_text"]

            if text == "q":
                res = self.resgen.generate("goodbye")
                print("Bot>", res)
                self.engine.speak(res)
                break

            res = self.resgen.generate(text)

            # Handle explicit exit responses from the rule generator
            if isinstance(res, str) and res.startswith("\\exit"):
                res = res[len("\\exit"):].strip()

                print("Bot>", res)
                self.engine.speak(res)
                break

            print("Bot>", res)
            self.engine.speak(res)


if __name__ == "__main__":

    os.chdir(Path(__file__).resolve().parent)

    print("Currently working at:", os.getcwd())

    bot = ChatBot(name="Nova")

    print("----- Welcome back {} -----".format(bot.username))

    bot.engine.speak(
        "Welcome back {}".format(bot.username)
    )

    bot.mainloop()
