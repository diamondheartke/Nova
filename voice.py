# voice.py

import pyttsx3
import sys

res = None

if len(sys.argv) > 1:
    res = sys.argv[1]

engine = pyttsx3.init()

if res != None:
    engine.save_to_file(res, f'res.wav'.strip())
    print("Saving Voice file.....")
    engine.runAndWait()
else:
    print('No argument Passed!!!')

