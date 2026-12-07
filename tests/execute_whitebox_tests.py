"""
execute_whitebox_tests.py
Executes every white-box test case designed for the Software Document and
prints/saves the ACTUAL results (not hand-typed) so Expected vs Actual is genuine.
"""

import csv
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from document import Document
from scanner import DocumentScanner, ScanError
from repository import DocumentRepository

results = []


def record(tc_id, method, description, action, expected):
    try:
        actual = action()
        status = "PASS" if str(actual) == str(expected) else "FAIL"
    except Exception as e:
        actual = f"{type(e).__name__}: {e}"
        status = "PASS" if str(actual) == str(expected) else "FAIL"
    results.append({
        "TC_ID": tc_id, "Method": method, "Description": description,
        "Expected": expected, "Actual": actual, "Status": status
    })


# ---------------------------------------------------------------
# scan_document (SD)
# ---------------------------------------------------------------
def sd_tc1():
    s = DocumentScanner()
    d = s.scan_document("invoice.pdf", 1200, "pdf")
    return f"Document created: {d.doc_id}, type={d.file_type}, size={d.file_size_kb}"

record("SD-TC1", "scan_document", "Valid input (success path)", sd_tc1,
       "Document created: DOC-0001, type=pdf, size=1200")

def sd_tc2():
    s = DocumentScanner()
    s.scan_document("", 1200, "pdf")

record("SD-TC2", "scan_document", "Empty file_name (C1=True)", sd_tc2,
       "ScanError: File name and type are required.")

def sd_tc3():
    s = DocumentScanner()
    s.scan_document("doc1", 1200, "")

record("SD-TC3", "scan_document", "Empty file_type, valid name (C2=True)", sd_tc3,
       "ScanError: File name and type are required.")

def sd_tc4():
    s = DocumentScanner()
    s.scan_document("virus", 500, "exe")

record("SD-TC4", "scan_document", "Unsupported file_type (C3=True)", sd_tc4,
       "ScanError: Unsupported file type: exe")

def sd_tc5():
    s = DocumentScanner()
    s.scan_document("empty.pdf", 0, "pdf")

record("SD-TC5", "scan_document", "Size below minimum, 0KB (C4=True)", sd_tc5,
       "ScanError: File size 0KB out of allowed range.")

def sd_tc6():
    s = DocumentScanner()
    s.scan_document("huge.pdf", 25000, "pdf")

record("SD-TC6", "scan_document", "Size above maximum, 25000KB (C5=True)", sd_tc6,
       "ScanError: File size 25000KB out of allowed range.")


# ---------------------------------------------------------------
# add_document (AD)
# ---------------------------------------------------------------
def ad_tc1():
    r = DocumentRepository()
    d = Document("DOC-1", "a.pdf", "pdf", 100)
    return r.add_document(d)

record("AD-TC1", "add_document", "Empty repository (0 loop iterations)", ad_tc1, "True")

def ad_tc2():
    r = DocumentRepository()
    r.add_document(Document("DOC-1", "a.pdf", "pdf", 100))
    d2 = Document("DOC-2", "b.pdf", "docx", 100)
    return r.add_document(d2)

record("AD-TC2", "add_document", "1 non-matching doc (1 loop iteration, no match)", ad_tc2, "True")

def ad_tc3():
    r = DocumentRepository()
    r.add_document(Document("DOC-1", "a.pdf", "pdf", 100))
    d2 = Document("DOC-2", "a.pdf", "docx", 100)   # same name, diff type
    return r.add_document(d2)

record("AD-TC3", "add_document", "Same name, different type (C1=T, C2=F -> not duplicate)", ad_tc3, "True")

def ad_tc4():
    r = DocumentRepository()
    r.add_document(Document("DOC-1", "a.pdf", "pdf", 100))
    d2 = Document("DOC-2", "a.pdf", "pdf", 999)   # same name AND type
    return r.add_document(d2)

record("AD-TC4", "add_document", "Same name AND type (C1=T, C2=T -> duplicate)", ad_tc4, "False")

