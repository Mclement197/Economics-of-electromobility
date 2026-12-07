#!/usr/bin/env python3
"""Apply only the authorized Roadmap Phase2 follow-up to a frozen final deck.

Source8 → displayed14 → physical page16. Existing object IDs37/38 only.
Do not replay the historical full-deck build for this narrow revision.
"""
import argparse
from pathlib import Path
from pptx import Presentation
from presentation_alignment import align_roadmap_phase_two

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('source',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
prs=Presentation(args.source)
align_roadmap_phase_two(prs)
prs.save(args.output)
