import sounddevice as sd
import queue
import json
import pyttsx3
from vosk import Model, KaldiRecognizer

# ====================
# Initialize TTS engine
# ====================
engine = pyttsx3.init()
engine.setProperty("rate", 160)

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# ====================
# Load Vosk Model
# ====================
model_path = "vosk-model-small-en-us-0.15"  # path to your unzipped model
model = Model(model_path)
recognizer = KaldiRecognizer(model, 16000)

# ====================
# Audio Queue
# ====================
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

# ====================
# Listen + Recognize
# ====================
def listen():
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                           channels=1, callback=callback):
        print("Listening...")
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = recognizer.Result()
                text = json.loads(result).get("text", "")
                if text:
                    print("You:", text)
                    return text.lower()

# ====================
# Command Handler
# ====================
import datetime, webbrowser, wikipedia, pywhatkit, sys

def handle_command(cmd):
    if "time" in cmd:
        speak(datetime.datetime.now().strftime("%I:%M %p"))

    elif cmd.startswith("open "):
        site = cmd.replace("open ", "")
        speak(f"Opening {site}")
        webbrowser.open(f"https://{site}.com")

    elif "wikipedia" in cmd:
        topic = cmd.replace("wikipedia", "").strip()
        if topic:
            speak("Searching Wikipedia...")
            try:
                summary = wikipedia.summary(topic, sentences=2)
                speak(summary)
            except:
                speak("I couldn't find that.")

    elif cmd.startswith("play "):
        song = cmd.replace("play ", "")
        speak(f"Playing {song} on YouTube")
        pywhatkit.playonyt(song)

    elif cmd in ["exit", "quit", "bye", "stop"]:
        speak("Goodbye!")
        sys.exit(0)

    else:
        speak("Sorry, I didn't understand that.")

# ====================
# Main Loop
# ====================
def main():
    speak("Assistant started. Say something...")
    while True:
        cmd = listen()
        if cmd:
            handle_command(cmd)

if __name__ == "__main__":
    main()
