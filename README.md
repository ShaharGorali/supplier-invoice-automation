# Supplier invoice automation

A small tool that reads supplier invoices (PDF) and extracts the fields a small business needs at month end: supplier, date, invoice number, total including VAT, and VAT amount. Results are ready to drop into a spreadsheet, with a human approval step before anything is saved.

## Why
In my business, supplier invoices arrive by email as PDF, sometimes as a WhatsApp photo, sometimes as paper. Handling each one manually, saving it, typing supplier and amount into a file, took about 5 minutes per invoice. At month end I need total payment per supplier and total VAT for the accountant.

## How it works
1. Upload an invoice PDF or photo.
2. Extract fields. PDFs with a text layer are parsed directly. Scanned invoices go to OCR or a vision model.
3. Approve or correct the extracted fields next to the invoice.
4. Save the file organized by supplier and month, and add one row to the spreadsheet.
5. Month-end view: total per supplier, total VAT, export for the accountant.

## Status
Prototype extraction works on real invoice formats, including Hebrew RTL PDFs with bidi control characters, deposit lines, and invoices where the text layer is partially garbled. Scanned invoices are detected and routed to OCR.

## Stack
Python, FastAPI (planned), Google Sheets and Drive APIs (planned), LLM vision for scanned invoices (planned).

## Privacy
No real supplier names, prices or invoice files in this repo. Sample data is fake. API keys live in environment variables only.
