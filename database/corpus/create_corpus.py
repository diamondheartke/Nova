import json

data = {
    "Dialogue": {
            "greetings": {
                    "hello": ['Hello there! How are you?', 'Hi! How are you?'],
                    "hi": ['Hello there! How are you?', 'Hi! How are you?']
            }
    }
}

with open('corpus.json', 'w', encoding='UTF-8') as f:
    json.dump(data, f, indent=4)
