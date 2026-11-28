"""Page-wise PDF text extraction with OCR fallback for pages without a text layer."""
import json
from pathlib import Path
import pdfplumber


def _ocr_page(page, lang: str, dpi: int):
    import pytesseract
    img = page.to_image(resolution=dpi).original
    data = pytesseract.image_to_data(img, lang=lang, output_type=pytesseract.Output.DICT)
    confs = [float(c) for c in data["conf"] if str(c) not in ("-1", "")
             and float(c) >= 0]
    text = pytesseract.image_to_string(img, lang=lang)
    return text, (sum(confs) / len(confs) if confs else None)


def extract_pdf(pdf_path: Path, min_chars: int, ocr_lang: str, ocr_dpi: int) -> dict:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            method, conf = "text_layer", None
            if len(text.strip()) < min_chars:
                try:
                    text, conf = _ocr_page(page, ocr_lang, ocr_dpi)
                    method = "ocr"
                except Exception as e:  # report, do not hide
                    method = f"ocr_failed: {e}"
            pages.append({"page": i, "method": method, "n_chars": len(text),
                          "ocr_conf": conf, "text": text})
    return {"source_file": pdf_path.name, "n_pages": len(pages), "pages": pages}


def save_extraction(result: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(result["source_file"]).stem
    (out_dir / f"{stem}.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / f"{stem}.txt").write_text(
        "\n\n".join(f"=== PAGE {p['page']} ({p['method']}) ===\n{p['text']}"
                    for p in result["pages"]), encoding="utf-8")
