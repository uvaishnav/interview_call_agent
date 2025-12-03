from typing import List, Dict
from datetime import datetime
import uuid
from llm_client import GrokClient

class InterviewManager:
    def __init__(self):
        self.sessions = {}
        self.grok_client = GrokClient()
        
    def create_session(self, candidate_name: str, skill: str, experience_level: str, phone_number: str) -> str:
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "session_id": session_id,
            "candidate_name": candidate_name,
            "skill": skill,
            "experience_level": experience_level,
            "phone_number": phone_number,
            "status": "initiated",
            "conversation_history": [],
            "question_difficulty": "basic",
            "questions_asked": 0,
            "created_at": datetime.now()
        }
        return session_id
    
    def get_session_by_id(self, session_id: str) -> Dict:
        return self.sessions.get(session_id)

    def add_session(self, session: Dict):
        self.sessions[session["session_id"]] = session

    
    async def process_candidate_response(self, session_id: str, user_input: str) -> str:
        session = self.sessions[session_id]
        
        session["conversation_history"].append({
            "role": "user",
            "content": user_input
        })
        
        session["questions_asked"] += 1
        
        if session["questions_asked"] >= 3 and session["question_difficulty"] == "basic":
            session["question_difficulty"] = "intermediate"
        elif session["questions_asked"] >= 5 and session["question_difficulty"] == "intermediate":
            session["question_difficulty"] = "advanced"
        
        system_prompt = self.get_system_prompt(session_id)
        ai_response = await self.grok_client.generate_interview_response(
            session["conversation_history"],
            system_prompt
        )
        
        session["conversation_history"].append({
            "role": "assistant",
            "content": ai_response
        })
        
        if session["questions_asked"] >= 7:
            session["status"] = "completed"
            ai_response += " Thank you for your time today. We'll be in touch soon. Goodbye!"
        
        return ai_response
    
    async def get_interview_result(self, session_id: str) -> Dict:
        session = self.sessions[session_id]
        
        analysis = await self.grok_client.analyze_performance(
            session["conversation_history"],
            session["skill"],
            session["experience_level"]
        )
        
        return {
            "session_id": session_id,
            "candidate_name": session["candidate_name"],
            "transcript": session["conversation_history"],
            "ai_analysis": analysis["analysis"],
            "score": analysis["overall_score"],
            "is_interested": analysis["is_interested"],
            "completed_at": datetime.now().isoformat()
        }
