#!/usr/bin/env python3
"""Assemble ordered local video clips into a normalized MP4 with optional crossfades."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(command, description):
    try:
        return subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Required executable not found: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        raise RuntimeError(f"{description} failed:\n{detail}") from exc


def probe(path):
    result = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                  "-of", "json", str(path)], f"Probing {path}")
    try:
        info = json.loads(result.stdout)
    except ValueError as exc:
        raise RuntimeError(f"Could not parse stream information for {path}") from exc
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None:
        raise RuntimeError(f"Input has no video stream: {path}")
    try:
        duration_value = video.get("duration")
        if duration_value in (None, "N/A"):
            duration_value = info.get("format", {}).get("duration")
        duration = float(duration_value)
    except (ValueError, KeyError, TypeError) as exc:
        raise RuntimeError(f"Could not determine video duration for {path}") from exc
    if duration <= 0:
        raise RuntimeError(f"Input has no positive video duration: {path}")
    return duration, any(s.get("codec_type") == "audio" for s in streams)


def positive_float(value):
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def nonnegative_float(value):
    number = float(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be zero or greater")
    return number


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="+", help="Ordered input video paths")
    parser.add_argument("--output", required=True, help="Destination MP4 path")
    parser.add_argument("--audio", help="Optional continuous full-length audio mix")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=positive_float, default=30)
    parser.add_argument("--target-duration", type=positive_float,
                        help="Optional final runtime in seconds; trims surplus footage")
    parser.add_argument("--max-clip-seconds", type=positive_float, default=10.0)
    parser.add_argument("--duration-tolerance", type=nonnegative_float, default=0.05,
                        help="Allowed probe-duration margin above the per-clip cap (seconds)")
    parser.add_argument("--transition", type=nonnegative_float, default=0.3,
                        help="Video/audio crossfade duration; use 0 for straight cuts")
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main():
    args = build_parser().parse_args()
    if args.width < 2 or args.height < 2 or args.width % 2 or args.height % 2:
        raise RuntimeError("Width and height must be positive even numbers for yuv420p output")
    if args.transition and len(args.clips) < 2:
        raise RuntimeError("A transition requires at least two clips")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("Both ffmpeg and ffprobe must be installed and on PATH")

    clips = [Path(p).expanduser().resolve() for p in args.clips]
    output = Path(args.output).expanduser().resolve()
    audio_mix = Path(args.audio).expanduser().resolve() if args.audio else None
    if len(set(clips)) != len(clips):
        raise RuntimeError("The same clip path was supplied more than once")
    for path in clips:
        if not path.is_file():
            raise RuntimeError(f"Clip does not exist or is not a file: {path}")
    if audio_mix and not audio_mix.is_file():
        raise RuntimeError(f"Audio mix does not exist or is not a file: {audio_mix}")
    if output in clips or output == audio_mix:
        raise RuntimeError("Output path must not overwrite an input")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and not args.overwrite:
        raise RuntimeError(f"Output already exists: {output} (use --overwrite to replace it)")

    metadata = [probe(p) for p in clips]
    durations = [d for d, _ in metadata]
    audio_flags = [a for _, a in metadata]
    for path, duration in zip(clips, durations):
        if duration > args.max_clip_seconds + args.duration_tolerance:
            raise RuntimeError(f"Clip exceeds {args.max_clip_seconds:g}s cap plus "
                               f"{args.duration_tolerance:g}s tolerance: {path} ({duration:.3f}s)")
    if args.transition and any(args.transition >= d for d in durations):
        raise RuntimeError("Transition duration must be shorter than every input clip")
    if audio_mix and not any(s.get("codec_type") == "audio" for s in
                             json.loads(run(["ffprobe", "-v", "error", "-show_streams",
                                             "-of", "json", str(audio_mix)],
                                            "Probing audio mix").stdout).get("streams", [])):
        raise RuntimeError(f"Audio mix has no audio stream: {audio_mix}")
    if not audio_mix and any(audio_flags) and not all(audio_flags):
        missing = [str(p) for p, has_audio in zip(clips, audio_flags) if not has_audio]
        raise RuntimeError("Either every clip must have audio or none may; missing audio in: "
                           + ", ".join(missing) + ". Supply --audio for one continuous mix.")

    available_total = sum(durations) - args.transition * (len(clips) - 1)
    if available_total <= 0:
        raise RuntimeError("Final duration is not positive")
    if args.target_duration is not None and args.target_duration > available_total:
        raise RuntimeError(f"Requested target duration {args.target_duration:.3f}s exceeds available "
                           f"stitched footage ({available_total:.3f}s)")
    total = min(args.target_duration, available_total) if args.target_duration else available_total
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
    for path in clips:
        command += ["-i", str(path)]
    audio_input_index = None
    if audio_mix:
        audio_input_index = len(clips)
        command += ["-i", str(audio_mix)]

    filters = []
    for i, duration in enumerate(durations):
        filters.append(f"[{i}:v:0]trim=duration={duration:.9f},setpts=PTS-STARTPTS,"
                       f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
                       f"crop={args.width}:{args.height},fps={args.fps:g},setsar=1,"
                       f"format=yuv420p[v{i}]")
    if len(clips) == 1:
        video_label = "v0"
    else:
        prev = "v0"
        elapsed = durations[0]
        for i in range(1, len(clips)):
            label = f"vx{i}"
            offset = elapsed - args.transition
            filters.append(f"[{prev}][v{i}]xfade=transition=fade:duration={args.transition:.9f}:"
                           f"offset={offset:.9f}[{label}]")
            prev = label
            elapsed += durations[i] - args.transition
        video_label = prev

    audio_label = None
    if audio_mix:
        filters.append(f"[{audio_input_index}:a:0]aresample=48000,apad,atrim=duration={total:.9f},"
                       "asetpts=PTS-STARTPTS[aout]")
        audio_label = "aout"
    elif all(audio_flags):
        for i, duration in enumerate(durations):
            filters.append(f"[{i}:a:0]aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:"
                           f"channel_layouts=stereo,apad,atrim=duration={duration:.9f},"
                           f"asetpts=PTS-STARTPTS[a{i}]")
        if len(clips) == 1:
            audio_label = "a0"
        elif args.transition == 0:
            joined = "".join(f"[a{i}]" for i in range(len(clips)))
            filters.append(f"{joined}concat=n={len(clips)}:v=0:a=1[aout]")
            audio_label = "aout"
        else:
            prev = "a0"
            for i in range(1, len(clips)):
                label = f"ax{i}"
                filters.append(f"[{prev}][a{i}]acrossfade=d={args.transition:.9f}:c1=tri:c2=tri[{label}]")
                prev = label
            filters.append(f"[{prev}]apad,atrim=duration={total:.9f},asetpts=PTS-STARTPTS[aout]")
            audio_label = "aout"

    command += ["-filter_complex", ";".join(filters), "-map", f"[{video_label}]"]
    if audio_label:
        command += ["-map", f"[{audio_label}]"]
    command += ["-t", f"{total:.9f}", "-c:v", "libx264", "-preset", "medium",
                "-crf", "18", "-pix_fmt", "yuv420p"]
    if audio_label:
        command += ["-c:a", "aac", "-b:a", "192k"]
    command += ["-movflags", "+faststart"]
    command += ["-y" if args.overwrite else "-n", str(output)]
    run(command, "Stitching clips")
    print(f"Created {output} ({total:.2f}s, {args.width}x{args.height} at {args.fps:g} fps)")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)
