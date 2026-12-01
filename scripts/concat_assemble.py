#!/usr/bin/env python3
"""Assemble ordered video clips with a full narration track through Concat's MCP API."""

from __future__ import annotations

import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

VIDEO_SUFFIXES = {".mp4", ".m4v", ".mov", ".mkv", ".webm", ".avi"}


def natural_key(path: Path) -> list[Any]:
    return [int(part) if part.isdigit() else part.casefold()
            for part in re.split(r"(\d+)", path.name)]


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def positive_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a number") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


class ConcatMcp:
    """Small stdio MCP client for the official Concat application server."""

    def __init__(self, executable: str, env: dict[str, str]) -> None:
        self.process = subprocess.Popen(
            [executable, "--mcp", "headless"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
            env=env,
        )
        self.lines: queue.Queue[str | None] = queue.Queue()
        self.request_id = 0
        self.reader = threading.Thread(target=self._read_stdout, daemon=True)
        self.reader.start()
        try:
            self.rpc("initialize", {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "roblox-in-this-town", "version": "1.0"},
            })
            self._write({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except Exception:
            self.close()
            raise

    def _read_stdout(self) -> None:
        assert self.process.stdout is not None
        for line in self.process.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def _write(self, message: dict[str, Any]) -> None:
        if self.process.stdin is None or self.process.poll() is not None:
            raise RuntimeError("Concat MCP process is not running")
        self.process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.process.stdin.flush()

    def rpc(self, method: str, params: dict[str, Any] | None = None,
            timeout: float = 60.0) -> dict[str, Any]:
        self.request_id += 1
        request_id = self.request_id
        message: dict[str, Any] = {"jsonrpc": "2.0", "id": request_id, "method": method}
        if params is not None:
            message["params"] = params
        self._write(message)
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"Timed out waiting for Concat MCP method {method}")
            try:
                line = self.lines.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError(f"Timed out waiting for Concat MCP method {method}") from exc
            if line is None:
                raise RuntimeError("Concat MCP server exited unexpectedly")
            try:
                response = json.loads(line)
            except json.JSONDecodeError as exc:
                raise RuntimeError(f"Concat MCP returned invalid JSON: {line[:300]}") from exc
            if response.get("id") != request_id:
                continue  # Ignore progress notifications and unrelated server messages.
            if "error" in response:
                raise RuntimeError(f"Concat MCP {method} failed: {response['error']}")
            return response.get("result", {})

    def tool(self, name: str, arguments: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
        result = self.rpc("tools/call", {"name": name, "arguments": arguments}, timeout)
        if result.get("isError"):
            details = "\n".join(item.get("text", "") for item in result.get("content", []))
            raise RuntimeError(f"Concat tool {name} failed: {details or result}")
        structured = result.get("structuredContent")
        if isinstance(structured, dict):
            return structured
        text = "\n".join(item.get("text", "") for item in result.get("content", [])
                          if item.get("type") == "text")
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Concat tool {name} returned no readable project data: {text[:500]}") from exc
        if not isinstance(value, dict):
            raise RuntimeError(f"Concat tool {name} returned an unexpected response")
        return value

    def close(self) -> None:
        if self.process.poll() is None:
            try:
                if self.process.stdin is not None:
                    self.process.stdin.close()
                self.process.wait(timeout=3)
            except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
                self.process.terminate()
                try:
                    self.process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait(timeout=5)

    def __enter__(self) -> "ConcatMcp":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def decode_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="*", type=Path,
                        help="Video files in story order; omit to read --clips-dir")
    parser.add_argument("--clips-dir", type=Path,
                        help="Read video files from this folder, naturally sorted by filename")
    parser.add_argument("--narration", required=True, type=Path,
                        help="Complete narration audio generated by Muse (WAV, MP3, M4A, etc.)")
    parser.add_argument("--output", type=Path, default=Path("output/final.mp4"),
                        help="Destination MP4 (default: output/final.mp4)")
    parser.add_argument("--project-dir", type=Path,
                        help="Optional folder for the saved Concat project")
    parser.add_argument("--width", type=positive_int, default=1080)
    parser.add_argument("--height", type=positive_int, default=1920)
    parser.add_argument("--fps", type=positive_int, default=30)
    parser.add_argument("--max-clip-seconds", type=positive_float, default=10.0,
                        help="Per-clip duration cap (default: 10 seconds)")
    parser.add_argument("--duration-tolerance", type=float, default=0.1,
                        help="Probe tolerance above the per-clip cap, in seconds")
    parser.add_argument("--crf", type=positive_int, default=20,
                        help="H.264 quality setting; lower is higher quality (default: 20)")
    parser.add_argument("--concat-binary", default="concat",
                        help="Concat executable (default: concat on PATH)")
    parser.add_argument("--overwrite", action="store_true",
                        help="Replace an existing output MP4")
    args = parser.parse_args()

    if args.clips and args.clips_dir:
        parser.error("Use positional clips or --clips-dir, not both")
    if args.duration_tolerance < 0:
        parser.error("--duration-tolerance must be zero or greater")
    if args.width % 2 or args.height % 2:
        parser.error("--width and --height must be even numbers")
    return args


def discover_clips(args: argparse.Namespace) -> list[Path]:
    if args.clips:
        raw_paths = args.clips
    else:
        folder = args.clips_dir or Path("clips")
        if not folder.is_dir():
            raise RuntimeError(f"Clip folder does not exist: {folder}")
        raw_paths = sorted((p for p in folder.iterdir()
                            if p.is_file() and p.suffix.casefold() in VIDEO_SUFFIXES),
                           key=natural_key)
    clips = [Path(p).expanduser().resolve() for p in raw_paths]
    if not clips:
        raise RuntimeError("No video clips found; add clips or specify --clips-dir")
    if len(set(clips)) != len(clips):
        raise RuntimeError("The same clip path was supplied more than once")
    for clip in clips:
        if not clip.is_file():
            raise RuntimeError(f"Clip does not exist or is not a file: {clip}")
        if clip.suffix.casefold() not in VIDEO_SUFFIXES:
            raise RuntimeError(f"Unsupported video extension: {clip}")
    return clips


def media_for_path(state: dict[str, Any], path: Path) -> dict[str, Any]:
    for item in state.get("media", []):
        saved_path = item.get("path")
        if saved_path and Path(saved_path).expanduser().resolve() == path:
            return item
    created_id = state.get("createdId")
    if created_id:
        for item in state.get("media", []):
            if item.get("id") == created_id:
                return item
    raise RuntimeError(f"Concat did not report imported media: {path}")


def project_folder(output: Path, requested: Path | None) -> Path:
    if requested:
        destination = requested.expanduser().resolve()
        if destination.exists():
            raise RuntimeError(f"Concat project folder already exists: {destination}")
        return destination
    base = output.parent / f"{output.stem}_concat_project"
    if not base.exists():
        return base
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    candidate = output.parent / f"{output.stem}_concat_project_{stamp}"
    suffix = 2
    while candidate.exists():
        candidate = output.parent / f"{output.stem}_concat_project_{stamp}_{suffix}"
        suffix += 1
    return candidate


def concat_roots(paths: list[Path]) -> str:
    roots: list[str] = []
    for existing in os.environ.get("CONCAT_MCP_ROOTS", "").split(os.pathsep):
        if existing:
            roots.append(str(Path(existing).expanduser().resolve()))
    for path in paths:
        roots.append(str(path.expanduser().resolve()))
    return os.pathsep.join(dict.fromkeys(roots))


def assemble(args: argparse.Namespace) -> None:
    clips = discover_clips(args)
    narration = args.narration.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not narration.is_file():
        raise RuntimeError(f"Narration audio does not exist or is not a file: {narration}")
    if narration.suffix.casefold() in VIDEO_SUFFIXES:
        raise RuntimeError("--narration must be an audio file, not a video")
    if output.suffix.casefold() != ".mp4":
        raise RuntimeError("Output must use the .mp4 extension")
    if output in clips or output == narration:
        raise RuntimeError("Output path must not overwrite a source clip or narration")
    if output.exists() and not args.overwrite:
        raise RuntimeError(f"Output already exists: {output} (use --overwrite to replace it)")
    if output.exists() and not output.is_file():
        raise RuntimeError(f"Output path is not a file: {output}")

    output.parent.mkdir(parents=True, exist_ok=True)
    project = project_folder(output, args.project_dir)
    project.parent.mkdir(parents=True, exist_ok=True)
    binary = shutil.which(args.concat_binary)
    if binary is None:
        raise RuntimeError("Concat was not found. Install it with scripts/install_concat.sh")

    env = os.environ.copy()
    env["CONCAT_MCP_ROOTS"] = concat_roots(
        [clip.parent for clip in clips] + [narration.parent, project.parent, output.parent]
    )
    print(f"Starting Concat from {binary} in headless MCP mode")
    with ConcatMcp(binary, env) as concat:
        version = concat.tool("concat_version", {})
        print(f"Using Concat {version.get('concat', version.get('version', 'unknown'))}")
        state = concat.tool("project_create", {
            "location": str(project.parent),
            "name": project.name,
            "video": {"width": args.width, "height": args.height,
                      "rateNum": args.fps, "rateDen": 1},
        })
        timeline = state.get("timeline", {})
        tracks = timeline.get("tracks", [])
        if not tracks:
            raise RuntimeError("New Concat project has no timeline lane")
        video_track = tracks[-1].get("id")
        if not video_track:
            raise RuntimeError("Could not identify Concat's empty video lane")

        clip_media: list[dict[str, Any]] = []
        for index, clip in enumerate(clips, start=1):
            state = concat.tool("media_import", {"path": str(project), "file": str(clip)})
            item = media_for_path(state, clip)
            if item.get("kind") != "video":
                raise RuntimeError(f"Concat did not recognize this as a video: {clip}")
            duration = float(item.get("duration", 0.0))
            if duration <= 0:
                raise RuntimeError(f"Concat could not determine the clip duration: {clip}")
            if duration > args.max_clip_seconds + args.duration_tolerance:
                raise RuntimeError(
                    f"Clip exceeds the {args.max_clip_seconds:g}s limit plus tolerance: "
                    f"{clip} ({duration:.2f}s)"
                )
            clip_media.append(item)
            print(f"Imported clip {index}/{len(clips)}: {clip.name} ({duration:.2f}s)")

        state = concat.tool("media_import", {"path": str(project), "file": str(narration)})
        voice = media_for_path(state, narration)
        if voice.get("kind") != "audio" or not voice.get("hasAudio", True):
            raise RuntimeError(f"Concat did not recognize this as narration audio: {narration}")
        voice_duration = float(voice.get("duration", 0.0))
        video_duration = sum(float(item["duration"]) for item in clip_media)
        if voice_duration <= 0:
            raise RuntimeError("Concat could not determine the narration duration")
        if voice_duration > video_duration + 0.25:
            raise RuntimeError(
                f"Narration is longer than the video sequence ({voice_duration:.2f}s vs "
                f"{video_duration:.2f}s). Shorten the narration or add footage so it does not "
                "continue over a blank frame."
            )
        print(f"Imported Muse narration: {narration.name} ({voice_duration:.2f}s)")

        state = concat.tool("clips_add_sequence", {
            "path": str(project),
            "mediaIds": [item["id"] for item in clip_media],
            "start": 0,
            "trackId": video_track,
        })
        added = sorted((clip for clip in state.get("timeline", {}).get("clips", [])
                        if clip.get("media") in {item["id"] for item in clip_media}),
                       key=lambda clip: clip.get("start", 0))
        if [clip.get("media") for clip in added] != [item["id"] for item in clip_media]:
            raise RuntimeError("Concat did not place every video clip in the requested order")

        narration_lane = concat.tool("track_add", {"path": str(project), "bottom": True})
        narration_track = narration_lane.get("createdId")
        if not narration_track:
            raise RuntimeError("Concat did not return an audio lane for the narration")
        state = concat.tool("clip_add", {
            "path": str(project), "mediaId": voice["id"],
            "trackId": narration_track, "start": 0, "ripple": False,
        })
        audio_clip = next((clip for clip in state.get("timeline", {}).get("clips", [])
                           if clip.get("media") == voice["id"]), None)
        if not audio_clip or float(audio_clip.get("start", -1)) != 0:
            raise RuntimeError("Concat did not place narration at the start of the timeline")

        concat.tool("project_save", {"path": str(project)})
        if output.exists() and args.overwrite:
            output.unlink()
        started = concat.tool("export_start", {
            "path": str(project), "output": str(output),
            "width": args.width, "height": args.height,
            "rateNum": args.fps, "rateDen": 1,
            "codec": "h264", "crf": args.crf,
        })
        job = started.get("job")
        if not job:
            raise RuntimeError(f"Concat did not start an export job: {started}")
        print("Exporting final video with Concat…")
        while True:
            result = concat.tool("export_wait", {
                "job": job, "timeoutSeconds": 600,
            }, timeout=630)
            if result.get("state") != "running":
                break
        if result.get("state") != "done":
            raise RuntimeError(f"Concat export did not complete: {result.get('error', result)}")
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError("Concat reported success but the output MP4 is missing or empty")

        probe = concat.tool("media_probe", {"path": str(output)})
        video = probe.get("video") or {}
        audio = probe.get("audio") or (probe.get("audioTracks") or [None])[0]
        if probe.get("kind") != "video" or not video:
            raise RuntimeError("Final export is missing a readable video stream")
        if not audio:
            raise RuntimeError("Final export is missing the narration audio stream")
        if video.get("width") != args.width or video.get("height") != args.height:
            raise RuntimeError(
                f"Final dimensions are {video.get('width')}x{video.get('height')}, expected "
                f"{args.width}x{args.height}"
            )
        final_duration = float(probe.get("duration", 0.0))
        if final_duration < video_duration - max(0.25, 1 / args.fps):
            raise RuntimeError("Final export is shorter than the assembled video sequence")

    print(f"Final video: {output} ({final_duration:.2f}s, {args.width}x{args.height} at {args.fps} fps)")
    print(f"Saved Concat project: {project}")


def main() -> int:
    args = decode_args()
    try:
        assemble(args)
    except (RuntimeError, OSError, subprocess.SubprocessError, TimeoutError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
