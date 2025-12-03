from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.responses import Response
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Start
import os
from dotenv import load_dotenv
import json
import base64

from models import InterviewRequest
from interview_manager import InterviewManager
from transcription import TranscriptionService
from synthesis import SynthesisService

load_dotenv()

app = FastAPI(title="Interview Agent API")

interview_manager = InterviewManager()
transcription_service = TranscriptionService()
synthesis_service = SynthesisService()

twilio_client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

@app.get("/")
async def root():
    return {
        "message": "Interview Agent API",
        "status": "running",
        "version": "1.0.0"
    }

@app.post("/api/start-interview")
async def start_interview(request: InterviewRequest):
    session_id = interview_manager.create_session(
        request.candidate_name,
        request.skill,
        request.experience_level,
        request.phone_number
    )
    
    base_url = os.getenv("BASE_URL")
    
    try:
        call = twilio_client.calls.create(
            to=request.phone_number,
            from_=os.getenv("TWILIO_PHONE_NUMBER"),
            url=f"{base_url}/voice/interview/{session_id}",
            status_callback=f"{base_url}/voice/status/{session_id}",
            status_callback_event=["completed"]
        )
        
        return {
            "session_id": session_id,
            "call_sid": call.sid,
            "status": "call_initiated",
            "message": f"Interview call initiated to {request.candidate_name}"
        }
    except Exception as e:
        return {
            "session_id": session_id,
            "status": "error",
            "error": str(e)
        }

@app.post("/voice/interview/{session_id}")
async def voice_webhook(session_id: str):
    base_url = os.getenv("BASE_URL")
    ws_url = base_url.replace("https://", "wss://").replace("http://", "ws://")
    
    response = VoiceResponse()
    response.say("Hello! Please hold while we connect you to the interview system.")
    
    start = Start()
    start.stream(url=f"{ws_url}/ws/call/{session_id}")
    response.append(start)
    
    response.pause(length=120)
    
    return Response(content=str(response), media_type="application/xml")

@app.websocket("/ws/call/{session_id}")
async def websocket_call_handler(websocket: WebSocket, session_id: str):
    await websocket.accept()
    session = interview_manager.get_session_by_id(session_id)
    if not session:
        await websocket.close()
        return
    
    greeting = f"Hi {session['candidate_name']}! I'm excited to speak with you today about the {session['skill']} position. Are you ready to begin the interview?"
    
    audio = await synthesis_service.text_to_speech(greeting)
    audio_b64 = synthesis_service.encode_for_twilio(audio)
    
    await websocket.send_json({
        "event": "media",
        "media": {"payload": audio_b64}
    })
    
    session["conversation_history"].append({
        "role": "assistant",
        "content": greeting
    })
    
    audio_buffer = b""
    
    try:
        while True:
            message = await websocket.receive_text()
            data = json.loads(message)
            
            if data["event"] == "media":
                payload = data["media"]["payload"]
                audio_chunk = base64.b64decode(payload)
                audio_buffer += audio_chunk
                
                if len(audio_buffer) > 24000:
                    text = transcription_service.transcribe_audio(audio_buffer)
                    
                    if text:
                        print(f"Candidate: {text}")
                        
                        ai_response = await interview_manager.process_candidate_response(
                            session_id, 
                            text
                        )
                        
                        print(f"AI: {ai_response}")
                        
                        audio = await synthesis_service.text_to_speech(ai_response)
                        audio_b64 = synthesis_service.encode_for_twilio(audio)
                        
                        await websocket.send_json({
                            "event": "media",
                            "media": {"payload": audio_b64}
                        })
                        
                        if interview_manager.sessions[session_id]["status"] == "completed":
                            await websocket.send_json({"event": "stop"})
                            break
                    
                    audio_buffer = b""
            
            elif data["event"] == "stop":
                break
                
    except WebSocketDisconnect:
        print(f"WebSocket disconnected: {session_id}")
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()

@app.get("/api/interview-status/{session_id}")
async def get_interview_status(session_id: str):
    session = interview_manager.get_session_by_id(session_id)
    
    if not session:
        return {"error": "Session not found"}
    
    return {
        "session_id": session_id,
        "status": session["status"],
        "questions_asked": session["questions_asked"],
        "current_difficulty": session["question_difficulty"]
    }

@app.get("/api/interview-result/{session_id}")
async def get_interview_result(session_id: str):
    session = interview_manager.get_session_by_id(session_id)
    
    if not session:
        return {"error": "Session not found"}
    
    if session["status"] != "completed":
        return {
            "error": "Interview not completed",
            "status": session["status"]
        }
    
    result = await interview_manager.get_interview_result(session_id)
    return result

@app.post("/voice/status/{session_id}")
async def call_status_callback(session_id: str):
    print(f"Call completed: {session_id}")
    
    session = interview_manager.get_session_by_id(session_id)
    if session and session["status"] == "in_progress":
        session["status"] = "completed"
    
    return {"status": "acknowledged"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
