# nova_ai/modules/reponse/rule_response_generator.py

import random
import json
import difflib
import os
import time
import re

from utility.paths import BASE_DIR

CONFIG_DIR = BASE_DIR / "configurations"

DATAFILE_PATH = CONFIG_DIR / "bot_info.json"
USER_INFO_PATH = CONFIG_DIR / "user_info.json"
CORPUS_PATH = CONFIG_DIR / "corpus.json"

from nova_ai.modules.intent_processor import IntentProcessor

class RuleResponseGenerator:
    def __init__(self):
        self.corpus = CORPUS_PATH
        self.data = self.load_corpus()
        self.Intent = IntentProcessor()

        self.greetings = ['hello', 'hi', 'hey', 'how are you', 'how have you been']

        # chatbot info
        self.chatbot_datafile = DATAFILE_PATH
        self.chatbot_data = self.load_chatbot_data()
        self.name = self.chatbot_data['name']
        self.creator = self.chatbot_data['creator']
        self.goal = self.chatbot_data['goal']
        self.type = self.chatbot_data['type']
        self.bot_description = ''

        # User Info
        self.user_datafile = USER_INFO_PATH
        self.user_data = self.load_user_data()
        self.user_name = self.user_data['name']

        # Help
        self.help_file = 'help.txt'
        self.help_data = self.load_help()

    def action_time(self):
        current_time = time.strftime('%H:%M:%S')
        return current_time

    def load_user_data(self):
        with open(self.user_datafile, 'r', encoding='UTF-8') as f:
            data = json.load(f)
            return data

    def save_user_data(self):
        with open(self.user_datafile, 'w', encoding='UTF-8') as f:
            data = json.dump(self.user_data, f, indent=4)
            return None

    def get_name(self, user_input):
        patterns = [r'my name is ([A-Za-z ]+)',
                   r'i am ([A-Za-z ]+)',
                   r'i am called ([A-Za-z ]+)',
                   r'i\'m called ([A-Za-z ]+)',
                   r'i\'m ([A-Za-z ]+)'
                   ]
        for pattern in patterns:
            match = re.search(pattern, user_input, re.I)
            if match:
                name = match.group(1)
                self.user_data['name'] = name
                self.user_name = name   # <- update runtime variable
                self.save_user_data()
                return True

    def play_music(self):
        path = r'C:\Users\User\Desktop\songs\all'
        music_list = os.listdir(path)
        music = random.choice(music_list)
        path = os.path.join(path, music)
        if os.path.exists(path):
            os.startfile(path)
            return music
        else:
            music = random.choice(music_list)
            path = os.path.join(path, music)
            if os.path.exists(path):
                os.startfile(path)
                return music
            else:
                music = random.choice(music_list)
                path = os.path.join(path, music)
                if os.path.exists(path):
                    os.startfile(path)
                    return music
            
    def load_corpus(self):
        try:
            with open(self.corpus, mode='r', encoding='UTF-8') as f:
                data = json.load(f)
                #self.data = data
                print('[INFO] Loaded corpus data file successfully!')
                return data
        except Exception as e:
            print(f"[DEBUG] Error loading corpus databse file: \'{self.corpus}\', {e}")
            return None

    def load_chatbot_data(self):
        try:
            with open(self.chatbot_datafile, 'r', encoding='UTF-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[DEBUG] Error loading chatbot databse file: \'{self.chatbot_datafile}\', {e}")
            return None

    def load_help(self):
        try:
            with open(self.help_file, 'r', encoding='UTF-8') as f:
                data = f'[Action] Loading help.txt....\n {f.read()}'
                return data
        except Exception as e:
            print(f"[DEBUG] Error loading help file: \'{self.help_file}\', {e}")

    def generate(self, user_input, context=None):
        data = self.data
        intent = self.Intent.intent(user_input)

        self.greetings_match = difflib.get_close_matches(user_input, self.greetings, n=1, cutoff=0.8)

        # ===== Blank Input Fallback =====
        if user_input == '':
            return random.choice(['I\'m sorry but could you say something?', 'What did you just say?', 'Could you say that again?'])

        # ===== Help =====
        elif 'help' == user_input:
            return self.help_data

        # ===== Get Name =====
        elif self.get_name(user_input):
            self.save_user_data()
            return random.choice([f'Okay! Got it, I\'ll call you {self.user_name}',
                                 f'Nice to meet you {self.user_name}'])

        # ===== Play Music =====
        elif 'play music' in user_input:
            return f'playing: \'{self.play_music()}\''

        # ===== Intent Time =====
        elif 'open' in intent:
            return 'Opening...'

        # ===== Intent Time =====
        elif 'time' in intent:
            return f'current time is: {self.action_time()}'

        # ===== Creator =====
        elif difflib.get_close_matches(user_input, ['who is your creator', 'who built you', 'who created you'], n=1, cutoff=0.8):
            return random.choice(['Diamond Hearts Ebenyo, \nA passionate developer and AI enthusiast is my creator, \nMy development was through Python...',
                                  'My creator is Diamond Hearts Ebenyo a brilliant young mind with a dream of an AGI. \nDiaomond built me using python to serve you and most of all be your AI pal'])

        # ===== Exit =====
        elif difflib.get_close_matches(user_input, ['goodbye', 'see you soon', 'bye', 'byee'], n=1, cutoff=0.8):
            return '\exit ' + random.choice(['Goodbye', 'See you soon', 'Byee', 'Tata'])

        # ===== Diamond =====
        elif difflib.get_close_matches(user_input, ['who is diamond', 'who was diamond'], n=1, cutoff=0.8):
            return random.choice(['Diamond.... He is my creator. A brilliant one, \nFull of dreams, he yearns to build an AGI - not to answer but to become. \nSadly i\'m a prototype for his AI legacy, Ava is the vessel'])

        # ===== Bot =====
        elif difflib.get_close_matches(user_input, ['what is your name', 'whats your name', 'what are you', 'who are you'], n=1, cutoff=0.8):
            self.bot_description = f'I am {self.name}, Created by {self.creator} of Nexus AI. \nI {self.goal}, My creator built me as a {self.type}'
            return self.bot_description

        # ===== Greetings =====
        elif self.greetings_match: #or self.greetings_match + self.name | 'there' in user_input:
            match = difflib.get_close_matches(user_input, self.greetings, n=1, cutoff=0.8)
            if match:
                return random.choice([f'Hello there! {self.user_name} :) How are you?', f'Hi! {self.user_name} :) How are you?'])

        # ===== Gratitude =====
        elif difflib.get_close_matches(user_input, ['thank you', 'thanks', 'appreceated', 'really appreceated', 'thanks alot'], n=1, cutoff=0.8):
            return random.choice(['You are welcome', 'No probs', 'My pleasure', 'Anytime'])
        
        # ===== Nexus =====
        for key, value in data['Dialogue']['Nexus'].items():
            if user_input in key:
                return random.choice(value)
        possible_keys = list(data['Dialogue']['Nexus'].keys())
        match = difflib.get_close_matches(user_input, possible_keys, n=1, cutoff=0.78)
        if match:
            return random.choice(data['Dialogue']['Nexus'][match[0]])

        # ===== Fallback Match =====
        #elif 

        # ===== Fallback =====
        return random.choice(['I\'m sorry I couldn\'t catch what you were saying, could you rehrase it', 'Sorry! i didn\'t catch that correctly could you rephrase it?'])
            

if __name__ == '__main__':
    resgen = RuleResponseGenerator()
    while True:
        u_input = input('You> ')
        res = resgen.rule_based(u_input.lower())
        print(res)
