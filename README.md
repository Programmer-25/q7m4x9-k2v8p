# In This World Studio

A free-tier-friendly prototype for creating original, Roblox-inspired vertical story shorts. Rendering runs in GitHub Actions, so your personal PC does not need to stay on.

## Current prototype

- Blender creates an original block-style 3D scene with two characters, a city backdrop, lighting, a floating story prop, and simple character/camera animation.
- FFmpeg turns rendered frames into a vertical MP4 and burns in story captions.
- GitHub Actions stores the preview as an artifact for 7 days.
- The workflow is manual. Nothing is uploaded to YouTube.

## Create a preview from your phone

1. Open the repository's **Actions** tab.
2. Select **Generate a Short**.
3. Tap **Run workflow**.
4. Optionally enter a premise. Leave it blank to use the built-in three-lives idea.
5. Choose 15, 20, or 25 seconds, then run it.
6. When the run finishes, open it and download the artifact named `in-this-world-preview-...`.

## Important limitations

- This is a visual proof of concept, not a finished automated Shorts studio.
- The first version uses original procedural 3D assets and caption storytelling. It does not use Roblox Studio or copy another creator's characters, scripts, or assets.
- There is no generated voiceover, approval dashboard, or YouTube publishing integration yet.
- GitHub Actions has usage and runtime limits. Public repositories do not provide unlimited rendering.
- Artifacts are temporary and expire after 7 days.

## Safety and secrets

Never commit API keys, OAuth credentials, tokens, or personal information. No credentials are needed for this prototype. Publishing will remain disabled unless a later version adds an explicit approval step.
