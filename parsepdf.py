#!/usr/bin/env python3
"""
PDF to Text parser - mimics ATS (Applicant Tracking System) text extraction.
Uses three different PDF parsing libraries for comparison.
"""

import sys
from pathlib import Path

# pdfminer.six
from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams

# PyMuPDF
import fitz

# pdfplumber
import pdfplumber


def get_output_path(input_path: str, library: str) -> str:
    """Generate output path with library name."""
    p = Path(input_path)
    return str(p.with_suffix(f'.{library}.txt'))


def parse_with_pdfminer(pdf_path: str) -> str:
    """Extract text using pdfminer.six."""
    laparams = LAParams(
        line_margin=0.5,
        word_margin=0.1,
        char_margin=2.0,
        boxes_flow=0.5,
        detect_vertical=False
    )
    return extract_text(pdf_path, laparams=laparams)


def parse_with_pymupdf(pdf_path: str) -> str:
    """Extract text using PyMuPDF (fitz)."""
    doc = fitz.open(pdf_path)
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    return ''.join(text_parts)


def parse_with_pdfplumber(pdf_path: str) -> str:
    """Extract text using pdfplumber."""
    text_parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return '\n'.join(text_parts)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print("Usage: python parsepdf.py <pdf_file>")
        print("Output: Creates three files:")
        print("  <filename>.pdfminer.txt")
        print("  <filename>.pymupdf.txt")
        print("  <filename>.pdfplumber.txt")
        sys.exit(0 if len(sys.argv) >= 2 else 1)

    pdf_path = sys.argv[1]

    if not Path(pdf_path).exists():
        print(f"Error: File not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    parsers = [
        ('pdfminer', parse_with_pdfminer),
        ('pymupdf', parse_with_pymupdf),
        ('pdfplumber', parse_with_pdfplumber),
    ]

    for name, parser_func in parsers:
        try:
            text = parser_func(pdf_path)
            output_path = get_output_path(pdf_path, name)
            Path(output_path).write_text(text, encoding='utf-8')
            print(f"Output written to: {output_path}")
        except Exception as e:
            print(f"Error with {name}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