def ad_tc5():
    r = DocumentRepository()
    r.add_document(Document("DOC-1", "a.pdf", "pdf", 100))
    d2 = Document("DOC-2", "b.pdf", "pdf", 100)   # diff name, same type
    return r.add_document(d2)

record("AD-TC5", "add_document", "Different name, same type (C1=F, C2=T -> not duplicate, MC/DC)", ad_tc5, "True")

def ad_tc6():
    r = DocumentRepository()
    for i in range(3):
        r.add_document(Document(f"DOC-{i}", f"file{i}.pdf", "pdf", 100))
    d2 = Document("DOC-99", "new.pdf", "pdf", 100)
    return r.add_document(d2)

record("AD-TC6", "add_document", "3 existing non-matching docs (many loop iterations)", ad_tc6, "True")


# ---------------------------------------------------------------
# remove_expired_documents (RD)
# ---------------------------------------------------------------
def rd_tc1():
    r = DocumentRepository()
    ref = datetime(2026, 1, 1)
    return r.remove_expired_documents(30, reference_date=ref)

record("RD-TC1", "remove_expired_documents", "Empty repository, explicit reference_date (0 iterations)", rd_tc1, "0")

def rd_tc2():
    r = DocumentRepository()
    return r.remove_expired_documents(30, reference_date=None)

record("RD-TC2", "remove_expired_documents", "Empty repository, reference_date=None (default branch)", rd_tc2, "0")

def rd_tc3():
    r = DocumentRepository()
    old_date = datetime(2025, 1, 1)
    r.documents.append(Document("DOC-1", "old.pdf", "pdf", 100, scan_date=old_date))
    ref = datetime(2026, 1, 1)
    return r.remove_expired_documents(30, reference_date=ref)

record("RD-TC3", "remove_expired_documents", "1 doc older than retention (1 iteration, expired)", rd_tc3, "1")

def rd_tc4():
    r = DocumentRepository()
    recent_date = datetime(2025, 12, 20)
    r.documents.append(Document("DOC-1", "new.pdf", "pdf", 100, scan_date=recent_date))
    ref = datetime(2026, 1, 1)
    result = r.remove_expired_documents(30, reference_date=ref)
    return f"{result}, kept={len(r.documents)}"

record("RD-TC4", "remove_expired_documents", "1 doc younger than retention (1 iteration, kept)", rd_tc4, "0, kept=1")

def rd_tc5():
    r = DocumentRepository()
    ref = datetime(2026, 1, 1)
    ages = [400, 200, 100, 10, 5]   # days old; retention=30 -> first 3 expired, last 2 kept
    for i, age in enumerate(ages):
        r.documents.append(Document(f"DOC-{i}", f"f{i}.pdf", "pdf", 100,
                                     scan_date=ref - timedelta(days=age)))
    result = r.remove_expired_documents(30, reference_date=ref)
    return f"{result}, kept={len(r.documents)}"

record("RD-TC5", "remove_expired_documents", "5 docs, mixed ages (many iterations, 3 expired/2 kept)", rd_tc5, "3, kept=2")


# ---------------------------------------------------------------
# Output
# ---------------------------------------------------------------
if __name__ == "__main__":
    col_widths = {"TC_ID": 8, "Method": 24, "Status": 6}
    print(f"{'TC_ID':<8} {'Method':<24} {'Expected':<55} {'Actual':<55} {'Status'}")
    print("-" * 165)
    for r in results:
        print(f"{r['TC_ID']:<8} {r['Method']:<24} {str(r['Expected']):<55} {str(r['Actual']):<55} {r['Status']}")

    fail_count = sum(1 for r in results if r["Status"] == "FAIL")
    print(f"\nTotal: {len(results)} test cases | PASS: {len(results)-fail_count} | FAIL: {fail_count}")

    out_path = os.path.join(os.path.dirname(__file__), "whitebox_results.csv")
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["TC_ID", "Method", "Description", "Expected", "Actual", "Status"])
        writer.writeheader()
        writer.writerows(results)
    print(f"\nSaved results to {out_path}")
