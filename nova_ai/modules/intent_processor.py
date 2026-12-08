import difflib
import re
import json

class IntentProcessor:
    def __init__(self):
        pass

    def IntentTime(self, text):
        possible_keys = ['what is the time', 'time please', 'whats the time',
                         'the current time', 'what is the time now', 'current time', 'time']
        match = difflib.get_close_matches(text, possible_keys, n=1, cutoff=0.9)
        if match:
            return True
        else:
            return False

    def IntentOpen(self, text):
        '''pattern = r'open \w+'
        file = re.search(pattern, text, re.IGNORECASE)
        file = str(file[0])
        print(file.replace(pattern, '').strip())'''
        pass


    def intent(self, text):
        if self.IntentTime(text): 
            return 'time'
        elif self.IntentOpen(text):
            return 'open'
        else:
            return 'None'


if __name__ == '__main__':
    intent = IntentProcessor()
    while True:
        u_input = input('Enter: ')
        print(intent.intent(u_input))
        
