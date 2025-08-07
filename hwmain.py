import threading
import sys
import time
import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import wave
import speech_recognition as sr
from speech_recognition import AudioData

stop_event = threading.Event()

# Wait fir Enter key to stop recording
def wait_for_enter():
    input("\nPress Enter to stop recording...\n")
    stop_event.set()

# Simple spinner animation while recording
def spinner():
    spinner_chars = '|/-\\'
    idx = 0
    while not stop_event.is_set():
        sys.stdout.write(f"\r{spinner_chars[idx % len(spinner_chars)]} Recording...")
        sys.stdout.flush()
        idx += 1
        time.sleep(0.1)
    sys.stdout.write("\rRecording stopped.          \n")

# Record audio until Enter is pressed
def record_until_enter():
    p = pyaudio.PyAudio()
    format = pyaudio.paInt16
    channels = 1    
    rate = 16000
    frames_per_buffer = 1024
    stream = p.open(format=format, channels=channels, rate=rate, input=True, frames_per_buffer=frames_per_buffer)
    frames = []

    threading.Thread(target=wait_for_enter).start()
    threading.Thread(target=spinner).start()

    while not stop_event.is_set():
        try:
            data = stream.read(frames_per_buffer)
            frames.append(data)
        except Exception as e:
            print(f"\nError while streaming:", e)
            break
    
    stream.stop_stream()
    stream.close()
    sample_width = p.get_sample_size(format)
    p.terminate()

    audio_data = b''.join(frames)
    return audio_data, rate, sample_width

# Save recorded audio to a WAV file
def save_audio(data, rate, width, filename="audioHW.wav"):
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print(f"Audio saved to {filename}")

# Transcribe audio using Google Speech Recognition
def transcribe_audio(data, rate, width, filename="transcriptionHW.txt"):
    r = sr.Recognizer()
    audio = AudioData(data, rate, width)
    try:
        text = r.recognize_google(audio)
    except sr.UnknownValueError:
        text = "[Error] Could not understand the audio."
    except sr.RequestError as e:
        text = f"[Error] API Error: {e}"
    print(f"Transcription saved to {filename}")

    with open(filename, 'w') as f:
        f.write(text)
    print(f"Saved transcription to {filename}")

# Plot audio waveform using matplotlib
def show_waveform(data, rate):
    samples = np.frombuffer(data, dtype=np.int16)
    time_axis = np.linspace(0, len(samples) / rate, num=len(samples))
    plt.plot(time_axis, samples)
    plt.title("Audio Waveform")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    plt.show()

#Main Runner
def main():
    print("Welcome to the Audio Recorder and Transcriber!")
    print("Start speaking. Press Enter to stop.")
    audio_data, rate, width = record_until_enter()
    save_audio(audio_data, rate, width)
    transcribe_audio(audio_data, rate, width)
    show_waveform(audio_data, rate)

if __name__ == "__main__":
    main()
