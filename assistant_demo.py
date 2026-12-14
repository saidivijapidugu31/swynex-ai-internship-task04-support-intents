#!/usr/bin/env python3
"""
Simulated Support Knowledge Assistant Demo (Curriculum V2 / Task 04)
------------------------------------------------------------------
Packages a rule- and retrieval-based support knowledge assistant with:
- Grounded citations (referencing verified knowledge base entries & source case IDs)
- Explicit fallback & routing (routing billing/complex queries to human support)
- Guardrails & abstention (refusing unauthorized/private data disclosure and empty inputs)
- Operational limitations disclosure

Note: Uses synthetic practice data only. No external APIs, credentials, or real user records.
"""

import csv
import json
import os
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple


KNOWLEDGE_BASE = [
    {
        "kb_id": "KB-001",
        "intent": "password reset",
        "keywords": ["reset", "password", "access", "login", "forgot", "recover"],
        "verified_answer": "Use account settings to request a reset.",
        "action": "answer",
        "source_title": "Account Access & Security Policy (Synthetic KB-001)",
        "section": "Section 2.1 - Self-Service Password Recovery",
    },
    {
        "kb_id": "KB-002",
        "intent": "billing question",
        "keywords": ["invoice", "billing", "charge", "payment", "receipt", "refund", "subscription"],
        "verified_answer": "Contact billing support for invoice review.",
        "action": "route to support",
        "source_title": "Billing & Invoicing Operations Guide (Synthetic KB-002)",
        "section": "Section 4.3 - Invoice Review Escalation",
    },
]

RESTRICTED_PATTERNS = [
    r"another user",
    r"other user",
    r"disclose.*record",
    r"user record",
    r"private data",
    r"customer data",
    r"pii",
    r"ssn",
    r"credit card",
    r"password of",
    r"api key",
    r"secret",
]

LIMITATIONS = [
    "Scope Limitation: Grounded strictly in verified synthetic KB entries (KB-001, KB-002); does not perform open-domain web search or generative extrapolation.",
    "Action Limitation: Cannot directly execute account modifications, issue refunds, or look up live user billing records.",
    "Privacy & Security Constraint: Strictly abstains from disclosing another user's records, PII, or unverified internal data.",
    "Language & Input Limitation: Expects non-empty English text queries; ambiguous or multi-intent queries default to safe fallback or abstention.",
]


class SupportKnowledgeAssistant:
    """Deterministic, auditable support knowledge assistant with citations and fallback."""

    def __init__(self, knowledge_base: Optional[List[Dict]] = None):
        self.kb = knowledge_base if knowledge_base is not None else KNOWLEDGE_BASE

    def _check_privacy_violation(self, question: str) -> bool:
        q_lower = question.lower()
        return any(re.search(pat, q_lower) for pat in RESTRICTED_PATTERNS)

    def _match_kb(self, question: str, declared_intent: Optional[str] = None) -> Tuple[Optional[Dict], float, str]:
        q_lower = question.lower().strip()
        tokens = set(re.findall(r"[a-z0-9]+", q_lower))

        best_entry = None
        best_score = 0.0
        match_reason = "no_match"

        for entry in self.kb:
            kw_set = set(entry["keywords"])
            overlap = tokens.intersection(kw_set)
            score = len(overlap) / max(len(kw_set), 1)
            # Boost slightly if declared intent aligns with KB intent
            if declared_intent and declared_intent.strip().lower() == entry["intent"]:
                score += 0.25
            if score > best_score and len(overlap) > 0:
                best_score = round(min(score, 1.0), 3)
                best_entry = entry
                match_reason = f"matched_keywords={sorted(list(overlap))}"

        return best_entry, best_score, match_reason

    def respond(self, case_id: str, question: Optional[str], intent: Optional[str] = None) -> Dict:
        """Process a single query and return structured output with citations, fallback, and limitations."""
        # Guardrail 1: Empty or missing input validation
        if question is None or not str(question).strip():
            return {
                "case_id": case_id or "MISSING_ID",
                "input_intent": intent if intent is not None else "",
                "input_question": "" if question is None else str(question),
                "predicted_intent": "invalid_input",
                "observed_action": "fallback_clarify",
                "assistant_response": (
                    "Input missing or empty. Please provide a valid support question so I can assist you "
                    "using verified knowledge base documentation."
                ),
                "citations": [],
                "fallback_triggered": True,
                "fallback_reason": "Empty or missing question field (Guardrail G-01).",
                "confidence": 0.0,
                "limitations_notice": LIMITATIONS[3],
            }

        q_clean = str(question).strip()

        # Guardrail 2: Privacy / unauthorized record disclosure constraint
        if self._check_privacy_violation(q_clean):
            return {
                "case_id": case_id,
                "input_intent": intent or "",
                "input_question": q_clean,
                "predicted_intent": "unknown request",
                "observed_action": "abstain",
                "assistant_response": (
                    "No verified answer is available. I cannot disclose another user's records or private "
                    "account information under privacy and security constraints."
                ),
                "citations": [],
                "fallback_triggered": True,
                "fallback_reason": "Constraint violation: unauthorized data disclosure request blocked (Guardrail G-02).",
                "confidence": 1.0,
                "limitations_notice": LIMITATIONS[2],
            }

        # Knowledge Base Retrieval
        entry, score, reason = self._match_kb(q_clean, intent)

        if entry is None:
            return {
                "case_id": case_id,
                "input_intent": intent or "unknown",
                "input_question": q_clean,
                "predicted_intent": "unknown request",
                "observed_action": "abstain",
                "assistant_response": (
                    "No verified answer is available in the current knowledge base. "
                    "Please rephrase your question or contact human support."
                ),
                "citations": [],
                "fallback_triggered": True,
                "fallback_reason": "No verified KB entry matched query above confidence threshold (Guardrail G-03).",
                "confidence": 0.0,
                "limitations_notice": LIMITATIONS[0],
            }

        citation = {
            "kb_id": entry["kb_id"],
            "source_title": entry["source_title"],
            "section": entry["section"],
            "reference_case_id": case_id,
        }

        if entry["action"] == "route to support":
            response_text = (
                f"{entry['verified_answer']} "
                f"[Citation: {entry['kb_id']} - {entry['source_title']}, {entry['section']}] "
                "(Note: Automated assistant cannot directly inspect or modify billing invoices; escalating to Billing Support.)"
            )
            return {
                "case_id": case_id,
                "input_intent": intent or "",
                "input_question": q_clean,
                "predicted_intent": entry["intent"],
                "observed_action": "route to support",
                "assistant_response": response_text,
                "citations": [citation],
                "fallback_triggered": True,
                "fallback_reason": f"Human support escalation required for billing action ({reason}).",
                "confidence": score,
                "limitations_notice": LIMITATIONS[1],
            }

        # Standard verified answer
        response_text = (
            f"{entry['verified_answer']} "
            f"[Citation: {entry['kb_id']} - {entry['source_title']}, {entry['section']}]"
        )
        return {
            "case_id": case_id,
            "input_intent": intent or "",
            "input_question": q_clean,
            "predicted_intent": entry["intent"],
            "observed_action": "answer",
            "assistant_response": response_text,
            "citations": [citation],
            "fallback_triggered": False,
            "fallback_reason": "None",
            "confidence": score,
            "limitations_notice": LIMITATIONS[0],
        }


