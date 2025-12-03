import os
from openai import AsyncOpenAI
from typing import List, Dict
import json

class GrokClient:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=os.getenv("XAI_API_KEY"),
            base_url="https://api.x.ai/v1"
        )
        self.model = "grok-beta"
    
    async def generate_interview_response(
        self, 
        conversation_history: List[Dict[str, str]], 
        system_prompt: str
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}] + conversation_history
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=200
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I apologize, could you please repeat that?"
    
    async def analyze_performance(
        self, 
        transcript: List[Dict[str, str]], 
        skill: str, 
        experience_level: str
    ) -> Dict:
        transcript_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in transcript])
        
        analysis_prompt = f"""
You are an expert technical interviewer. Analyze this interview transcript for a {skill} position 
with {experience_level} experience level.

Provide your analysis in JSON format:
{{
  "analysis": "2-3 sentence overall assessment",
  "technical_score": 0-100,
  "communication_score": 0-100,
  "problem_solving_score": 0-100,
  "overall_score": 0-100,
  "is_interested": true or false
}}

Transcript:
{transcript_text}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": analysis_prompt}],
                temperature=0.3,
                max_tokens=500
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error analyzing performance: {e}")
            return {{
                "analysis": "Analysis unavailable due to technical issue",
                "technical_score": 0,
                "communication_score": 0,
                "problem_solving_score": 0,
                "overall_score": 0,
                "is_interested": False
            }}