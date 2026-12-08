import re

class InputProcessor:
    def __init__(self, mode='basic'):
        self.mode = mode

    def basic_processor(self, text):
        cleaned_text = re.sub("[^\w\d\s]", '', text.lower())
        words = cleaned_text.split()
        stop_words = self.remove_stopwords(cleaned_text).strip()
        return {
            'cleaned_text': cleaned_text,
            'words': words,
            'stop_words': stop_words
            }

    def advanced_processor(self, text):
        pass

    '''def remove_stopwords(self, text):
        text = text.split()
        stop_words = ['and', 'the', 'is', 'can', 'could']
        print(text)
        for word in stop_words:
            for txt in text:
                if word == txt:
                    text = text.pop(text.index(word))
        return cleaned_text'''

    def remove_stopwords(self, text):
        stop_words = ['and', 'the', 'is', 'can', 'could']
        print(text)
        for word in stop_words:
            if word in text:
                text = text.replace(word, '').strip()
        return text

if __name__ == '__main__':
    text = 'Hey! What\'s up bot. How is your day?'
    text2 = 'the big black moon is up there in the sky, it can harness but could play.'
    processor = InputProcessor()
    processed = processor.basic_processor(text=text)
    print('Text:', text)
    print('cleaned_text:', processed['cleaned_text'])
    print('Words:', processed['words'])
    print('stop_words:', processed['stop_words'])
