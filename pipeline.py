"""Free-first Lebanese Arabic voice commentary pipeline."""
from __future__ import annotations
import argparse, asyncio, json, re, subprocess
from pathlib import Path
from typing import Any, Iterable
import numpy as np

OFFICIAL_CHARACTERS = ("COLA", "BOU LE2CHE", "MR. FEHMEIN")

def validate_episode(episode: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(episode, dict):
        raise ValueError("Episode must be a JSON object")
    lines = episode.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("Episode must contain at least one dialogue line")
    for i, line in enumerate(lines, 1):
        if not isinstance(line, dict):
            raise ValueError(f"Line {i} must be an object")
        char = str(line.get("character", "")).strip().upper()
        text = str(line.get("text", "")).strip()
        if char not in OFFICIAL_CHARACTERS:
            raise ValueError(f"Unknown character on line {i}: {char or '(empty)'}")
        if not text:
            raise ValueError(f"Line {i} has empty text")
        line["character"], line["text"] = char, text
    episode.setdefault("title", "Untitled Episode")
    return episode

def assemble_audio(segments: Iterable[np.ndarray], sample_rate: int, pause_seconds: float = .35) -> np.ndarray:
    if sample_rate <= 0: raise ValueError("sample_rate must be positive")
    if pause_seconds < 0: raise ValueError("pause_seconds cannot be negative")
    items = [np.asarray(x, dtype=np.float32).reshape(-1) for x in segments]
    pause = np.zeros(round(sample_rate * pause_seconds), dtype=np.float32)
    parts = []
    for i, item in enumerate(items):
        if item.size: parts.append(item)
        if i < len(items)-1 and pause.size: parts.append(pause)
    if not parts: return np.zeros(0, dtype=np.float32)
    audio = np.concatenate(parts).astype(np.float32, copy=False)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    return audio * (0.98 / peak) if peak > .98 else audio

def _stamp(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, r = divmod(ms, 3600000); m, r = divmod(r, 60000); s, ms = divmod(r, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def format_srt(entries: list[dict[str, Any]], pause_seconds: float = .35) -> str:
    chunks=[]; cursor=0.0
    for i,e in enumerate(entries,1):
        duration=max(0.0,float(e["duration"]))
        chunks.append(f"{i}\n{_stamp(cursor)} --> {_stamp(cursor+duration)}\n{e['character']}: {e['text']}")
        cursor += duration + (pause_seconds if i < len(entries) else 0)
    return "\n\n".join(chunks)+"\n"

def _load(path: Path):
    with path.open(encoding="utf-8") as f: return json.load(f)

async def _speak(text: str, profile: dict, dest: Path):
    try: import edge_tts
    except ImportError as e: raise RuntimeError("Install edge-tts: pip install edge-tts") from e
    if not profile.get("voice"): raise ValueError("Character profile has no voice identifier")
    await edge_tts.Communicate(text=text, voice=profile["voice"], rate=profile.get("rate","+0%"),
        pitch=profile.get("pitch","+0Hz"), volume=profile.get("volume","+0%")).save(str(dest))

def _convert(src: Path, dst: Path, rate: int = 24000):
    try:
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(src),
            "-ar",str(rate),"-ac","1","-c:a","pcm_s16le",str(dst)],check=True,capture_output=True,text=True)
    except FileNotFoundError as e: raise RuntimeError("FFmpeg is required; install it and add ffmpeg to PATH.") from e
    except subprocess.CalledProcessError as e: raise RuntimeError(f"FFmpeg conversion failed: {e.stderr}") from e

def synthesize_episode(episode_path: Path, profiles_path: Path, output_dir: Path,
                       pause_seconds: float=.35, backend: str="edge"):
    if pause_seconds < 0: raise ValueError("pause_seconds cannot be negative")
    if backend != "edge": raise ValueError("Only the edge backend is configured in this repository build.")
    import soundfile as sf
    episode=validate_episode(_load(Path(episode_path))); profiles=_load(Path(profiles_path))
    for c in OFFICIAL_CHARACTERS:
        if not isinstance(profiles.get(c),dict) or not profiles[c].get("voice"):
            raise ValueError(f"Missing Edge TTS voice profile for {c}")
    line_dir=Path(output_dir)/"lines"; line_dir.mkdir(parents=True,exist_ok=True)
    segments=[]; entries=[]; sr=None
    for i,line in enumerate(episode["lines"],1):
        c=line["character"]; slug=re.sub(r"[^a-z0-9]+","_",c.lower()).strip("_")
        mp3=line_dir/f"line_{i:02d}_{slug}.mp3"; wav=line_dir/f"line_{i:02d}_{slug}.wav"
        asyncio.run(_speak(line["text"],profiles[c],mp3)); _convert(mp3,wav)
        audio, rate=sf.read(str(wav),dtype="float32")
        if audio.ndim>1: audio=np.mean(audio,axis=1,dtype=np.float32)
        if sr is None: sr=int(rate)
        elif sr != int(rate): raise RuntimeError("Inconsistent sample rates")
        segments.append(audio)
        entries.append({"character":c,"text":line["text"],"duration":len(audio)/int(rate),"voice":profiles[c]["voice"]})
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    audio_path=out/"episode_voiceover.wav"
    sf.write(str(audio_path),assemble_audio(segments,sr,pause_seconds),sr,subtype="PCM_16")
    srt_path=out/"captions.srt"; srt_path.write_text(format_srt(entries,pause_seconds),encoding="utf-8")
    (out/"episode_manifest.json").write_text(json.dumps({"title":episode["title"],
        "characters":list(OFFICIAL_CHARACTERS),"backend":"edge-tts","sample_rate":sr,
        "audio":audio_path.name,"captions":srt_path.name,"lines":entries},ensure_ascii=False,indent=2),encoding="utf-8")
    return audio_path,srt_path

def main():
    p=argparse.ArgumentParser(description="Generate a Lebanese Arabic multi-character voiceover and captions.")
    p.add_argument("--episode",type=Path,default=Path("episodes/pilot.json"))
    p.add_argument("--profiles",type=Path,default=Path("voices/profiles.json"))
    p.add_argument("--output",type=Path,default=Path("output/pilot"))
    p.add_argument("--pause",type=float,default=.35)
    p.add_argument("--backend",choices=("edge",),default="edge")
    a=p.parse_args()
    audio,captions=synthesize_episode(a.episode,a.profiles,a.output,a.pause,a.backend)
    print(f"Audio: {audio.resolve()}\nCaptions: {captions.resolve()}")

if __name__ == "__main__": main()
