"""Evaluasi Program 2 (dense retrieval + FAISS).

  python program2_dense/evaluate.py --data data/database.sqlite --n 200
  python program2_dense/evaluate.py --data data/database.sqlite --encoder hashing --limit 500   # uji tanpa model
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ir_common.runner import base_parser, evaluate_program  # noqa: E402
from program2_dense.engine import DenseEngine  # noqa: E402

ap = base_parser("Evaluasi Program 2: dense retrieval + FAISS")
ap.add_argument("--encoder", default="intfloat/multilingual-e5-small",
                help="model sentence-transformers, atau 'hashing' (penyulih uji, bukan semantik)")
ap.add_argument("--cache", default=str(ROOT / "program2_dense" / "index"))
a = ap.parse_args()
evaluate_program(a, lambda df, view: DenseEngine(df, a.encoder, view, a.cache), "Program 2 (dense + FAISS)", ROOT / "program2_dense" / "hasil")
