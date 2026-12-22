"""Write extracted invoice rows to Google Sheets.

Setup:
1. Put credentials.json (service account key) next to this file. Never commit it.
2. Share the sheet with the client_email from credentials.json as Editor.
3. Set the sheet id:  export INVOICE_SHEET_ID="the-long-id-from-the-url"
4. pip3 install gspread google-auth
5. python3 sheets.py invoice1.pdf invoice2.pdf
"""
import os
import sys

from extract import extract

HEADERS = ["supplier", "date", "invoice_number", "total_incl_vat",
           "vat", "total_excl_vat", "file", "status"]


def open_sheet():
    import gspread
    sheet_id = os.environ.get("INVOICE_SHEET_ID")
    if not sheet_id:
        raise SystemExit("Set INVOICE_SHEET_ID first (the long id in the sheet URL).")
    client = gspread.service_account(filename="credentials.json")
    return client.open_by_key(sheet_id).sheet1


def to_row(result):
    total = result.get("total_incl_vat")
    vat = result.get("vat")
    excl = round(total - vat, 2) if total is not None and vat is not None else ""
    return [
        result.get("supplier") or "",
        result.get("date") or "",
        result.get("invoice_number") or "",
        total if total is not None else "",
        vat if vat is not None else "",
        excl,
        result.get("file") or "",
        result.get("status") or "",
    ]


def existing_keys(worksheet):
    """(supplier, invoice_number) pairs already in the sheet."""
    keys = set()
    for row in worksheet.get_all_records():
        keys.add((str(row.get("supplier", "")).strip(),
                  str(row.get("invoice_number", "")).strip()))
    return keys


def add_invoices(worksheet, results):
    keys = existing_keys(worksheet)
    added = 0
    for result in results:
        if result.get("status") == "needs_ocr":
            print(f"{result['file']}: needs OCR, not added")
            continue
        key = ((result.get("supplier") or "").strip(),
               str(result.get("invoice_number") or "").strip())
        if key[1] and key in keys:
            print(f"{result['file']}: duplicate of {key[0]} {key[1]}, skipped")
            continue
        worksheet.append_row(to_row(result), value_input_option="USER_ENTERED")
        keys.add(key)
        added += 1
        print(f"{result['file']}: added")
    return added


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 sheets.py invoice.pdf [more.pdf ...]")
    sheet = open_sheet()
    if sheet.row_values(1) != HEADERS:
        print("Warning: first row does not match the expected headers:", HEADERS)
    results = [extract(p) for p in sys.argv[1:]]
    print(f"Done. Added {add_invoices(sheet, results)} row(s).")
