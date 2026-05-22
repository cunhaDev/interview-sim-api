import os
import hashlib
from pathlib import Path
import torch
import torchaudio
import soundfile as sf

# Patch torch.load to bypass weights_only=True default in PyTorch 2.6+
_original_load = torch.load
def _safe_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_load(*args, **kwargs)
torch.load = _safe_load

# Patch torchaudio.load to use soundfile directly to avoid torchcodec crash
def _custom_torchaudio_load(filepath, *args, **kwargs):
    data, samplerate = sf.read(filepath, dtype='float32')
    if data.ndim == 1:
        data = data.reshape(1, -1)
    else:
        data = data.T
    return torch.from_numpy(data), samplerate
torchaudio.load = _custom_torchaudio_load

from TTS.api import TTS

class TTSEngine:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.models_dir = self.base_dir / "models"
        self.cache_dir = self.base_dir / "audio_cache"
        self.speaker_wav = self.models_dir / "male_04.wav"
        
        # Create directories if they don't exist
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Load the TTS model
        # Using xtts_v2 for high quality zero-shot cloning
        print("Initializing TTS engine (this might take a while if downloading)...")
        self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
        print("TTS Engine initialized.")

    def generate_audio(self, text: str, voice: str = "male_04.wav", lang: str = "en", file_id: int = None, audio_type: str = None) -> str:
        """
        Generates audio for the given text using the specified speaker_wav.
        Returns the path to the cached audio file.
        """
        if not text.strip():
            return ""
            
        speaker_wav = self.models_dir / voice
            
        # Check if the speaker file exists
        if not speaker_wav.exists():
            print(f"Warning: Voice file not found at: {speaker_wav}, falling back to male_04.wav")
            speaker_wav = self.models_dir / "male_04.wav"
            
        # Create a deterministic filename based on ID and type if available
        if file_id is not None and audio_type is not None:
            output_filename = f"{audio_type}_{file_id}.wav"
        else:
            text_hash = hashlib.md5(f"{voice}_{text}".encode('utf-8')).hexdigest()
            output_filename = f"{text_hash}.wav"
            
        output_filepath = self.cache_dir / output_filename
        
        # If not in cache, generate it
        if not output_filepath.exists():
            print(f"Generating audio for text: '{text[:30]}...' with voice: {voice}")
            self.tts.tts_to_file(
                text=text,
                file_path=str(output_filepath),
                speaker_wav=str(speaker_wav),
                language=lang
            )
        else:
            print(f"Audio found in cache for text: '{text[:30]}...' with voice: {voice}")
            
        return output_filename
