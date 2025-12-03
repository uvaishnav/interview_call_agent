import edge_tts
import asyncio
import base64

class SynthesisService:
    def __init__(self):
        self.voice = "en-US-GuyNeural"
    
    async def text_to_speech(self, text: str) -> bytes:
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            audio_bytes = b""
            
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_bytes += chunk["data"]
            
            return audio_bytes
        except Exception as e:
            print(f"TTS error: {e}")
            return b""
    
    def encode_for_twilio(self, audio_bytes: bytes) -> str:
        return base64.b64encode(audio_bytes).decode('utf-8')
