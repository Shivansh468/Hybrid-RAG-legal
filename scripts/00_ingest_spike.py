"""Spike: extract every PDF in data/raw_pdfs, print a per-file summary.
Run from repo root:  python scripts/00_ingest_spike.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common.config import load_config, ROOT
from src.ingestion.pdf_extractor import extract_pdf, save_extraction

cfg = load_config()
ing = cfg["ingestion"]
raw = ROOT / cfg["paths"]["raw_pdfs"]
out = ROOT / cfg["paths"]["extracted"]
pdfs = sorted(raw.glob("*.pdf"))
if not pdfs:
    sys.exit(f"No PDFs found in {raw}")

for p in pdfs:
    r = extract_pdf(p, ing["min_chars_per_page"], ing["ocr_lang"], ing["ocr_dpi"])
    save_extraction(r, out)
    n_ocr = sum(1 for x in r["pages"] if x["method"] == "ocr")
    n_fail = sum(1 for x in r["pages"] if x["method"].startswith("ocr_failed"))
    confs = [x["ocr_conf"] for x in r["pages"] if x["ocr_conf"] is not None]
    avg = f"{sum(confs)/len(confs):.1f}" if confs else "-"
    print(f"{p.name}: pages={r['n_pages']} text_layer={r['n_pages']-n_ocr-n_fail} "
          f"ocr={n_ocr} ocr_failed={n_fail} mean_ocr_conf={avg}")
print(f"\nOutputs in {out}. Open the .txt files and paste a few pages back.")
