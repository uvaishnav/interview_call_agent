from faster_whisper import WhisperModel
import numpy as np

class TranscriptionService:
    def __init__(self):
        self.model = WhisperModel("base", device="cpu", compute_type="int8")
    
    def transcribe_audio(self, audio_bytes: bytes) -> str:
        try:
            audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
            
            segments, info = self.model.transcribe(
                audio_array,
                beam_size=1,
                vad_filter=True,
                language="en"
            )
            
            text = " ".join([segment.text for segment in segments])
            return text.strip()
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