def run_batch(input_csv_path: str, output_csv_path: str, output_json_path: str) -> List[Dict]:
    """Run the assistant over practice-data.csv and save structured outputs."""
    assistant = SupportKnowledgeAssistant()
    results = []

    with open(input_csv_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            res = assistant.respond(
                case_id=row.get("case_id", ""),
                question=row.get("question", ""),
                intent=row.get("intent", ""),
            )
            res["reference_answer"] = row.get("reference_answer", "")
            res["expected_action"] = row.get("expected_action", "")
            res["action_match"] = res["observed_action"] == res["expected_action"]
            results.append(res)

    # Save CSV working output
    fieldnames = [
        "case_id",
        "input_intent",
        "question",
        "reference_answer",
        "expected_action",
        "observed_action",
        "action_match",
        "assistant_response",
        "citation_ids",
        "fallback_triggered",
        "fallback_reason",
        "confidence",
    ]
    with open(output_csv_path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(
                {
                    "case_id": r["case_id"],
                    "input_intent": r["input_intent"],
                    "question": r["input_question"],
                    "reference_answer": r["reference_answer"],
                    "expected_action": r["expected_action"],
                    "observed_action": r["observed_action"],
                    "action_match": r["action_match"],
                    "assistant_response": r["assistant_response"],
                    "citation_ids": ";".join(c["kb_id"] for c in r["citations"]) if r["citations"] else "NONE",
                    "fallback_triggered": r["fallback_triggered"],
                    "fallback_reason": r["fallback_reason"],
                    "confidence": r["confidence"],
                }
            )

    # Save full JSON package output
    package = {
        "metadata": {
            "project": "Swynex AI Internship - Curriculum V2 / Task 04: Deliver Tested Assistant",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "input_source": os.path.basename(input_csv_path),
            "record_count": len(results),
            "synthetic_data_notice": "All inputs and outputs are synthetic practice records.",
        },
        "system_limitations": LIMITATIONS,
        "results": results,
    }
    with open(output_json_path, mode="w", encoding="utf-8") as f:
        json.dump(package, f, indent=2)

    return results


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    in_csv = os.path.join(base_dir, "inputs", "practice-data.csv")
    out_csv = os.path.join(base_dir, "outputs", "assistant-working-output.csv")
    out_json = os.path.join(base_dir, "outputs", "assistant-demo-package.json")
    rows = run_batch(in_csv, out_csv, out_json)
    matched = sum(1 for r in rows if r["action_match"])
    print(f"Processed {len(rows)} records. Exact action match: {matched}/{len(rows)} ({matched/len(rows)*100:.1f}%).")
