"""Build the corrected transcript, speakers.json and scenes.json from
scenes/transcript.json (Whisper output), then verify the scene timeline.

Usage: python3 scripts/build_scenes.py
"""

import json
from pathlib import Path

SCENES = Path(__file__).resolve().parent.parent / "scenes"
DURATION = 180.689  # audio length in seconds (ffprobe: 180.688917)

# --- 1. Corrections ---------------------------------------------------------
# (segment id, old words, new word). Timing of the new word spans the old ones.
WORD_FIXES = [
    (3, ["and", "free!"], ["in", "fee!"]),  # confirmed by a second pass
    (6, ["Dad's"], ["DAAD's"]),  # German Academic Exchange Service
    (20, ["uni,", "assist,"], ["uni-assist,"]),  # application portal
]
UNCLEAR = {17, 18, 19, 34, 38}  # lyrics not reliably heard: confirm with the artist


def apply_fixes(t):
    segs = {s["id"]: s for s in t["segments"]}
    for sid, old, new in WORD_FIXES:
        words = segs[sid]["words"]
        texts = [w["word"] for w in words]
        for i in range(len(texts) - len(old) + 1):
            if texts[i : i + len(old)] == old:
                span = words[i : i + len(old)]
                if len(new) == len(old):
                    for w, n in zip(span, new):
                        w["word"] = n
                else:  # merge into one word covering the whole span
                    merged = {
                        "word": new[0],
                        "start": span[0]["start"],
                        "end": span[-1]["end"],
                        "probability": min(w["probability"] for w in span),
                    }
                    words[i : i + len(old)] = [merged]
                break
        else:
            raise SystemExit(f"fix not found in segment {sid}: {old}")
        segs[sid]["corrected"] = True
    for s in t["segments"]:
        s["text"] = " ".join(w["word"] for w in s["words"])
        s["unclear"] = s["id"] in UNCLEAR
    t["note"] = (
        "Corrected Whisper transcript. Segments marked unclear were not reliably "
        "heard and should be checked against the real lyrics."
    )
    return t


# --- 2. Scene plan ------------------------------------------------------------
# Each scene starts at the first word of segment `from_seg` (scene 1 starts at 0).
# The instrumental break (113.28-129.62 s, 16.3 s, no words) is longer than the
# 15 s maximum, so it is split on the musical bar at 121.62 s: the one boundary
# that cannot sit on a word.
PLAN = [
    # from_seg, setting, characters, card (title, line), expression, camera
    (1, "Canal-side street, morning", ["Lead"], ("Your grand design", "Study in Germany: the plan"), "happy", "push-in"),
    (3, "Canal-side street, morning", ["Lead", "Friend"], ("Public universities", "Tuition-free or low fees*"), "happy", "breathing"),
    (5, "Friend's bedroom desk with laptop", ["Lead", "Friend"], ("Step 1: Find a course", "Search the DAAD database"), "thinking", "push-in"),
    (7, "Language school classroom", ["Lead", "Friend"], ("Step 2: Language proof", "German or English"), "neutral", "pan"),
    (9, "Desk with document folders", ["Lead", "Friend"], ("Step 3: Documents", "Transcripts, CV, certificates"), "thinking", "breathing"),
    (11, "Desk with document folders", ["Lead", "Friend"], ("Step by step", "Your dream, one task at a time"), "happy", "punch"),
    (13, "University courtyard, sunny", ["Lead", "Friend", "Crowd"], ("Study in Germany", "The smart way to go"), "happy", "pan"),
    (15, "University courtyard, sunny", ["Lead", "Friend", "Crowd"], ("Free education", "A chance to shine"), "happy", "push-in"),
    (17, "University courtyard, golden hour", ["Lead", "Friend", "Crowd"], ("Study in Germany", "Your future starts here"), "happy", "breathing"),
    (19, "University courtyard, golden hour", ["Lead", "Friend"], ("Public universities", "Where futures grow"), "happy", "punch"),
    (20, "Laptop screen close-up beside Friend", ["Lead", "Friend"], ("Step 4: Apply", "uni-assist or directly"), "thinking", "push-in"),
    (22, "Bank counter", ["Lead", "Friend", "Elder"], ("Step 5: Blocked account", "Proof of finances"), "neutral", "pan"),
    (24, "Visa office counter", ["Lead", "Friend", "Elder"], ("Step 6: Student visa", "The final golden key"), "happy", "push-in"),
    (26, "Historic old-town square", ["Lead", "Friend"], ("Your new home", "Walk, learn, explore"), "happy", "pan"),
    (None, "Montage: train through countryside", ["Friend"], ("", ""), "happy", "pan"),
    (None, "Montage: airport arrivals hall", ["Friend", "Lead"], ("", ""), "happy", "breathing"),
    (28, "Night market with lantern strings", ["Lead", "Friend", "Crowd"], ("Study in Germany", "The smart way to go"), "happy", "pan"),
    (30, "Night market with lantern strings", ["Lead", "Friend", "Crowd"], ("Free education", "A chance to shine"), "happy", "punch"),
    (32, "Night market with lantern strings", ["Lead", "Friend", "Crowd"], ("Study in Germany", "Your future starts here"), "happy", "breathing"),
    (34, "Rooftop at dusk, checklist board", ["Lead", "Friend"], ("The whole process", "Course · Language · Apply · Money · Visa"), "thinking", "pan"),
    (36, "Rooftop at dusk", ["Lead", "Friend"], ("Germany is calling", "Good luck!"), "happy", "push-in"),
    (38, "Airport arrivals hall, waving", ["Lead", "Friend", "Crowd"], ("See you in Germany!", ""), "happy", "punch"),
]
BREAK_SPLIT = 121.62  # 8 s (two bars) before the vocals return at 129.62


