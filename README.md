# Real-Time Interview Agent

Automated AI phone interview system using FastAPI, Twilio, and xAI Grok.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
Create `.env` file with:
```
XAI_API_KEY=your_key
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890
BASE_URL=https://your-app.onrender.com
```

### 3. Deploy to Render
```bash
git init
git add .
git commit -m "Initial commit"
git push origin main
```

Connect repository to Render, it will auto-deploy using render.yaml

## API Usage

### Start Interview
```bash
curl -X POST https://your-app.onrender.com/api/start-interview \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_name": "John Doe",
    "skill": "Python Development",
    "experience_level": "2_years",
    "phone_number": "+1234567890"
  }'
```

### Check Status
```bash
curl https://your-app.onrender.com/api/interview-status/{session_id}
```

### Get Results
```bash
curl https://your-app.onrender.com/api/interview-result/{session_id}
```

## Architecture
- **FastAPI**: REST API and WebSocket server
- **Twilio**: Phone call infrastructure
- **xAI Grok**: Conversational AI (OpenAI-compatible)
- **faster-whisper**: Speech-to-text
- **edge-tts**: Text-to-speech

## Interview Flow
1. System calls candidate
2. Greets and asks about interest
3. Asks 7 progressive questions (basic → intermediate → advanced)
4. Ends call automatically
5. Generates analysis and score

## Notes
- Uses in-memory storage (no database)
- Handles one interview at a time
- Basic error handling
- Suitable for testing and evaluation
