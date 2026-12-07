import pyttsx3
import time

class TTS:
    def __init__(self):
        self.engine = pyttsx3.init('sapi5')
        
        self.rate = self.engine.getProperty('rate')
        self.voices = self.engine.getProperty('voices')
        self.engine.setProperty('rate', 130)
        self.engine.setProperty('voice', self.voices[1].id)

    def speak(self, text):
        self.engine.stop()
        self.engine.say(text)
        self.engine.runAndWait()
        self.engine.stop()
        print(f"[DEBUG] Done! was executed. {text}")

if __name__ == '__main__':
    tts = TTS()
    tts.speak('Hello there, Welcome back!')

    tts.speak("what's up Diamond?")
