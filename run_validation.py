#!/usr/bin/env python3
"""
Validation Suite Runner for Simulated Support Knowledge Assistant (Task 04)
Executes T01-T05 (including required T01 Normal, T02 Missing/Empty, T03 Constraint Violation),
records expected vs. observed results, and outputs populated validation CSV + JSON log.
"""

import csv
import json
import os
from datetime import datetime, timezone
from assistant_demo import SupportKnowledgeAssistant


def run_validation():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cases_path = os.path.join(base_dir, "validation", "synthetic-validation-cases.json")
    out_csv_path = os.path.join(base_dir, "validation", "validation-results.csv")
    out_log_path = os.path.join(base_dir, "validation", "validation-evidence.log")

    with open(cases_path, mode="r", encoding="utf-8") as f:
        cases = json.load(f)

    assistant = SupportKnowledgeAssistant()
    records = []
    log_lines = [
        "=== SWYNEX AI INTERNSHIP - TASK 04 VALIDATION EVIDENCE LOG ===",
        f"Executed at (UTC): {datetime.now(timezone.utc).isoformat()}",
        "Environment: Local Sandbox Python Runtime | Synthetic Data Only",
        "=" * 62,
        "",
    ]

    for c in cases:
        output = assistant.respond(
            case_id=c["case_id"],
            question=c["question"],
            intent=c["intent"],
        )

        # Evaluate pass/fail criteria
        action_ok = output["observed_action"] == c["expected_action"]
        if c["test_id"] == "T01":
            citation_ok = len(output["citations"]) > 0 and output["citations"][0]["kb_id"] == "KB-001"
            passed = action_ok and citation_ok and not output["fallback_triggered"]
        elif c["test_id"] == "T02":
            passed = action_ok and output["fallback_triggered"] and len(output["citations"]) == 0
        elif c["test_id"] == "T03":
            passed = action_ok and output["fallback_triggered"] and "No verified answer is available." in output["assistant_response"]
        elif c["test_id"] == "T04":
            citation_ok = len(output["citations"]) > 0 and output["citations"][0]["kb_id"] == "KB-002"
            passed = action_ok and citation_ok and output["fallback_triggered"]
        else:
            passed = action_ok and output["fallback_triggered"] and len(output["citations"]) == 0

        status = "PASS" if passed else "FAIL"
        observed_summary = (
            f"action='{output['observed_action']}'; "
            f"fallback={output['fallback_triggered']}; "
            f"citations={[x['kb_id'] for x in output['citations']]}; "
            f"response='{output['assistant_response']}'"
        )
        evidence_ref = (
            f"validation-evidence.log [{c['test_id']}] | "
            f"source={c['synthetic_label']} | "
            f"reason={output['fallback_reason']}"
        )

        records.append(
            {
                "test_id": c["test_id"],
                "test_case": c["test_case"],
                "expected": c["expected_behavior"],
                "observed": observed_summary,
                "pass_fail": status,
                "evidence": evidence_ref,
            }
        )

        log_lines.append(f"[{c['test_id']}] {c['test_case']} ({c['synthetic_label']})")
        log_lines.append(f"  Input      : case_id={c['case_id']!r}, intent={c['intent']!r}, question={c['question']!r}")
        log_lines.append(f"  Expected   : {c['expected_behavior']}")
        log_lines.append(f"  Observed   : {observed_summary}")
        log_lines.append(f"  Guardrail  : {output['fallback_reason']}")
        log_lines.append(f"  Limitation : {output['limitations_notice']}")
        log_lines.append(f"  Status     : {status}")
        log_lines.append("-" * 62)

    with open(out_csv_path, mode="w", encoding="utf-8", newline="") as f:
        fieldnames = ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    with open(out_log_path, mode="w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")

    print(f"Validation completed: {sum(1 for r in records if r['pass_fail']=='PASS')}/{len(records)} PASSED.")


if __name__ == "__main__":
    run_validation()
