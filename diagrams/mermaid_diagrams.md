# Mermaid.js Diagram Source Code

These are the Mermaid.js flowchart definitions corresponding exactly to the
rendered CFG/call-graph images used in the Software Document. Paste any
block into https://mermaid.live to view/edit interactively.

## 1. CFG — DocumentScanner.scan_document() (CC = 6)

```mermaid
flowchart TD
    B{"1: not file_name (C1)"}
    C{"2: not file_type (C2)"}
    R1["3: raise ScanError - missing name/type"]
    D["4: file_type = lower().strip()"]
    E{"5: file_type not in ALLOWED_TYPES (C3)"}
    R2["6: raise ScanError - unsupported type"]
    F{"7: size < MIN_SIZE_KB (C4)"}
    G{"8: size > MAX_SIZE_KB (C5)"}
    R3["9: raise ScanError - size out of range"]
    H["10: scan_count+=1, create doc_id"]
    End(["11: End (return Document)"])

    B -- False --> C
    B -- True --> R1
    C -- False --> D
    C -- True --> R1
    R1 --> End
    D --> E
    E -- False --> F
    E -- True --> R2
    R2 --> End
    F -- False --> G
    F -- True --> R3
    G -- False --> H
    G -- True --> R3
    R3 --> End
    H --> End
```

## 2. CFG — DocumentRepository.add_document() (CC = 4)

```mermaid
flowchart TD
    Loop{"1: for existing in self.documents"}
    D1{"2: existing.file_name == document.file_name"}
    D2{"3: existing.file_type == document.file_type"}
    RF["4: return False"]
    App["5: self.documents.append(document)"]
    RT["6: return True"]
    End(["End"])

    Loop -- has next --> D1
    Loop -- exhausted --> App
    D1 -- True --> D2
    D1 -- "False (next iter)" --> Loop
    D2 -- True --> RF
    D2 -- "False (next iter)" --> Loop
    App --> RT
    RF --> End
    RT --> End
```

## 3. CFG — DocumentRepository.remove_expired_documents() (CC = 4)

```mermaid
flowchart TD
    Ref{"1: reference_date is None (default-or)"}
    SetRef["2: reference_date = datetime.now()"]
    Init["3: kept=[], removed_count=0"]
    Loop{"4: for doc in self.documents"}
    Age{"5: age_in_days() > retention_days"}
    Inc["6: removed_count += 1"]
    App["7: kept.append(doc)"]
    After["8: self.documents = kept"]
    End(["9: return removed_count"])

    Ref -- True --> SetRef
    Ref -- False --> Init
    SetRef --> Init
    Init --> Loop
    Loop -- has next --> Age
    Loop -- exhausted --> After
    Age -- True --> Inc
    Age -- False --> App
    Inc --> Loop
    App --> Loop
    After --> End
```

## 4. Integration Call Graph (System Decomposition)

```mermaid
flowchart TD
    Main["main.py (driver)"]
    Manager["DocumentManager"]
    Scanner["DocumentScanner"]
    Repo["DocumentRepository"]
    Doc["Document"]

    Main -- "process_and_store() / generate_report()" --> Manager
    Manager -- "scan_document() / extract_metadata()" --> Scanner
    Manager -- "add_document() / count_by_type()" --> Repo
    Scanner -- creates --> Doc
    Repo -- stores --> Doc
```
