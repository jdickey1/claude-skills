# Digest reference: video content handling (§3b)

> Part of the `digest` skill. Section, Step, EVAL and Gotchas references point back to `SKILL.md`. Moved sections: §3 and §4 → `references/fetch.md`; §3b → `references/video.md`; §5d → `references/adoption-pass.md`; §6 → `references/templates.md`; §7b and §7c → `references/hyperscale-and-queue.md`; EVALs 1-15 → `references/quality-checks.md`; §9 batch mode → `references/batch.md`.

## 3b. Video Content Handling

Video transcription is supported for **any URL** — X/Twitter native video, YouTube, and generic web pages with embedded video.

YouTube URLs try the §3 caption path first; this audio-plus-whisper path is the fallback for captions-disabled videos.

### Detection

**X/Twitter:** Check the syndication API response for `mediaDetails` entries with `"type": "video"` and a `video_info` object containing `variants`.

**General web pages:** After fetching page content, look for signs of embedded video:
- Page text is minimal but mentions a video player, "Video Player is loading", or duration timestamps
- The page title or URL suggests video content (e.g., "open_meeting", "webcast", "recording")
- The fetched content contains `<video>` references or known video platform embeds

When video is detected (or suspected), attempt to download and transcribe it.

### Download

**X/Twitter video** — extract the highest-bitrate MP4 URL from `video_info.variants` (filter for `content_type: "video/mp4"`, pick the highest `bitrate`):

```bash
curl -L -o /tmp/digest-video.mp4 "{MP4_URL}"
```

**All other video** — use `yt-dlp` which handles YouTube, HTML5 video, and most embedded players:

```bash
# Download audio only (much faster and smaller than full video)
yt-dlp -x --audio-format wav --audio-quality 0 -o "/tmp/digest-audio.%(ext)s" "URL_HERE"
```

If `yt-dlp` fails (some custom players are unsupported), try using Playwright to find the direct video/audio source URL from the page, then download with `curl -L`.

### Transcribe

```bash
# For files under 60 minutes — use base model
transcribe /tmp/digest-audio.wav base

# For files over 60 minutes — use tiny model (faster, less accurate)
transcribe /tmp/digest-audio.wav tiny

# Clean up after transcription
rm /tmp/digest-audio.wav /tmp/digest-video.mp4 2>/dev/null
```

### Important notes
- `transcribe` is at `/usr/local/bin/transcribe` — available to all VPS users.
- The script auto-limits CPU to 80% via cpulimit and uses 2 threads to avoid overloading the shared VPS.
- The script outputs timestamped segments. Use the full transcript as the primary content for analysis — it replaces the page text as the "raw content."
- Include any original page text as context alongside the transcript.
- If transcription fails, fall back to analyzing only the page text and note that the video could not be transcribed.
- Set `source_type` to include `Video` when video content was transcribed (e.g., `X Video`, `Meeting Video`, `Webcast`).
