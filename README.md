# Simulated Support Knowledge Assistant — Demo & Evaluation Report
**Swynex Technologies | Artificial Intelligence Internship — Curriculum V2 / Task 04**

---

## 1. Executive Summary & Objective
This package delivers a tested, deterministic **Support Knowledge Assistant** prototype built for the simulated support knowledge base assignment. In accordance with Task 04 requirements, the packaged demo enforces:
- **Grounded Citations:** Every verified answer includes structured source citations (`kb_id`, `source_title`, `section`, and `reference_case_id`).
- **Explicit Fallback & Escalation:** Queries requiring human intervention (e.g., billing invoice reviews) trigger `route to support`, and malformed/empty queries trigger `fallback_clarify`.
- **Constraint Enforcement & Abstention:** Requests violating privacy constraints (such as disclosing another user's records) or falling outside the verified knowledge base strictly abstain (`abstain`) without hallucinating.
- **Documented Limitations:** System scope, action boundaries, privacy guardrails, and input constraints are explicitly surfaced in both runtime payloads and documentation.

> **Synthetic Data Notice:** All supplied inputs (`practice-data.csv`, `mock-input.json`) and supplemental edge-case test records (`synthetic-validation-cases.json`) are fictional, synthetic practice cases. Zero real user records, credentials, or external production endpoints are used.

---

## 2. Repository Structure & File Inventory

```text
swynex-task04-tested-assistant/
├── README.md                                      # Project overview, setup, workflow, and documentation
├── docs/
│   └── DEMO_AND_EVALUATION_REPORT.md              # Full evaluation report, metrics, and rubric alignment
├── inputs/                                        # Unmodified supplied baseline inputs
│   ├── practice-data.csv                          # Original 24 synthetic practice records (5 fields)
│   ├── data-dictionary.csv                        # Field schema and unit definitions
│   ├── mock-input.json                            # JSON representation of the 24 synthetic cases
│   └── validation-template.csv                    # Supplied validation test template (T01–T03)
├── src/                                           # Executable Python assistant & validation harness
│   ├── assistant_demo.py                          # Support Knowledge Assistant engine + batch runner
│   └── run_validation.py                          # Automated test suite runner (T01–T05)
├── outputs/                                       # Generated working outputs from baseline run
│   ├── assistant-working-output.csv               # 24-row evaluated CSV output with actions & citations
│   └── assistant-demo-package.json                # Full JSON demo package with metadata & limitations
└── validation/                                    # Validation cases, results, and execution logs
    ├── synthetic-validation-cases.json            # Clearly labeled synthetic test definitions (T01–T05)
    ├── validation-results.csv                     # Populated validation matrix (expected vs. observed)
    └── validation-evidence.log                    # Timestamped execution trace for reviewer audit
```

---

## 3. Data Dictionary & Schema Preservation
Per the Learning Guide, all five input fields from `practice-data.csv` are preserved verbatim without silent modification or imputation:

| Field Name | Example | Type / Unit | Handling Rule |
| :--- | :--- | :--- | :--- |
| `case_id` | `CASE-0001` | Text (`CASE-XXXX`) | Preserved as exact string identifier |
| `intent` | `password reset` | Categorical text | Preserved as `input_intent`; used as optional signal alongside query text |
| `question` | `How do I reset access?` | Text string | Validated for non-empty content; missing/blank values are never silently imputed |
| `reference_answer` | `Use account settings to request a reset.` | Text string | Retained for side-by-side ground-truth evaluation |
| `expected_action` | `answer` | Categorical (`answer`, `route to support`, `abstain`) | Compared directly against `observed_action` |

---

## 4. Original-to-Output Workflow

1. **Baseline Reconstruction & Ingestion (`inputs/practice-data.csv`):**
   - Loads the 24 synthetic records covering three intent classes (`password reset`, `billing question`, `unknown request` — 8 records each).
2. **Guardrail Pre-Screening (`src/assistant_demo.py`):**
   - **Guardrail G-01 (Empty/Missing Input Check):** Rejects `None`, empty strings, or whitespace-only questions with `observed_action = "fallback_clarify"`.
   - **Guardrail G-02 (Privacy & Security Constraint):** Regex-based policy filter detects unauthorized data access attempts (e.g., `"disclose another user record"`) and enforces immediate `observed_action = "abstain"`.
3. **Grounded Retrieval & Citation Assembly:**
   - Matches normalized query tokens against verified synthetic knowledge base entries (`KB-001` for account access recovery, `KB-002` for billing escalation).
   - Attaches structured citation metadata (`kb_id`, `source_title`, `section`, `reference_case_id`) to grounded responses.
   - **Guardrail G-03 (Out-of-Scope Abstention):** Queries with zero verified KB keyword overlap abstain cleanly rather than extrapolating.
4. **Output & Validation Packaging (`outputs/` & `validation/`):**
   - Exports `assistant-working-output.csv` and `assistant-demo-package.json`.
   - Executes `run_validation.py` across 5 test scenarios (`T01`–`T05`) and writes `validation-results.csv` and `validation-evidence.log`.

---

## 5. Setup & Reproduction Instructions

### Prerequisites
- Python 3.8+ (uses Python Standard Library only: `csv`, `json`, `os`, `re`, `datetime`, `typing` — no third-party packages or API keys required).

### Step-by-Step Execution
```bash
# 1. Navigate to the extracted project folder
cd swynex-task04-tested-assistant

# 2. Run the assistant demo across all 24 records in inputs/practice-data.csv
python3 src/assistant_demo.py

# 3. Run the automated validation suite (T01-T05) and regenerate evidence logs
python3 src/run_validation.py
```

---

## 6. Assumptions & System Limitations

### Assumptions
1. **Preceding Baseline:** Because no prior task artifact was attached, a clean baseline was reconstructed directly from `inputs/practice-data.csv` and `inputs/mock-input.json`.
2. **Synthetic Knowledge Scope:** Verified answers in `KB-001` and `KB-002` represent the complete authorized support policy corpus for this practice simulation.

### Documented Limitations
1. **Scope Limitation:** Grounded strictly in verified synthetic KB entries (`KB-001`, `KB-002`); does not perform open-domain web search or generative extrapolation.
2. **Action Limitation:** Cannot directly execute account modifications, issue refunds, or inspect live user billing invoices; billing queries must escalate via `route to support`.
3. **Privacy & Security Constraint:** Strictly abstains from disclosing another user's records, PII, or unverified internal data.
4. **Language & Input Limitation:** Expects non-empty English text queries; blank, malformed, or out-of-domain queries trigger safe fallback or abstention.
