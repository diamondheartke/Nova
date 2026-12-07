# main.py

import json
import pyttsx3
import os
import subprocess
import time

import pygame

from modules.input_processor import InputProcessor
from modules.rule_response_generator import ResponseGenerator


class ChatBot:
    def __init__(self, name):
        self.name = name
        print(f"{'-'*5} Loading {name} {'-'*5}")
        self.processor = InputProcessor()
        self.resgen = ResponseGenerator()
        self.username = self.load_username()
        self.engine = pyttsx3.init()
        self.res = None

    def speak(self, text):
        subprocess.run(f'python voice.py \"{text}\"')
        pygame.mixer.init()
        res = pygame.mixer.Sound(r'res.wav')

        res.play()
        while pygame.mixer.get_busy():
            pygame.time.delay(100)

        os.remove('res.wav')
        

    def load_username(self):
        with open('database/users/user_info.json', 'r', encoding='UTF-8') as f:
            data = json.load(f)
            return data['name']

    def mainloop(self):
        print('type \'q\' to quit and \'help\' for help')
        while True:
            user_input = input('You> ')
            text = self.processor.basic_processor(user_input)['cleaned_text']
            res = self.resgen.rule_based(text)
            self.res = res
            if 'q' == text:
                res = self.resgen.rule_based('goodbye')
                print(f'Bot> {res}')
                self.speak(res)
    
                break
            elif res.startswith('\exit'):
                res.replace('\exit', '').strip()
                print(f'Bot> {res}')
                break
            print(f'Bot> {res}')
            self.speak(res)

if __name__ == '__main__':
    import os
    abstract_path = os.path.abspath(__name__)
    basedir = os.path.split(abstract_path)
    cwd = basedir[0]
    os.chdir(cwd)
    print('Currently working at:', os.getcwd())
    
    bot = ChatBot(name='Nova')
    print(f'----- Welcome back {bot.username} -----')
    bot.speak(f'Welcome back {bot.username}')
    bot.mainloop()
















    
