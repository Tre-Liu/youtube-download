---
name: download-video
description: Download public video URLs into the workspace with yt-dlp, including YouTube links, single-video links embedded in playlists, and common video/audio sites. Use when the user asks Codex to download, save, fetch, or archive a video/audio URL, asks for yt-dlp help, or provides a YouTube/video URL and wants a local media file.
---

# Download Video

## Workflow

Use `scripts/download_video.py` for the actual download. It installs or updates `yt-dlp` into a workspace-local cache, downloads to `outputs/` by default, and verifies that a non-empty media file was created.

For a single video URL:

```bash
python3 /path/to/download-video/scripts/download_video.py "VIDEO_URL"
```

For a playlist the user explicitly wants:

```bash
python3 /path/to/download-video/scripts/download_video.py --playlist "PLAYLIST_URL"
```

For audio only:

```bash
python3 /path/to/download-video/scripts/download_video.py --audio-only "VIDEO_URL"
```

Prefer the current Codex bundled Python if available from `load_workspace_dependencies`; otherwise use `python3`.

## Defaults

- Save user-facing deliverables in `outputs/`.
- Use `--no-playlist` unless the user explicitly asks for the whole playlist.
- Use a single-file format by default to avoid requiring ffmpeg for audio/video merging.
- Update/install `yt-dlp` in a local cache on each run, because video sites change frequently.
- Do not read browser cookies automatically. If authentication is needed, ask the user first and prefer a user-provided cookies file.

## When Downloads Fail

Read the error before trying fixes.

- `HTTP Error 403`, `SABR`, or `PO Token`: rerun with `--latest-source master`; if it still fails, explain that YouTube may require a PO token or an authenticated cookies file.
- `Sign in to confirm`, age checks, private/member videos, or paid content: ask the user for authorization and a cookies file exported by the user. Do not probe browser cookie stores.
- `ffmpeg not found`: keep the default single-file mode, or install ffmpeg only if the user wants best separate video/audio streams merged.
- `requested format not available`: rerun with `--list-formats`, then select a visible format with `--format`.
- Network/DNS/TLS errors: rerun once; if the environment restricts network, request escalation/approval according to the client policy.

See `references/yt-dlp-notes.md` for command patterns and troubleshooting details.

## Verification

Before saying the download is complete, confirm:

1. The command exited with status 0.
2. The output file exists in `outputs/`.
3. The file size is greater than 0.
4. `file <path>` or platform media metadata identifies it as a media file when available.

Report the final local path, file size, and any quality limitation such as `360p single-file MP4`.
