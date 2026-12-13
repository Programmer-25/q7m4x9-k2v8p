# Original 3D Shorts Generator

A free-tier-friendly cloud prototype for making original vertical 3D explainer Shorts. Rendering runs in GitHub Actions, so your PC does not need to stay on. Nothing is published automatically.

## 3D explainer renderer

Workflow: **Actions → Generate 3D Explainer Short → Run workflow**.

- Starts with a 12-second render test; 30- and 45-second options are available.
- Builds an original 3D bedroom with layered set dressing, props, cinematic lighting, depth of field, and animated camera travel in Blender.
- Adds original narration with local text-to-speech, captions, an ambient audio bed, and a vertical 720 × 1280 MP4 at 18 FPS.
- Uploads the MP4 and subtitle file as a 7-day GitHub Actions artifact.
- Manual-only: it runs only when you start it.

The first built-in story is an explainer about sleep deprivation. This is a renderer prototype, not yet an automatic topic researcher or a general-purpose script/scene generator. The first successful render must still be reviewed for visual and audio quality before expanding the story library.

## Alternate renderer

The older **Generate a Short** workflow remains available as a separate Blender-based prototype.

## Important limitations

- The character and environment are procedural Blender assets; this is an original production prototype, not a replica of any creator's proprietary assets. They are not yet at the quality level of a professional 3D animation studio.
- The local free TTS voice is a temporary narration voice and may be replaced after the first render review.
- GitHub Actions has usage and runtime limits; public repositories do not provide unlimited rendering.
- Artifacts expire after 7 days.
- No YouTube publishing integration is enabled.

## Safety

Never commit API keys, OAuth credentials, or personal information. No credentials are needed for either renderer. Publishing remains disabled unless a later version adds an explicit approval step.
