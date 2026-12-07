"""
execute_integration_tests.py
Top-Down Integration Testing (with stubs) for DocumentManager.

Session 1: DocumentManager + STUB Scanner + STUB Repository
           -> validates DocumentManager's own control flow in isolation.
Session 2: DocumentManager + REAL Scanner  + STUB Repository
           -> integrates the first real collaborator.
Session 3: DocumentManager + REAL Scanner  + REAL Repository
           -> full system integration (no stubs left).
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from document import Document
from scanner import DocumentScanner, ScanError
from repository import DocumentRepository
from manager import DocumentManager
from stubs import StubDocumentScanner, StubDocumentRepository

results = []


def record(session, tc_id, description, expected, actual):
    status = "PASS" if str(expected) == str(actual) else "FAIL"
    results.append({"Session": session, "TC_ID": tc_id, "Description": description,
                     "Expected": expected, "Actual": actual, "Status": status})


# =================================================================
# SESSION 1: Manager + Stub(Scanner) + Stub(Repository)
# =================================================================
def session1():
    # IT-1.1: scanner succeeds, repository accepts (not a duplicate)
    stub_scanner = StubDocumentScanner()
    stub_repo = StubDocumentRepository()
    mgr = DocumentManager(stub_scanner, stub_repo)

    stub_scanner.next_result = Document("DOC-0001", "a.pdf", "pdf", 100)
    stub_repo.next_add_result = True

    doc = mgr.process_and_store("a.pdf", 100, "pdf")
    calls = [c[0] for c in stub_scanner.calls] + [c[0] for c in stub_repo.calls]
    actual = f"returned={doc.doc_id if doc else None}, calls={calls}, log={mgr.log[-1]}"
    expected = "returned=DOC-0001, calls=['scan_document', 'extract_metadata', 'add_document'], log=STORED: DOC-0001 - a.pdf"
    record("Session 1 (stub/stub)", "IT-1.1", "Scanner OK + Repository accepts -> stored, correct call order", expected, actual)

    # IT-1.2: scanner raises ScanError -> repository must NEVER be called
    stub_scanner2 = StubDocumentScanner()
    stub_repo2 = StubDocumentRepository()
    mgr2 = DocumentManager(stub_scanner2, stub_repo2)
    stub_scanner2.next_result = ScanError("Unsupported file type: exe")

    doc2 = mgr2.process_and_store("virus.exe", 500, "exe")
    actual2 = f"returned={doc2}, repo_calls={len(stub_repo2.calls)}, log={mgr2.log[-1]}"
    expected2 = "returned=None, repo_calls=0, log=REJECTED: virus.exe (Unsupported file type: exe)"
    record("Session 1 (stub/stub)", "IT-1.2", "Scanner rejects -> Repository must not be called (interface contract)", expected2, actual2)

    # IT-1.3: scanner succeeds, repository reports duplicate
    stub_scanner3 = StubDocumentScanner()
    stub_repo3 = StubDocumentRepository()
    mgr3 = DocumentManager(stub_scanner3, stub_repo3)
    stub_scanner3.next_result = Document("DOC-0002", "b.pdf", "pdf", 100)
    stub_repo3.next_add_result = False

    doc3 = mgr3.process_and_store("b.pdf", 100, "pdf")
    actual3 = f"returned={doc3}, log={mgr3.log[-1]}"
    expected3 = "returned=None, log=DUPLICATE: b.pdf not stored"
    record("Session 1 (stub/stub)", "IT-1.3", "Scanner OK + Repository reports duplicate -> not stored", expected3, actual3)


# =================================================================
# SESSION 2: Manager + Real(Scanner) + Stub(Repository)
# =================================================================
def session2():
    real_scanner = DocumentScanner()
    stub_repo = StubDocumentRepository()
    mgr = DocumentManager(real_scanner, stub_repo)
    stub_repo.next_add_result = True

    # IT-2.1: real scanner validates + tags metadata; stub repo accepts
    doc = mgr.process_and_store("report.pdf", 6000, "pdf")   # >5000KB -> should get "large-file" tag
    actual = f"doc_id={doc.doc_id}, tags={doc.tags}, repo_calls={[c[0] for c in stub_repo.calls]}"
    expected = "doc_id=DOC-0001, tags=['report', 'scanned', 'large-file'], repo_calls=['add_document']"
    record("Session 2 (real scanner/stub repo)", "IT-2.1",
           "Real scanner validation + auto-tagging feeds correct Document into stub repository", expected, actual)

    # IT-2.2: real scanner rejects invalid input -> stub repo must not be called
    doc2 = mgr.process_and_store("bad.pdf", -5, "pdf")
    actual2 = f"returned={doc2}, repo_calls_total={len(stub_repo.calls)}"
    expected2 = "returned=None, repo_calls_total=1"   # still 1 from IT-2.1; no new call added
    record("Session 2 (real scanner/stub repo)", "IT-2.2",
           "Real scanner rejects invalid size -> integration boundary holds (repo not called again)", expected2, actual2)


# =================================================================
# SESSION 3: Manager + Real(Scanner) + Real(Repository)  [full system]
# =================================================================
def session3():
    scanner = DocumentScanner()
    repo = DocumentRepository()
    mgr = DocumentManager(scanner, repo)

    # IT-3.1: process a batch, including a duplicate and a rejected file
    files = [
        ("invoice.pdf", 1200, "pdf"),
        ("photo.jpg", 8500, "jpg"),
        ("invoice.pdf", 1200, "pdf"),   # duplicate
        ("bad.exe", 100, "exe"),        # rejected
    ]
    for f in files:
        mgr.process_and_store(*f)

    actual = f"stored_count={len(repo.documents)}, log={mgr.log}"
    expected = ("stored_count=2, log=['STORED: DOC-0001 - invoice.pdf', "
                "'STORED: DOC-0002 - photo.jpg', 'DUPLICATE: invoice.pdf not stored', "
                "'REJECTED: bad.exe (Unsupported file type: exe)']")
    record("Session 3 (full integration)", "IT-3.1",
           "End-to-end batch through real Scanner + real Repository", expected, actual)

    # IT-3.2: generate_report() integrates Manager -> Repository.count_by_type()
    report = mgr.generate_report()
    actual2 = report.replace("\n", " | ")
    expected2 = "Total documents: 2 |   pdf: 1 |   jpg: 1 | Warning: 1 large file(s) detected."
    record("Session 3 (full integration)", "IT-3.2",
           "generate_report() correctly integrates with Repository.count_by_type()", expected2, actual2)


if __name__ == "__main__":
    session1()
    session2()
    session3()

    print(f"{'Session':<32} {'TC_ID':<9} {'Status'}")
    print("-" * 55)
    for r in results:
        print(f"{r['Session']:<32} {r['TC_ID']:<9} {r['Status']}")
        if r["Status"] == "FAIL":
            print(f"   Expected: {r['Expected']}")
            print(f"   Actual:   {r['Actual']}")

    fail_count = sum(1 for r in results if r["Status"] == "FAIL")
    print(f"\nTotal: {len(results)} sessions/cases | PASS: {len(results)-fail_count} | FAIL: {fail_count}")

    import csv
    out_path = os.path.join(os.path.dirname(__file__), "integration_results.csv")
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Session", "TC_ID", "Description", "Expected", "Actual", "Status"])
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved results to {out_path}")
