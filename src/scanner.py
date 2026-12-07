"""
scanner.py
Module 2: DocumentScanner
Simulates a document scanner: validates incoming files and extracts metadata.
"""

from document import Document

ALLOWED_TYPES = ["pdf", "docx", "jpg", "png", "txt"]
MAX_SIZE_KB = 20000   # 20 MB
MIN_SIZE_KB = 1


class ScanError(Exception):
    """Raised when a document fails scanner validation."""
    pass


class DocumentScanner:
    """Simulates a hardware/software document scanner with validation logic."""

    def __init__(self):
        self.scan_count = 0

    def scan_document(self, file_name, file_size_kb, file_type):
        """
        Validates and 'scans' a document, producing a Document object.

        Decisions (used for white-box testing / MC-DC):
            C1: file_name is empty/None
            C2: file_type is empty/None
            C3: file_type not in ALLOWED_TYPES
            C4: file_size_kb < MIN_SIZE_KB
            C5: file_size_kb > MAX_SIZE_KB
        """
        if not file_name or not file_type:                      # Node B: guard clause
            raise ScanError("File name and type are required.")

        file_type = file_type.lower().strip()

        if file_type not in ALLOWED_TYPES:                       # Node D: type check
            raise ScanError(f"Unsupported file type: {file_type}")

        if file_size_kb < MIN_SIZE_KB or file_size_kb > MAX_SIZE_KB:   # Node F: size check
            raise ScanError(f"File size {file_size_kb}KB out of allowed range.")

        self.scan_count += 1
        doc_id = f"DOC-{self.scan_count:04d}"
        return Document(doc_id, file_name, file_type, file_size_kb)

    def extract_metadata(self, document):
        """
        Simulates metadata extraction and auto-tagging based on file type and size.
        Contains a loop over a keyword list (Loop coverage target).
        """
        keywords_by_type = {
            "pdf": ["report", "scanned"],
            "docx": ["editable", "text"],
            "jpg": ["image"],
            "png": ["image"],
            "txt": ["plain-text"],
        }
        keywords = keywords_by_type.get(document.file_type, [])

        for kw in keywords:                # loop: 0, 1, or many iterations depending on type
            document.add_tag(kw)

        if document.file_size_kb > 5000:
            document.add_tag("large-file")
        elif document.file_size_kb < 50:
            document.add_tag("small-file")

        return document
