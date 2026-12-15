# SoloFlightsANursing

A simple white-and-red nursing study flashcard app built with Flask and deployed on Vercel.

## Features
- Paste nursing study material
- Generate AI question-and-answer cards
- Choose 5, 10, 15, or 20 cards
- Flip cards, move forward/back, shuffle
- Responsive layout for mobile and desktop
- AI note reminding students to verify medical content

## Setup
1. Create a Vercel account and a project/repository for this folder.
2. Add these Environment Variables in Vercel Project Settings → Environment Variables:
   - `AI_GATEWAY_API_KEY` — your Vercel AI Gateway key
   - `AI_GATEWAY_MODEL` — an exact model ID available in the AI Gateway model catalog
3. Deploy the project.

Never put your API key in frontend JavaScript, HTML, GitHub, or a public file. Do not paste the secret key into ChatGPT.

## Local run
Install Python 3.12+ and run:

```bash
pip install -r requirements.txt
python api/index.py
```

Then open http://127.0.0.1:5000

For local AI testing, set the two environment variables in your terminal before running the app.

## Notes
- AI Gateway usage may cost money depending on the selected provider/model and account credits.
- AI-generated cards can make mistakes. Check medical/nursing answers against your instructor's material and trusted references.
- Material is sent to the configured AI provider to generate the cards. Avoid pasting confidential patient details or private records.
