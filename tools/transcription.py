import whisper
import wave
import pyaudio
import tempfile
import os
import ssl

# Fix for macOS SSL certificate errors when downloading the model
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Initialize Whisper model (using 'base' which is fast, but you could use 'small' or 'tiny')
print("Loading Whisper model...")
model = whisper.load_model("base")
print("Whisper model loaded.")

def record_audio(duration=5, sample_rate=16000, chunk=1024):
    """
    Records audio from the default microphone for a given duration.
    Returns the path to the temporary WAV file.
    """
    p = pyaudio.PyAudio()
    
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=sample_rate,
                    input=True,
                    frames_per_buffer=chunk)
    
    print(f"Recording for {duration} seconds...")
    frames = []
    
    for _ in range(0, int(sample_rate / chunk * duration)):
        data = stream.read(chunk)
        frames.append(data)
        
    print("Recording finished.")
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    # Save the recorded data as a WAV file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    
    with wave.open(temp_file.name, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
        wf.setframerate(sample_rate)
        wf.writeframes(b''.join(frames))
        
    return temp_file.name

def transcribe_audio(audio_path=None, duration=5):
    """
    Transcribes the audio file at the given path using Whisper.
    If no path is provided, it records for 'duration' seconds and transcribes it.
    """
    temp_file_to_delete = None
    if audio_path is None:
        audio_path = record_audio(duration)
        temp_file_to_delete = audio_path
        
    print("Transcribing...")
    result = model.transcribe(audio_path, fp16=False) # fp16=False for macs usually
    transcript = result["text"].strip()
    print(f"Transcription: {transcript}")
    
    if temp_file_to_delete:
        try:
            os.remove(temp_file_to_delete)
        except Exception as e:
            print(f"Error removing temporary audio file: {e}")
            
    return transcript

if __name__ == "__main__":
    # Test the transcription pipeline
    text = transcribe_audio(duration=5)
    print(f"Final output: {text}")
