#!/usr/bin/env python3
"""Build narration using one optional Groq script request and local Piper TTS."""
import argparse
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

MODEL = "openai/gpt-oss-20b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
FALLBACK_30 = (
    "After one night without sleep, your brain starts to struggle. "
    "Your reactions slow down, and staying focused becomes harder. "
    "Even simple tasks can take more effort. As sleep loss builds, "
    "your brain may misread what you see and hear. It is a warning, "
    "not a superpower. Sleep helps your brain recover, so listen to "
    "your body and get the rest you need."
)
FALLBACK_12 = (
    "After a sleepless night, your reactions slow down. Your focus slips, "
    "and even simple tasks take more effort. Your brain needs rest."
)


def run(command, **kwargs):
    subprocess.run(command, check=True, **kwargs)


def make_script(duration):
    short = duration <= 15
    fallback = FALLBACK_12 if short else FALLBACK_30
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        print("GROQ_API_KEY not set; using built-in narration.")
        return fallback

    target = "20 to 28 words" if short else "58 to 72 words"
    visual_scope = (
        "The 12-second preview only shows a person sleeping, a clock, "
        "waking up tired, slower reactions, and loss of focus. Do not mention "
        "hallucinations or scenes that are not shown."
        if short else
        "The full video shows a person struggling to stay awake, a clock, "
        "slowing reactions, loss of focus, visual misinterpretation, and "
        "finally recovery through sleep."
    )
    prompt = (
        "Write a concise, engaging voiceover for a vertical 3D explainer "
        "Short about the effects of sleep deprivation. " + visual_scope + " "
        "Use plain, natural spoken English, short sentences, and accurate "
        "general health information. Do not invent statistics, diagnoses, "
        "or dramatic medical claims. Do not add headings, stage directions, "
        f"quotes, or calls to subscribe. Length: {target}. Return only the "
        "spoken narration."
    )
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You write clear, accurate narration for short videos."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.65,
        "max_tokens": 220 if short else 420,
    }).encode("utf-8")
    request = urllib.request.Request(
        GROQ_URL, data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        text = re.sub(r"^\s*[\"'“”]+|[\"'“”]+\s*$", "", text)
        words = re.findall(r"\b[\w’'-]+\b", text)
        low, high = ((16, 32) if short else (50, 82))
        if not low <= len(words) <= high:
            raise ValueError(f"Generated narration length out of range: {len(words)} words")
        print(f"GROQ_SCRIPT_OK model={MODEL} words={len(words)}")
        return text
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, ValueError,
            IndexError, json.JSONDecodeError) as exc:
        print(f"Groq script generation unavailable ({type(exc).__name__}); using fallback.")
        return fallback


def synthesize(text, voice_path, output_path):
    piper = os.environ.get("PIPER_BIN", "piper")
    if voice_path and Path(voice_path).is_file():
        try:
            run([piper, "--model", voice_path, "--output_file", str(output_path)],
                input=text, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print("TTS_ENGINE=piper")
            return
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"Piper unavailable ({type(exc).__name__}); falling back to eSpeak NG.")
    run(["espeak-ng", "-v", "en-us+f3", "-s", "148", "-p", "48",
         "-a", "165", "-w", str(output_path), text])
    print("TTS_ENGINE=espeak-ng")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--script-output", default="output/narration.txt")
    args = parser.parse_args()

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    script = make_script(args.duration)
    script_path = Path(args.script_output)
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(script + "\n", encoding="utf-8")

    voice = output.with_suffix(".voice.wav")
    synthesize(script, os.environ.get("PIPER_MODEL", ""), voice)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(voice)],
        capture_output=True, text=True, check=True,
    )
    source_duration = float(probe.stdout.strip())
    tempo = max(0.92, min(1.12, source_duration / args.duration))
    graph = (
        f"[0:a]atempo={tempo:.5f},apad,atrim=0:{args.duration:.3f},"
        "volume=1.0[v];"
        f"[1:a]volume=0.018,atrim=0:{args.duration:.3f}[m];"
        "[v][m]amix=inputs=2:duration=first,loudnorm=I=-16:TP=-1.5[a]"
    )
    run([
        "ffmpeg", "-y", "-i", str(voice), "-f", "lavfi", "-i",
        f"sine=frequency=55:sample_rate=44100:duration={args.duration}",
        "-filter_complex", graph, "-map", "[a]", "-t", str(args.duration),
        "-c:a", "aac", "-b:a", "160k", str(output),
    ])
    voice.unlink(missing_ok=True)
    print("AUDIO_BUILD_OK", "duration", args.duration, "tempo", round(tempo, 3))


if __name__ == "__main__":
    main()
