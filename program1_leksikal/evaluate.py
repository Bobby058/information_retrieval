"""Evaluasi Program 1 (TF-IDF vs BM25).

  python program1_leksikal/evaluate.py --data data/database.sqlite --n 200
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ir_common.runner import base_parser, evaluate_program  # noqa: E402
from program1_leksikal.engine import LexicalEngine  # noqa: E402

ap = base_parser("Evaluasi Program 1: TF-IDF dan BM25")
ap.add_argument("--stemmer", default="none", choices=["none", "light", "sastrawi"])
a = ap.parse_args()
evaluate_program(a, lambda df, view: LexicalEngine(df, a.stemmer, view), "Program 1 (leksikal)", ROOT / "program1_leksikal" / "hasil")
