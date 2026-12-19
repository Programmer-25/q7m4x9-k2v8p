# What-if Shorts Generator

A PC-off YouTube Shorts workflow that runs in GitHub Actions. It uses Groq's built-in browser search to research a fresh hypothetical scenario and write the narration, then renders an original procedural animation with offline narration. Nothing is published automatically.

## Run it
1. Open Actions → Generate What-if Short → Run workflow.
2. Leave the topic as ai to let Groq research a new scenario, or choose a curated topic.
3. Choose 30, 45, or 60 seconds.
4. Wait for the run to finish.
5. Download the artifact and review the MP4, narration, source links, and REVIEW.md.
6. Publish manually only if you approve it.

## AI research and scriptwriting
- Groq model: openai/gpt-oss-120b.
- Uses Groq's built-in browser_search tool in the same chat-completion request.
- One Groq API request per new video; no automatic retry loop.
- A cached researched script is reused if the same GitHub Actions run is rerun.
- The script must include at least two HTTPS source links, a hook, 3–6 narration beats, a visual category, and a fact-check note.
- If Groq is unavailable, the key is missing, or the response fails validation, the workflow falls back to a curated script.
- The API key is read only from the GitHub Actions secret GROQ_API_KEY; never put it in a committed file.

## Rendering
- 720 × 1280 vertical MP4, 24 FPS
- Original procedural visuals; no stock footage or reused creator clips
- Piper offline TTS with eSpeak NG fallback
- Burned-in beat captions
- FFmpeg final assembly and technical validation
- Manual-only workflow; artifact retention is 7 days
- No YouTube upload or publishing credentials

## Cost and limits
The renderer uses free/open-source software and makes no paid API calls. Groq's free-plan availability and rate limits are controlled by Groq and can change; this workflow does not upgrade the account or enable paid billing. GitHub Actions also has account-specific included-minute limits, so cloud compute is not unlimited. Curated local scripts are used when Groq cannot be called.

## Human approval
The generated script and sources are research starting points, not a guarantee of correctness. Watch the complete video, open the sources, verify scientific claims and pronunciation, and approve it yourself before publishing.