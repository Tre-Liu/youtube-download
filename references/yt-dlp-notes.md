# yt-dlp Notes

## Installation Strategy

Prefer a workspace-local Python install so Codex does not mutate the user's global environment:

```bash
python3 -m pip install --target .codex-video-download/yt_dlp --upgrade "yt-dlp[default]"
```

If current YouTube extraction fails because the packaged release is stale, use the official GitHub master source:

```bash
python3 -m pip install --target .codex-video-download/yt_dlp --upgrade "yt-dlp[default] @ https://github.com/yt-dlp/yt-dlp/archive/master.tar.gz"
```

## Useful Commands

List formats:

```bash
python3 scripts/download_video.py --list-formats "URL"
```

Download one video from a playlist URL:

```bash
python3 scripts/download_video.py "URL_WITH_LIST_PARAMETER"
```

Download a whole playlist:

```bash
python3 scripts/download_video.py --playlist "PLAYLIST_URL"
```

Retry with GitHub master yt-dlp:

```bash
python3 scripts/download_video.py --latest-source master "URL"
```

Use a user-provided cookies file:

```bash
python3 scripts/download_video.py --cookies-file /path/to/cookies.txt "URL"
```

## Safety

Do not use `--cookies-from-browser` unless the user explicitly requests it after being told it reads sensitive browser authentication material. Prefer `--cookies /path/to/cookies.txt` where the user exports and provides the file.

Respect copyright and site terms. Download only content the user is allowed to save.
