"""
stubs.py
Stub replacements for DocumentScanner and DocumentRepository, used to test
DocumentManager in isolation under the Top-Down (with stubs) integration
testing strategy. Each stub is hard-coded to return canned results and
records how it was called, so the test can verify DocumentManager's own
control flow without relying on the real collaborator modules.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from document import Document
from scanner import ScanError


class StubDocumentScanner:
    """
    Stand-in for DocumentScanner. Behavior is pre-programmed per call
    via `next_result` (either a Document or an Exception instance).
    """

    def __init__(self):
        self.calls = []
        self.next_result = None

    def scan_document(self, file_name, file_size_kb, file_type):
        self.calls.append(("scan_document", file_name, file_size_kb, file_type))
        if isinstance(self.next_result, Exception):
            raise self.next_result
        return self.next_result

    def extract_metadata(self, document):
        self.calls.append(("extract_metadata", document.doc_id))
        return document  # stub: no-op, returns the same document unchanged


class StubDocumentRepository:
    """
    Stand-in for DocumentRepository. `next_add_result` controls what
    add_document() returns (True/False), simulating a duplicate or a
    successful insert without touching real storage logic.
    """

    def __init__(self):
        self.calls = []
        self.next_add_result = True
        self.documents = []  # kept for generate_report()-style checks

    def add_document(self, document):
        self.calls.append(("add_document", document.doc_id))
        return self.next_add_result

    def count_by_type(self):
        self.calls.append(("count_by_type",))
        return {}
