"""
resume_parser.py
-----------------
This file is responsible for reading a PDF resume and extracting
plain text from it using PyMuPDF.
"""

import pymupdf  # PyMuPDF (the 'fitz' name is now deprecated)


class ResumeParsingError(Exception):
    """Raised when we cannot read/extract text from the uploaded PDF."""
    pass


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Takes a Streamlit uploaded file object and returns the extracted text.
    """
    if uploaded_file is None:
        raise ResumeParsingError("No file was uploaded.")

    try:
        pdf_bytes = uploaded_file.read()

        if len(pdf_bytes) == 0:
            raise ResumeParsingError("The uploaded file is empty.")

        pdf_document = pymupdf.open(stream=pdf_bytes, filetype="pdf")

    except ResumeParsingError:
        raise
    except Exception:
        raise ResumeParsingError(
            "Could not open the file. Please make sure it is a valid PDF."
        )

    extracted_text = ""

    try:
        for page in pdf_document:
            extracted_text += page.get_text()
    except Exception:
        raise ResumeParsingError("Something went wrong while reading the PDF pages.")
    finally:
        pdf_document.close()

    extracted_text = extracted_text.strip()

    if len(extracted_text) == 0:
        raise ResumeParsingError(
            "No readable text was found in this PDF. "
            "It might be a scanned image instead of a text-based PDF."
        )

    MAX_CHARACTERS = 15000
    if len(extracted_text) > MAX_CHARACTERS:
        extracted_text = extracted_text[:MAX_CHARACTERS]

    return extracted_text