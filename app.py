import os
import json
import random
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from backend.tts_engine import TTSEngine

app = FastAPI(title="Interview Prep TTS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Project base directory
BASE_DIR = Path(__file__).parent.parent
QUESTIONS_FILE = BASE_DIR / "backend" / "questions.json"
CACHE_DIR = BASE_DIR / "audio_cache"
FRONTEND_DIR = BASE_DIR / "frontend"

# Initialize TTS Engine
tts_engine = TTSEngine(base_dir=str(BASE_DIR))

# Mount audio cache to serve generated wav files
app.mount("/audio", StaticFiles(directory=str(CACHE_DIR)), name="audio")

class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = "male_04.wav"
    id: Optional[int] = None
    type: Optional[str] = None

@app.get("/api/question/random")
def get_random_question():
    if not QUESTIONS_FILE.exists():
        raise HTTPException(status_code=404, detail="questions.json not found")
        
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    if not questions:
        raise HTTPException(status_code=404, detail="No questions available")
        
    question = random.choice(questions)
    return question

@app.post("/api/tts")
def generate_tts(req: TTSRequest):
    try:
        filename = tts_engine.generate_audio(
            text=req.text, 
            voice=req.voice,
            file_id=req.id,
            audio_type=req.type
        )
        return {"status": "success", "audio_url": f"/audio/{filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount frontend as root last
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
