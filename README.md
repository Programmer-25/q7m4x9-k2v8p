# Original 3D Shorts Studio

A free-tier-friendly cloud prototype for making original vertical 3D explainer Shorts. Rendering runs in GitHub Actions, so your PC does not need to stay on. Nothing is published automatically.

## New 3D explainer renderer

Workflow: **Actions → Generate 3D Explainer Short → Run workflow**.

- Starts with a 12-second render test; 30- and 45-second options are available.
- Procedurally builds an original 3D bedroom, character, props, and cinematic camera shots in Blender.
- Adds original narration with local text-to-speech, captions, an ambient audio bed, and a vertical MP4 encode.
- Uploads the MP4 and subtitle file as a 7-day GitHub Actions artifact.
- Manual-only: it runs only when you start it.

The first built-in story is an explainer about sleep deprivation. This is a renderer prototype, not yet an automatic topic researcher or a general-purpose script/scene generator. The first successful render must still be reviewed for visual and audio quality before expanding the story library.

## Previous prototype

The older **Generate a Short** workflow and Roblox Studio smoke-test workflow are retained for reference. The Roblox smoke test is experimental and is not part of the new 3D explainer workflow.

## Important limitations

- The current character and environment are procedural Blender assets. They are not yet at the quality level of a professional 3D animation studio.
- The local free TTS voice is a temporary narration voice and may be replaced after the first render review.
- GitHub Actions has usage and runtime limits; public repositories do not provide unlimited rendering.
- Artifacts expire after 7 days.
- No YouTube publishing integration is enabled.

## Safety

Never commit API keys, OAuth credentials, Roblox cookies, or personal information. No credentials are needed for the renderer. Publishing remains disabled unless a later version adds an explicit approval step.
