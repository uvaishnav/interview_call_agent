---
title: Interview Agent
emoji: 🎙️
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
---

# Interview Agent

This is a voice-based AI interview agent that can conduct interviews over the phone.

To run this application, you will need to set the following environment variables in your Hugging Face Space's secrets:

- `TWILIO_ACCOUNT_SID`: Your Twilio Account SID.
- `TWILIO_AUTH_TOKEN`: Your Twilio Auth Token.
- `TWILIO_PHONE_NUMBER`: Your Twilio phone number.
- `BASE_URL`: The public URL of your Hugging Face Space (e.g., `https://your-username-your-space-name.hf.space`).
- `OPENAI_API_KEY`: Your OpenAI API key.