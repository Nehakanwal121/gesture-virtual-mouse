import os
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import json
import threading
import pyautogui

model_path = os.path.join(os.path.dirname(__file__), "../model")
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Vosk model folder not found at: {model_path}")

model = Model(model_path)
q = queue.Queue()
current_command = None
listening = False

def audio_callback(indata, frames, time, status):
    if status:
        print("[Voice][Status]", status)
    q.put(bytes(indata))

def start_listening():
    global listening
    def listen_thread():
        global current_command, listening
        rec = KaldiRecognizer(model, 16000)
        with sd.RawInputStream(samplerate=16000, blocksize=8000,
                               dtype='int16', channels=1,
                               callback=audio_callback):
            print("[Voice] Listening in background...")
            listening = True
            while listening:
                try:
                    data = q.get(timeout=1)
                    if rec.AcceptWaveform(data):
                        result = json.loads(rec.Result())
                        text = result.get("text", "").strip()
                        if text:
                            current_command = text
                except queue.Empty:
                    continue
    t = threading.Thread(target=listen_thread, daemon=True)
    t.start()

def stop_listening():
    global listening
    listening = False
    print("[Voice] Stopped listening.")

def get_command():
    global current_command
    cmd = current_command
    current_command = None
    return cmd
def execute_command(command):
    command = command.lower()
    if "hello" in command:
        print("[Command] Hello there!")
    elif "exit" in command:
        print("[Command] Exit requested")
        stop_listening()
    elif "click" in command:
        pyautogui.click()
        print("[Command] Mouse clicked!")
    elif "double click" in command:
        pyautogui.doubleClick()
        print("[Command] Mouse double-clicked!")
    elif "scroll up" in command:
        pyautogui.scroll(300)  # positive value scrolls up
        print("[Command] Scrolled up!")
    elif "scroll down" in command:
        pyautogui.scroll(-300)  # negative value scrolls down
        print("[Command] Scrolled down!")
    else:
        print(f"[Command] You said: {command}")