def build_scenes(t):
    segs = {s["id"]: s for s in t["segments"]}
    words = [w for s in t["segments"] for w in s["words"]]
    starts = []
    for i, (sid, *_rest) in enumerate(PLAN):
        if i == 0:
            starts.append(0.0)
        elif sid is None:
            starts.append(None)  # montage: filled in below
        else:
            starts.append(segs[sid]["words"][0]["start"])
    # montage: starts at the last sung word before the break, split on the bar
    starts[14] = max(w["end"] for w in words if w["end"] < BREAK_SPLIT)
    starts[15] = BREAK_SPLIT

    scenes = []
    for i, (sid, setting, chars, card, expr, cam) in enumerate(PLAN):
        start = starts[i]
        end = starts[i + 1] if i + 1 < len(PLAN) else DURATION
        spoken = [w for w in words if w["start"] >= start - 1e-6 and w["end"] <= end + 1e-6]
        seg_ids = sorted({s["id"] for s in t["segments"] for w in s["words"] if w in spoken})
        scenes.append(
            {
                "id": i + 1,
                "start": round(start, 3),
                "end": round(end, 3),
                "duration": round(end - start, 3),
                "spoken_text": " ".join(w["word"] for w in spoken),
                "speaker": "Narrator" if spoken else None,
                "unclear_lyrics": any(s in UNCLEAR for s in seg_ids),
                "setting": setting,
                "characters": chars,
                "card": {"title": card[0], "line": card[1]} if card[0] else None,
                "expression": expr,
                "camera": cam,
            }
        )
    return scenes, words


def verify(scenes, words):
    problems = []
    edges = {round(w["start"], 3) for w in words} | {round(w["end"], 3) for w in words}
    if scenes[0]["start"] != 0:
        problems.append("first scene does not start at 0")
    if abs(scenes[-1]["end"] - DURATION) > 1e-6:
        problems.append("last scene does not end at the audio end")
    for a, b in zip(scenes, scenes[1:]):
        if a["end"] != b["start"]:
            problems.append(f"gap/overlap between {a['id']} and {b['id']}")
    for s in scenes:
        if not 6 <= s["duration"] <= 15:
            problems.append(f"scene {s['id']} is {s['duration']} s")
        for edge in (s["start"], s["end"]):
            if edge not in edges and edge not in (0, DURATION, BREAK_SPLIT):
                problems.append(f"scene {s['id']} edge {edge} is not a word boundary")
    total = round(sum(s["duration"] for s in scenes), 3)
    spoken_count = sum(len(s["spoken_text"].split()) for s in scenes if s["spoken_text"])
    return problems, total, spoken_count


def main():
    t = json.loads((SCENES / "transcript.json").read_text())
    t = apply_fixes(t)
    (SCENES / "transcript.corrected.json").write_text(json.dumps(t, indent=2, ensure_ascii=False) + "\n")

    speakers = {
        "source": t["source"],
        "method": "Single sung vocal throughout; no second voice or dialogue exchange "
        "heard in the transcript. Not checked by automatic speaker diarization.",
        "speakers": [
            {
                "id": "Narrator",
                "description": "Lead vocalist (the only voice)",
                "lines": [
                    {
                        "segment": s["id"],
                        "start": s["words"][0]["start"],
                        "end": s["words"][-1]["end"],
                        "text": s["text"],
                        "unclear": s["unclear"],
                    }
                    for s in t["segments"]
                ],
            }
        ],
        "non_vocal": [
            {"start": 0.0, "end": t["segments"][0]["words"][0]["start"], "label": "intro"},
            {"start": 113.28, "end": 129.62, "label": "instrumental break"},
            {"start": t["segments"][-1]["words"][-1]["end"], "end": DURATION, "label": "outro"},
        ],
    }
    (SCENES / "speakers.json").write_text(json.dumps(speakers, indent=2, ensure_ascii=False) + "\n")

    scenes, words = build_scenes(t)
    problems, total, spoken_count = verify(scenes, words)
    out = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "audio": "Your_Grand_Design.mp3",
        "duration": DURATION,
        "scenes": scenes,
    }
    (SCENES / "scenes.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")

    print(f"scenes: {len(scenes)}  total: {total} s  audio: {DURATION} s")
    print(f"words placed: {spoken_count} of {len(words)}")
    print("problems:", problems or "none")


if __name__ == "__main__":
    main()
