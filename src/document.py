"""
document.py
Module 1: Document
Represents a single scanned document and its metadata.
"""

from datetime import datetime


class Document:
    """Represents a single scanned document and its metadata."""

    def __init__(self, doc_id, file_name, file_type, file_size_kb, scan_date=None):
        self.doc_id = doc_id
        self.file_name = file_name
        self.file_type = file_type
        self.file_size_kb = file_size_kb
        self.scan_date = scan_date or datetime.now()
        self.tags = []

    def add_tag(self, tag):
        """Adds a tag to the document if it is non-empty and not already present."""
        if tag and tag not in self.tags:
            self.tags.append(tag)

    def age_in_days(self, reference_date=None):
        """Returns the age of the document in days relative to reference_date."""
        reference_date = reference_date or datetime.now()
        return (reference_date - self.scan_date).days

    def __repr__(self):
        return f"Document({self.doc_id}, {self.file_name}, {self.file_type}, {self.file_size_kb}KB)"

    def __eq__(self, other):
        if not isinstance(other, Document):
            return False
        return self.doc_id == other.doc_id
