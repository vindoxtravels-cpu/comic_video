"""Transcribe an audio file with faster-whisper and word-level timestamps.

Usage:
  bridge/.venv/bin/python scripts/transcribe.py <audio> [out_dir] [model]

Writes <out_dir>/transcript.json and <out_dir>/transcript.srt.
The audio file is only read, never changed.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main() -> None:
    audio = Path(sys.argv[1])
    out_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "scenes")
    model_name = sys.argv[3] if len(sys.argv) > 3 else "large-v3-turbo"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Decode with ffmpeg (16 kHz mono float) instead of PyAV, which can be a
    # version faster-whisper does not support.
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    samples = np.frombuffer(pcm, dtype=np.float32)

    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        samples,
        language="en",
        word_timestamps=True,
        vad_filter=False,  # VAD tends to drop sung vocals over music
        beam_size=5,
        condition_on_previous_text=False,  # avoids repeated-line loops in songs
    )

    result = {
        "source": audio.name,
        "model": model_name,
        "language": info.language,
        "duration": round(info.duration, 3),
        "segments": [],
    }
    for i, seg in enumerate(segments, 1):
        result["segments"].append(
            {
                "id": i,
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": [
                    {
                        "word": w.word.strip(),
                        "start": round(w.start, 3),
                        "end": round(w.end, 3),
                        "probability": round(w.probability, 3),
                    }
                    for w in (seg.words or [])
                ],
            }
        )
        print(f"[{seg.start:7.2f} → {seg.end:7.2f}] {seg.text.strip()}", flush=True)

    (out_dir / "transcript.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    srt = []
    for seg in result["segments"]:
        srt.append(
            f"{seg['id']}\n{srt_time(seg['start'])} --> {srt_time(seg['end'])}\n{seg['text']}\n"
        )
    (out_dir / "transcript.srt").write_text("\n".join(srt), encoding="utf-8")


if __name__ == "__main__":
    main()
