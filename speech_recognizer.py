import vosk
import pyaudio
import json
import os


class SpeechRecognizer:
    def __init__(self, model_path, word_list):
        from main import model_path
        if not os.path.exists(model_path):
            print(f"モデルパスが見つかりません: {model_path}")
            exit(1)

        self.model = vosk.Model(model_path)
        self.recognizer = vosk.KaldiRecognizer(
            self.model, 16000, json.dumps(word_list, ensure_ascii=False)
        )

        self.mic = pyaudio.PyAudio()
        self.stream = self.mic.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=8192,
        )
        self.stream.start_stream()

    def recognize(self):
        data = self.stream.read(4096, exception_on_overflow=False)
        if self.recognizer.AcceptWaveform(data):
            result = json.loads(self.recognizer.Result())
            return result["text"]
        return None

    def close(self):
        self.stream.stop_stream()
        self.stream.close()
        self.mic.terminate()
