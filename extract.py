"""Extract supplier invoice fields from PDF text layer.
MVP prototype: works on PDFs with a text layer. Scanned invoices
need OCR or a vision model, handled in the next iteration.
"""
import re, subprocess, sys, json, pathlib

def pdf_text(path):
    out = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                         capture_output=True, text=True)
    return re.sub(r"[\u200e\u200f\u202a-\u202e]", "", out.stdout)

def find(patterns, text):
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1).strip()
    return None

def money(s):
    return float(s.replace(",", "")) if s else None

def extract(path):
    text = pdf_text(path)
    if len(text.strip()) < 50:
        return {"file": pathlib.Path(path).name, "status": "needs_ocr"}
    total = find([r"([\d,]+\.\d{2})\s*ש\"ח\s+סה\"כ מחיר",
                  r"סה\"כ כולל מע\"מ:?\s*₪?\s*([\d,]+\.\d{2})",
                  r"₪([\d,]+\.\d{2})\s+סה\"כ לתשלום"], text)
    vat = find([r"([\d,]+\.\d{2})\s+מע\"מ", r"מע\"מ\s*18%\s*₪?\s*([\d,]+\.\d{2})",
                r"₪\s*([\d,]+\.\d{2})\s+מע\"מ"], text)
    date = find([r"תאריך חשבונית:?\s*(\d{2}/\d{2}/\d{2,4})",
                 r"תארי[ך ]+:?\s*(\d{2}/\d{2}/\d{4})"], text)
    number = find([r"חשבונית מס\s*-\s*([A-Z0-9]+)",
                   r"ח\s*שבונית מס\s*(\d+)", r"חשבונית מס\s*(\d+)"], text)
    if not date:
        date = find([r"(\d{2}/\d{2}/\d{4})"], text)
    if not total:
        amounts = [float(a.replace(",", "")) for a in re.findall(r"([\d,]+\.\d{2})", text)]
        if amounts:
            total = str(max(amounts))
    return {"file": pathlib.Path(path).name, "status": "ok",
            "invoice_number": number, "date": date,
            "total_incl_vat": money(total), "vat": money(vat)}

if __name__ == "__main__":
    results = [extract(p) for p in sys.argv[1:]]
    print(json.dumps(results, ensure_ascii=False, indent=2))
