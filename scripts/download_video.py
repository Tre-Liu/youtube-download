#!/usr/bin/env python3
"""Workspace-local video downloader wrapper for Codex skills."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


MASTER_SPEC = "yt-dlp[default] @ https://github.com/yt-dlp/yt-dlp/archive/master.tar.gz"
PYPI_SPEC = "yt-dlp[default]"


def run(cmd: list[str], *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    print("+ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, env=env, text=True)


def pip_install(target: Path, spec: str) -> None:
    target.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "pip", "install", "--target", str(target), "--upgrade", spec]
    result = run(cmd)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def yt_dlp_env(cache_dir: Path) -> dict[str, str]:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(cache_dir) if not existing else str(cache_dir) + os.pathsep + existing
    return env


def install_yt_dlp(cache_dir: Path, source: str) -> dict[str, str]:
    specs = [MASTER_SPEC] if source == "master" else [PYPI_SPEC, MASTER_SPEC]
    last_error = 0
    for spec in specs:
        try:
            pip_install(cache_dir, spec)
            env = yt_dlp_env(cache_dir)
            version = subprocess.run(
                [sys.executable, "-m", "yt_dlp", "--version"],
                env=env,
                text=True,
                capture_output=True,
            )
            if version.returncode == 0:
                print(f"yt-dlp version: {version.stdout.strip()}", flush=True)
                return env
            last_error = version.returncode
        except SystemExit as exc:
            last_error = int(exc.code or 1)
            if spec == PYPI_SPEC:
                print("PyPI install failed; trying the GitHub master build.", flush=True)
                continue
            raise
    raise SystemExit(last_error or 1)


def snapshot_files(output_dir: Path) -> set[Path]:
    if not output_dir.exists():
        return set()
    return {p.resolve() for p in output_dir.iterdir() if p.is_file()}


def verify_outputs(output_dir: Path, before: set[Path]) -> list[Path]:
    after = snapshot_files(output_dir)
    candidates = sorted(after - before)
    if not candidates:
        candidates = sorted(after, key=lambda p: p.stat().st_mtime, reverse=True)[:3]

    good: list[Path] = []
    for path in candidates:
        if path.exists() and path.stat().st_size > 0 and not path.name.endswith(".part"):
            good.append(path)
    return good


def describe_file(path: Path) -> None:
    size = path.stat().st_size
    print(f"OUTPUT={path}", flush=True)
    print(f"SIZE_BYTES={size}", flush=True)
    file_bin = shutil.which("file")
    if file_bin:
        subprocess.run([file_bin, str(path)], text=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Download a video URL with a workspace-local yt-dlp.")
    parser.add_argument("url", help="Video, audio, or playlist URL")
    parser.add_argument("--output-dir", default="outputs", help="Directory for downloaded media")
    parser.add_argument("--cache-dir", default=".codex-video-download/yt_dlp", help="Local yt-dlp install cache")
    parser.add_argument("--playlist", action="store_true", help="Download the whole playlist")
    parser.add_argument("--audio-only", action="store_true", help="Download best audio only")
    parser.add_argument("--format", default=None, help="yt-dlp format selector")
    parser.add_argument("--list-formats", action="store_true", help="List formats instead of downloading")
    parser.add_argument("--latest-source", choices=["auto", "pypi", "master"], default="auto")
    parser.add_argument("--cookies-file", help="Cookies file explicitly provided by the user")
    parser.add_argument("--downloader", help="External downloader such as curl or aria2c")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    cache_dir = Path(args.cache_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    source = "master" if args.latest_source == "master" else "auto"
    env = install_yt_dlp(cache_dir, source)

    ytdlp = [sys.executable, "-m", "yt_dlp"]
    cmd = ytdlp + ["--restrict-filenames", "--retries", "10", "--fragment-retries", "10"]

    if args.list_formats:
        cmd += ["-F"]
    else:
        cmd += ["--force-overwrites"]
        template = str(output_dir / "%(title).120B [%(id)s].%(ext)s")
        cmd += ["-o", template]

    if args.playlist:
        cmd.append("--yes-playlist")
    else:
        cmd.append("--no-playlist")

    if args.audio_only:
        cmd += ["-f", args.format or "bestaudio/best"]
    elif args.format:
        cmd += ["-f", args.format]
    elif not args.list_formats:
        cmd += ["-f", "best[acodec!=none][vcodec!=none]/best"]

    if args.cookies_file:
        cmd += ["--cookies", args.cookies_file]

    if args.downloader:
        cmd += ["--downloader", args.downloader]

    cmd.append(args.url)

    before = snapshot_files(output_dir)
    result = run(cmd, env=env)
    if result.returncode != 0:
        print("Download failed. Inspect the yt-dlp error above before retrying.", file=sys.stderr)
        return result.returncode

    if args.list_formats:
        return 0

    outputs = verify_outputs(output_dir, before)
    if not outputs:
        print("No non-empty media file was created.", file=sys.stderr)
        return 2

    for path in outputs:
        describe_file(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
