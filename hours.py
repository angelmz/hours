#!/usr/bin/env python3
"""hours - Record audio and transcribe with Whisper."""

import argparse
import os
import shutil
import signal
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Directories
BASE_DIR = Path(__file__).resolve().parent
RECORDINGS_DIR = BASE_DIR / "recordings"
TRANSCRIPTS_DIR = BASE_DIR / "transcripts"

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
BITS = 16

# Whisper settings
MODEL_SIZE = "large-v3"
COMPUTE_TYPE = "int8"
DEVICE = "cpu"


def ensure_dirs():
    RECORDINGS_DIR.mkdir(exist_ok=True)
    TRANSCRIPTS_DIR.mkdir(exist_ok=True)


def check_sox():
    if not shutil.which("rec"):
        print("Error: sox is not installed.", file=sys.stderr)
        print("Install it with: brew install sox", file=sys.stderr)
        sys.exit(1)


def check_faster_whisper():
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        print("Error: faster-whisper is not installed.", file=sys.stderr)
        print("Install it with: pip install -r requirements.txt", file=sys.stderr)
        sys.exit(1)


def format_duration(seconds):
    h = int(seconds) // 3600
    m = (int(seconds) % 3600) // 60
    s = int(seconds) % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def format_timestamp(seconds):
    h = int(seconds) // 3600
    m = (int(seconds) % 3600) // 60
    s = int(seconds) % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def record():
    """Record from microphone to FLAC file."""
    check_sox()
    ensure_dirs()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_file = RECORDINGS_DIR / f"{timestamp}.flac"

    cmd = [
        "rec",
        "-r", str(SAMPLE_RATE),
        "-b", str(BITS),
        "-c", str(CHANNELS),
        str(output_file),
    ]

    print(f"Recording to {output_file.name}")
    print("Press Ctrl+C to stop...")
    print()

    proc = subprocess.Popen(cmd)

    def handle_signal(signum, frame):
        proc.send_signal(signal.SIGTERM)

    signal.signal(signal.SIGINT, handle_signal)

    proc.wait()

    if output_file.exists() and output_file.stat().st_size > 0:
        print()
        print(f"Saved: {output_file}")
        return output_file
    else:
        print("Error: Recording failed - no audio file produced.", file=sys.stderr)
        sys.exit(1)


def transcribe(audio_path):
    """Transcribe an audio file to text."""
    check_faster_whisper()
    ensure_dirs()

    from faster_whisper import WhisperModel

    audio_path = Path(audio_path).resolve()
    if not audio_path.exists():
        print(f"Error: File not found: {audio_path}", file=sys.stderr)
        sys.exit(1)

    stem = audio_path.stem
    transcript_file = TRANSCRIPTS_DIR / f"{stem}.txt"

    print(f"Loading model: {MODEL_SIZE} ({COMPUTE_TYPE})")
    model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)

    print(f"Transcribing: {audio_path.name}")
    print()

    segments, info = model.transcribe(
        str(audio_path),
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500),
    )

    duration = format_duration(info.duration)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    header = (
        f"Transcription of: {audio_path.name}\n"
        f"Date: {now}\n"
        f"Duration: {duration}\n"
        f"Model: {MODEL_SIZE}\n"
        f"{'─' * 60}\n\n"
    )

    segment_count = 0

    with open(transcript_file, "w") as f:
        f.write(header)
        f.flush()

        for segment in segments:
            ts = format_timestamp(segment.start)
            line = f"[{ts}] {segment.text.strip()}\n"

            f.write(line)
            f.flush()

            print(f"[{ts}] {segment.text.strip()}")
            segment_count += 1

        footer = f"\n{'─' * 60}\nSegments: {segment_count}\n"
        f.write(footer)

    print()
    print(f"Saved: {transcript_file}")
    print(f"Segments: {segment_count}")

    return transcript_file


def main():
    parser = argparse.ArgumentParser(
        prog="hours",
        description="Record audio and transcribe with Whisper.",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("record", help="Record from microphone")

    tp = subparsers.add_parser("transcribe", help="Transcribe an audio file")
    tp.add_argument("file", help="Path to audio file")

    subparsers.add_parser(
        "record-and-transcribe",
        help="Record, then transcribe",
    )

    args = parser.parse_args()

    if args.command == "record":
        record()
    elif args.command == "transcribe":
        transcribe(args.file)
    elif args.command == "record-and-transcribe":
        audio_file = record()
        transcribe(audio_file)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
