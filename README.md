# hours

Record hours of conversation and transcribe locally with Whisper. No cloud, no time limits, no lost audio.

> ChatGPT's speech-to-text chokes on anything over ~10 minutes.
> This doesn't.

## How it works

```
you speak → sox records FLAC → faster-whisper transcribes → timestamped text
```

Audio is always preserved. Transcripts are flushed to disk segment-by-segment — if it crashes at minute 45 of a 2-hour recording, those 45 minutes are already saved.

## Quick start

```bash
brew install sox
git clone https://github.com/af/hours.git && cd hours
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Record (Ctrl+C to stop)
python hours.py record

# Transcribe an existing recording
python hours.py transcribe recordings/2026-02-12_14-30-05.flac

# Record and transcribe in one shot
python hours.py record-and-transcribe
```

## Output

Transcripts land in `transcripts/` with timestamps on every line:

```
Transcription of: 2026-02-12_14-30-05.flac
Date: 2026-02-12 14:55:32
Duration: 01:23:45
Model: large-v3
────────────────────────────────────────────────────────────

[00:00:03] So today we're going to talk about the new design.
[00:00:08] I think the main issue is the authentication flow.
...
[01:23:40] All right, that wraps up. Thanks everyone.

────────────────────────────────────────────────────────────
Segments: 847
```

## What's on disk

```
hours/
├── hours.py            # The whole tool
├── requirements.txt    # faster-whisper
├── recordings/         # FLAC audio backups (auto-created)
└── transcripts/        # Text output (auto-created)
```

## Specs

| | |
|---|---|
| **Recording** | `sox` / `rec` — 16 kHz, 16-bit, mono FLAC |
| **Model** | Whisper `large-v3` with int8 quantization |
| **Accuracy** | ~2.3% word error rate (English) |
| **Speed** | ~0.3–0.5x realtime (1 hr audio ≈ 20–30 min) |
| **RAM** | ~3.5–4.5 GB during transcription |
| **First run** | Downloads ~3 GB model to `~/.cache/huggingface/` |

## Resilience

| Scenario | What happens |
|---|---|
| Recording interrupted (Ctrl+C) | FLAC finalized cleanly, always playable |
| Transcription interrupted | Partial transcript already on disk |
| Transcription fails mid-way | Same — flushed per segment |
| Re-transcribe a file | Original audio is never modified or deleted |

## Requirements

- macOS (tested on Apple Silicon)
- Python 3.9+
- sox (`brew install sox`)
- ~3.5 GB disk for model + dependencies

## License

MIT
