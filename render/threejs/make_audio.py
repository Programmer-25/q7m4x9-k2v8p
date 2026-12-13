#!/usr/bin/env python3
import argparse, subprocess
from pathlib import Path

SCRIPT = ("If you stay awake all night, your brain does not simply get tired. "
          "Your reaction time slows, and focusing becomes harder. "
          "As sleep loss continues, attention and judgment can deteriorate. "
          "You may even misinterpret what you see or hear. "
          "That is not a superpower. It is a warning that your brain needs recovery. "
          "Sleep supports memory, focus, and the systems that keep you functioning. "
          "So when your body tells you to rest, listen.")

def run(args):
    subprocess.run(args, check=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--duration",type=float,required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    voice=out.with_suffix(".voice.wav")
    run(["espeak-ng","-v","en-us+f3","-s","154","-p","48","-a","165","-w",str(voice),SCRIPT])
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(voice)],capture_output=True,text=True,check=True)
    source=float(probe.stdout.strip())
    tempo=max(.5,min(2.0,source/a.duration))
    # A quiet low-frequency ambient bed, generated locally; no external media.
    graph=f"[0:a]atempo={tempo:.5f},apad,volume=1.0[v];[1:a]volume=0.035[m];[v][m]amix=inputs=2:duration=first,loudnorm=I=-16:TP=-1.5[a]"
    run(["ffmpeg","-y","-i",str(voice),"-f","lavfi","-i",f"sine=frequency=55:sample_rate=44100:duration={a.duration}",
         "-filter_complex",graph,"-map","[a]","-t",str(a.duration),"-c:a","aac","-b:a","160k",str(out)])
    voice.unlink(missing_ok=True)
    print("AUDIO_BUILD_OK", "duration", a.duration, "tempo", round(tempo,3))

if __name__=="__main__": main()
