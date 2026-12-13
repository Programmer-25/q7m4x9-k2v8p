# Original 3D Shorts Generator

A free-tier-friendly cloud prototype for producing original vertical 3D explainer Shorts. Rendering runs in GitHub Actions, so your PC does not need to stay on. Nothing is published automatically.

## Current renderer: Three.js

Workflow: **Actions → Generate 3D Explainer Short (Three.js) → Run workflow**.

- Browser-based Three.js rendering using Playwright and headless Chromium.
- Reusable articulated cartoon character with facial expressions and pose controls.
- Shot-by-shot animation with camera moves, depth of field, bloom, color grading, lighting and captions.
- Procedural environments and props.
- Optional Groq script generation using one request per render (openai/gpt-oss-20b).
- Local Piper narration voice; eSpeak NG is retained as a fallback.
- 720 × 1280, 18 FPS MP4.
- Manual-only workflow; 12-second preview or 30-second full test.
- Uploads the MP4, narration text and sample still frames as a 7-day artifact.
- No YouTube publishing integration.

The built-in sample story explores what sleep deprivation can do to attention and perception. It is a visual production test, not medical advice.

## Groq setup

Add a repository Actions secret named GROQ_API_KEY to enable script generation. Without it, the workflow uses its built-in narration and still renders. The workflow makes at most one text-generation request per render; it does not call Groq repeatedly or use Groq for video rendering.

Groq model availability and free-tier limits can change. The current configured model is openai/gpt-oss-20b; check the limits shown in your Groq account before increasing render frequency.

Speech is generated locally with Piper, not Groq's paid text-to-speech endpoint. This keeps TTS character charges out of the workflow. eSpeak NG remains a fallback if Piper cannot start.

## Engine attribution

The character rig, procedural materials, animation helpers, rendering shell and post-processing foundations are adapted from the MIT-licensed [claude-animation-skills](https://github.com/authrain-cloud-abdullahformuli/claude-animation-skills) repository by Abdullah Formuli. The MIT license and attribution are included in render/threejs/THIRD_PARTY_NOTICES.md. The story, shot design, narration and scene assembly in this repository are original.

## Current limitations

- The new renderer is a major technical change, not a guarantee of studio-level quality. Each cloud render must be checked frame-by-frame and visually reviewed.
- The sample story currently has one reusable character and a limited set of environments.
- GitHub Actions has runtime and usage limits; it is not unlimited free rendering.
- Artifacts expire after 7 days.
- Publishing remains disabled unless a later version adds an explicit approval step.

## Safety

Never commit API keys, OAuth credentials, or personal information. Store the Groq key only as a GitHub Actions secret. No credentials are needed for rendering. Publishing remains disabled.
