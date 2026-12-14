#!/usr/bin/env python3
"""Create narration offline with Piper, falling back to eSpeak NG.

No network requests, API keys, subscriptions, or usage-based services are used.
"""
import argparse
import subprocess
from pathlib import Path
import os

FALLBACK_30 = (
    "After one night without sleep, your brain starts to struggle. "
    "Your reactions slow down, and staying focused becomes harder. "
    "Even simple tasks can take more effort. Sleep loss can also make "
    "it harder to judge what you see and hear. It is a warning, not a "
    "superpower. Sleep helps your brain recover, so give your body the rest it needs."
)
FALLBACK_12 = (
    "After a sleepless night, your reactions slow down. "
    "Your focus slips, and even simple tasks take more effort. "
    "Your brain needs rest."
)


def run(command, **kwargs):
    subprocess.run(command, check=True, **kwargs)


def make_script(duration):
    # Deliberately offline and deterministic: there is no API fallback.
    return FALLBACK_12 if duration <= 15 else FALLBACK_30


def synthesize(text, voice_path, output_path):
    piper = os.environ.get("PIPER_BIN", "piper")
    if voice_path and Path(voice_path).is_file():
        try:
            run(
                [piper, "--model", voice_path, "--output_file", str(output_path)],
                input=text,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            print("TTS_ENGINE=piper")
            return
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"Piper unavailable ({type(exc).__name__}); using eSpeak NG.")

    run([
        "espeak-ng", "-v", "en-us", "-s", "142", "-p", "48",
        "-a", "175", "-w", str(output_path), text,
    ])
    print("TTS_ENGINE=espeak-ng")


def probe_duration(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    duration = float(result.stdout.strip())
    if duration <= 0:
        raise RuntimeError("TTS produced an empty audio file")
    return duration


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--script-output", default="output/narration.txt")
    args = parser.parse_args()

    if args.duration <= 0:
        raise ValueError("Duration must be greater than zero")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    script = make_script(args.duration)

    script_path = Path(args.script_output)
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(script + "\n", encoding="utf-8")

    voice = output.with_suffix(".voice.wav")
    synthesize(script, os.environ.get("PIPER_MODEL", ""), voice)
    source_duration = probe_duration(voice)

    # Keep speech intelligible: only modestly adjust speed, then pad/trim.
    tempo = max(0.90, min(1.10, source_duration / args.duration))
    graph = (
        f"[0:a]atempo={tempo:.5f},apad,atrim=0:{args.duration:.3f},"
        "loudnorm=I=-16:TP=-1.5[a]"
    )
    run([
        "ffmpeg", "-y", "-i", str(voice), "-filter_complex", graph,
        "-map", "[a]", "-t", str(args.duration),
        "-c:a", "aac", "-b:a", "160k", str(output),
    ])
    voice.unlink(missing_ok=True)

    final_duration = probe_duration(output)
    if abs(final_duration - args.duration) > 0.6:
        raise RuntimeError(
            f"Audio duration mismatch: expected {args.duration}, got {final_duration}"
        )
    print(
        "AUDIO_BUILD_OK",
        f"duration={final_duration:.2f}",
        f"speech_tempo={tempo:.3f}",
        "background_music=off",
    )


if __name__ == "__main__":
    main()
