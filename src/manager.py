"""
manager.py
Module 4: DocumentManager
High-level orchestrator that INTEGRATES DocumentScanner and DocumentRepository.
This module is the primary target for integration testing, since
process_and_store() calls into both collaborator modules.
"""


class DocumentManager:
    """Coordinates scanning and storage; depends on Scanner and Repository."""

    def __init__(self, scanner, repository):
        self.scanner = scanner
        self.repository = repository
        self.log = []

    def process_and_store(self, file_name, file_size_kb, file_type):
        """
        Integration call chain:
            DocumentManager.process_and_store()
                -> DocumentScanner.scan_document()
                -> DocumentScanner.extract_metadata()
                -> DocumentRepository.add_document()
        """
        try:
            document = self.scanner.scan_document(file_name, file_size_kb, file_type)
        except Exception as e:
            self.log.append(f"REJECTED: {file_name} ({e})")
            return None

        document = self.scanner.extract_metadata(document)
        added = self.repository.add_document(document)

        if added:
            self.log.append(f"STORED: {document.doc_id} - {file_name}")
            return document
        else:
            self.log.append(f"DUPLICATE: {file_name} not stored")
            return None

    def generate_report(self):
        """
        Integration call chain:
            DocumentManager.generate_report() -> DocumentRepository.count_by_type()
        Loops over stored documents and branches on tag content.
        """
        report_lines = []
        total = len(self.repository.documents)
        report_lines.append(f"Total documents: {total}")

        counts = self.repository.count_by_type()
        for file_type, count in counts.items():
            report_lines.append(f"  {file_type}: {count}")

        large_files = 0
        for doc in self.repository.documents:
            if "large-file" in doc.tags:
                large_files += 1

        if large_files > 0:
            report_lines.append(f"Warning: {large_files} large file(s) detected.")

        return "\n".join(report_lines)
