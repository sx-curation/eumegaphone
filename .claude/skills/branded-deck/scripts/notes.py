"""Write speaker notes into a packed .pptx (creates notes pages as needed).

Usage:
    python notes.py deck.pptx notes.json          # edits in place

notes.json: {"1": "Welcome and purpose of the session...", "4": "Walk through each number..."}
Keys are 1-based slide positions; values are plain text (use \\n for new paragraphs).
"""
import json
import sys

from pptx import Presentation


def main() -> None:
    deck, notes_file = sys.argv[1], sys.argv[2]
    prs = Presentation(deck)
    notes = json.load(open(notes_file, encoding="utf-8"))
    for pos, text in notes.items():
        prs.slides[int(pos) - 1].notes_slide.notes_text_frame.text = text
    prs.save(deck)
    print(f"Wrote notes for {len(notes)} slide(s) -> {deck}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
