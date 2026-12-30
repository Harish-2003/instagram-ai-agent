"""Local neural speech fallback. Captions use measured sentence audio, not guessed word times."""
from __future__ import annotations
import asyncio
import json
import os
import re
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

VOICE_NAME = "en_US-ryan-medium"

@lru_cache(maxsize=1)
def _voice():
    from piper import PiperVoice
    model = Path(os.getenv("PIPER_MODEL", str(Path.home()/".cache"/"ai-video-agent"/(VOICE_NAME+".onnx"))))
    if not model.is_file() or not Path(str(model)+".json").is_file():
        raise RuntimeError(f"Piper voice is missing: {model}. Install the model before running.")
    return PiperVoice.load(str(model))

def _synthesize(text, audio, subtitles):
    from piper import SynthesisConfig
    rate=24000
    voice=_voice()
    sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+",text) if s.strip()]
    offsets=[]
    cursor=0
    with wave.open(str(audio),"wb") as out:
        out.setparams((1,2,rate,0,"NONE","not compressed"))
        for i,sentence in enumerate(sentences):
            native=audio.parent/f"sentence_{i}.wav"
            with wave.open(str(native),"wb") as part:
                voice.synthesize_wav(sentence,part,syn_config=SynthesisConfig(length_scale=1.08))
            pcm=subprocess.check_output(["ffmpeg","-nostdin","-loglevel","error","-i",str(native),"-ar",str(rate),"-ac","1","-f","s16le","-"])
            if not pcm: raise RuntimeError("Piper generated empty speech")
            start=cursor/rate
            out.writeframesraw(pcm)
            cursor+=len(pcm)//2
            offsets.append([start,cursor/rate,sentence])
            if i+1<len(sentences):
                pause=round(rate*.12)
                out.writeframesraw(b"\x00\x00"*pause)
                cursor+=pause
    (audio.parent/"words.json").write_text(json.dumps(offsets))
    subtitles.write_text("",encoding="utf-8")

async def piper_speech(text, audio, subtitles):
    await asyncio.to_thread(_synthesize,text,audio,subtitles)
