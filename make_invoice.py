#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "pypdf",
#     "typer",
# ]
# ///
"""Combines PDF files into a final Invoice.
"""

from typing import Annotated
import typer
import os
import re
from subprocess import run

from pypdf import PdfReader

BASE_DIR = os.path.expanduser('~/gdrive/Admin/Invoices/ToBill')

def get_invoice_number(pdf_path: str) -> int:
    """Returns the invoice number found in the text of the invoice PDF at 'pdf_path'.
    Raises a ValueError if no invoice number is found.
    """
    for page in PdfReader(pdf_path).pages:
        match = re.search(r'Invoice\s+Number:\s*(\d+)', page.extract_text())
        if match:
            return int(match.group(1))

    raise ValueError(f'No invoice number found in {pdf_path}')


def main(
        extra_pdfs: Annotated[
            str, 
            typer.Argument(help="Comma-separated list of additional PDF files to include in the invoice.")
            ] = "detail",
    ) -> None:
    """Creates an invoice PDF by combining the main PDF and any additional PDFs specified,
    saving the result in the base directory with a formatted invoice number. The invoice
    number is read from the main PDF.
    """

    invoice_number = get_invoice_number(f'{BASE_DIR}/main.pdf')

    file_list = 'main,' + extra_pdfs    
    file_list = file_list.split(',')
    file_list = ['"%s/%s.pdf"' % (BASE_DIR, f.strip()) for f in file_list]
    file_str = ' '.join(file_list)

    invoice_file = 'Inv_%.04d.pdf' % invoice_number
    result = run(['pdftk %s cat output %s/%s' % (file_str, BASE_DIR, invoice_file)], shell=True)
    if result.returncode != 0:
        print('Error: the final invoice was not created.')
        raise typer.Exit(code=1)

    print(f'Created final invoice: {invoice_file}')


if __name__ == "__main__":
    typer.run(main)
