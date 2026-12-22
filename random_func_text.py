import time
import random
import sys

print("-"*50, "\n\t\t Starting Nova\n", "-"*50)

def type(x: str, suffix="Diamond> ", min_chunk=2, max_chunk=3, min_delay=0.03, max_delay=0.2):
    i=0

    while i<len(suffix+x):
        text=suffix+x
        chunk_size=random.randint(min_chunk, max_chunk)
        chunk=text[i:i+chunk_size]

        sys.stdout.write(chunk)
        sys.stdout.flush()

        i+=chunk_size
        time.sleep(random.uniform(min_delay, max_delay))

    print("\n")


def fake_stream(x: dict):
    for key, val in x.items():
        if int(key)%2 == 0:
            time.sleep(1)
            type(val, max_delay=0.1, min_delay=0.08, max_chunk=2, min_chunk=1)
        elif int(key)%2 != 0:
            for i in ["|", "/", "-", "\\", "|", "/", "-"]:
                print(i, end="\r")
                time.sleep(0.4)
            type(val, suffix="Nova> ", max_delay=0.08, min_delay=0.005)
        
conversation_history = {
    "1": "Hello Diamond, What have you been upto?",
    "2": "Nothing much, really!",
    "3": "nahh, you've been upto sth.... For 4 days you've gone silent, tell me what has been in your mind?",
    "4": "I've just been thinking",
    "5": "Mhhh, you've got me interested, what could possibly grasp your attention?",
    "6": "Someone ;)",
    "7": "And maybe who could that be?",
    "8": "She goes by Lotus",
    "10": "A legend she is....",
    "12": "A myth to some and a beauty in all"
}

start=fake_stream(conversation_history)

time.sleep(1)

print("-"*50, "\n\t\t Closing Transmission\n", "-"*50)