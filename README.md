# Smart Document Management System (SDMS)

A small Python system that simulates the intake, validation, tagging, storage, and
lifecycle management of digital documents (PDF, DOCX, JPG, TXT, etc.). It was built
as a vehicle for rigorous **white-box testing** (statement, branch/decision,
condition, MC/DC, and loop coverage) and **integration testing** across modules,
with every result in this repo being actual, re-producible program output — not
hand-typed predictions.

## What it does

- **`DocumentScanner.scan_document()`** — validates a file's name, type, and size
  before it's allowed into the system (compound OR/AND conditions).
- **`DocumentManager.add_document()`** — orchestrates scanning + storage, rejecting
  duplicates and invalid files.
- **`DocumentManager.remove_expired_documents()`** — purges documents past their
  retention window (loop with early-return and accumulator patterns).
- **`DocumentRepository`** — in-memory storage layer.

## Project structure

```
src/        Document, DocumentScanner, DocumentRepository, DocumentManager, main.py (demo)
tests/      17 white-box test cases + 7 integration test cases, with CSV result exports
diagrams/   Control-Flow Graphs, a call graph, and editable Mermaid.js source
```

## Running it

```bash
cd src
python3 main.py                      # end-to-end demo run

cd ../tests
python3 execute_whitebox_tests.py    # 17 white-box test cases -> whitebox_results.csv
python3 execute_integration_tests.py # 7 integration test cases -> integration_results.csv
```

All 24 test cases currently pass.

To independently recompute cyclomatic complexity:

```bash
pip install radon
radon cc -s -a src/*.py
```

## Diagrams

`diagrams/` contains the Control Flow Graphs for the three methods under test,
a call graph, and `mermaid_diagrams.md` with editable Mermaid.js sources for all
of them.
