"""
main.py
Demo driver: shows the Smart Document Management System (SDMS) running end-to-end.
"""

from scanner import DocumentScanner
from repository import DocumentRepository
from manager import DocumentManager


def run_demo():
    scanner = DocumentScanner()
    repository = DocumentRepository()
    manager = DocumentManager(scanner, repository)

    sample_files = [
        ("invoice_2026_01.pdf", 1200, "pdf"),
        ("contract_final.docx", 300, "docx"),
        ("photo_id.jpg", 8500, "jpg"),
        ("notes.txt", 12, "txt"),
        ("invoice_2026_01.pdf", 1200, "pdf"),   # duplicate
        ("virus.exe", 500, "exe"),               # rejected: bad type
        ("empty.pdf", 0, "pdf"),                 # rejected: bad size
    ]

    for name, size, ftype in sample_files:
        manager.process_and_store(name, size, ftype)

    print("=== Processing Log ===")
    for entry in manager.log:
        print(entry)

    print("\n=== System Report ===")
    print(manager.generate_report())


if __name__ == "__main__":
    run_demo()
