"""
repository.py
Module 3: DocumentRepository
Stores and manages Document objects (in-memory data store).
"""

from datetime import datetime


class DocumentRepository:
    """Stores and manages Document objects."""

    def __init__(self):
        self.documents = []

    def add_document(self, document):
        """
        Adds a document if no duplicate (same file_name AND file_type) exists.

        Loop coverage target: the for-loop below must be tested with
        0 iterations (empty repo), 1 iteration, and many iterations.
        Returns True if added, False if a duplicate was found.
        """
        for existing in self.documents:                          # loop node
            if existing.file_name == document.file_name and existing.file_type == document.file_type:  # decision node
                return False
        self.documents.append(document)
        return True

    def search_documents(self, keyword):
        """Returns documents whose file_name or tags contain the keyword."""
        results = []
        keyword = keyword.lower()
        for doc in self.documents:
            if keyword in doc.file_name.lower():
                results.append(doc)
            else:
                for tag in doc.tags:
                    if keyword in tag.lower():
                        results.append(doc)
                        break
        return results

    def remove_expired_documents(self, retention_days, reference_date=None):
        """
        Removes documents whose age exceeds retention_days.

        Loop coverage / basis-path target method used in white-box testing.
        Returns the number of documents removed.
        """
        reference_date = reference_date or datetime.now()
        kept = []
        removed_count = 0

        for doc in self.documents:                                # loop node
            if doc.age_in_days(reference_date) > retention_days:   # decision node
                removed_count += 1
            else:
                kept.append(doc)

        self.documents = kept
        return removed_count

    def count_by_type(self):
        """Returns a dict of {file_type: count} for all stored documents."""
        counts = {}
        for doc in self.documents:
            counts[doc.file_type] = counts.get(doc.file_type, 0) + 1
        return counts
