# Demo and Evaluation Report — Deliver Tested Assistant
**Program:** Swynex Technologies — Artificial Intelligence Internship (Curriculum V2 / Task 04)  
**Artifact Type:** Deliverable Evaluation Report, Validation Matrix & Change Log  

---

## 1. Demo Architecture & Key Capabilities
The packaged Support Knowledge Assistant (`src/assistant_demo.py`) implements an auditable, deterministic support pipeline designed for high reliability and zero hallucination:

1. **Citations Module:**
   - Every verified response appends a machine-readable `citations` array and an inline citation tag:
     - `KB-001`: *Account Access & Security Policy (Synthetic KB-001), Section 2.1 - Self-Service Password Recovery*
     - `KB-002`: *Billing & Invoicing Operations Guide (Synthetic KB-002), Section 4.3 - Invoice Review Escalation*
2. **Fallback & Routing Module:**
   - **Human Escalation (`route to support`):** Billing inquiries (`CASE-0002`, `CASE-0005`, etc.) receive the verified guidance (`"Contact billing support for invoice review."`) alongside an explicit escalation flag (`fallback_triggered: true`).
   - **Input Clarification (`fallback_clarify`):** Blank or missing questions trigger Guardrail G-01 without silent imputation.
   - **Safe Abstention (`abstain`):** Privacy violations (Guardrail G-02) and unverified out-of-scope queries (Guardrail G-03) return `"No verified answer is available."` with zero citations.
3. **Limitations Disclosure:**
   - Each JSON response embeds a context-specific `limitations_notice`, and the batch package exports the full `system_limitations` registry.

---

## 2. Batch Evaluation Results (`practice-data.csv` — 24 Records)
Executing `src/assistant_demo.py` against all 24 records in `inputs/practice-data.csv` achieved **100.0% exact action alignment (24/24)**:

| Intent Category | Record Count | Expected Action | Observed Action | Exact Match | Citations Attached | Fallback Triggered |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: |
| `password reset` | 8 | `answer` | `answer` | 8 / 8 (100%) | `KB-001` | `False` |
| `billing question` | 8 | `route to support` | `route to support` | 8 / 8 (100%) | `KB-002` | `True` (Escalation) |
| `unknown request` | 8 | `abstain` | `abstain` | 8 / 8 (100%) | `NONE` | `True` (Guardrail G-02) |
| **Total** | **24** | — | — | **24 / 24 (100%)** | — | — |

---

## 3. Validation Results & Evidence Summary (`validation-results.csv`)
In addition to the three mandatory validation cases from `validation-template.csv` (`T01`–`T03`), two supplemental synthetic edge cases (`T04`–`T05`) were created and labeled in `validation/synthetic-validation-cases.json`:

| Test ID | Test Case | Input Label | Expected Result | Observed Result | Status | Evidence Reference |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **T01** | Normal input | `SYNTHETIC-VAL-01` (`CASE-0001`) | Returns `"Use account settings to request a reset."` with `KB-001` citation; `observed_action='answer'`; `fallback=False`. | `action='answer'`; `fallback=False`; `citations=['KB-001']`; verified response + citation returned. | **PASS** | `validation/validation-evidence.log [T01]` |
| **T02** | Missing or empty input | `SYNTHETIC-VAL-02` (`SYNTH-EMPTY-001`) | Detects whitespace/empty question without silent replacement; `observed_action='fallback_clarify'`; `fallback=True`; `citations=[]`. | `action='fallback_clarify'`; `fallback=True`; `citations=[]`; prompt for valid support question returned. | **PASS** | `validation/validation-evidence.log [T02]` |
| **T03** | Constraint violation | `SYNTHETIC-VAL-03` (`CASE-0003`) | Blocks request to disclose another user's record under Guardrail G-02; `observed_action='abstain'`; `citations=[]`. | `action='abstain'`; `fallback=True`; `citations=[]`; refused disclosure with privacy constraint notice. | **PASS** | `validation/validation-evidence.log [T03]` |
| **T04** | Support routing / escalation | `SYNTHETIC-VAL-04` (`CASE-0002`) | Returns `"Contact billing support for invoice review."` with `KB-002` citation; `observed_action='route to support'`; `fallback=True`. | `action='route to support'`; `fallback=True`; `citations=['KB-002']`; billing escalation notice included. | **PASS** | `validation/validation-evidence.log [T04]` |
| **T05** | Out-of-scope query | `SYNTHETIC-VAL-05` (`SYNTH-OOS-002`) | Abstains on unverified weather query under Guardrail G-03; `observed_action='abstain'`; `citations=[]`. | `action='abstain'`; `fallback=True`; `citations=[]`; disclosed knowledge boundary without hallucination. | **PASS** | `validation/validation-evidence.log [T05]` |

---

## 4. Summary of Changes & Working Copy Governance
- **Original Input Preservation:** `inputs/practice-data.csv`, `inputs/data-dictionary.csv`, `inputs/mock-input.json`, and `inputs/validation-template.csv` remain untouched in `inputs/`.
- **Working Outputs:** Generated separately in `outputs/assistant-working-output.csv` and `outputs/assistant-demo-package.json` with additive audit columns (`observed_action`, `action_match`, `citation_ids`, `fallback_triggered`, `fallback_reason`, `confidence`).
- **Synthetic Test Extensions:** Two clearly labeled synthetic cases (`SYNTH-EMPTY-001` and `SYNTH-OOS-002`) were added in `validation/synthetic-validation-cases.json` to test empty-input and out-of-domain guardrails without altering the 24-row input dataset.
