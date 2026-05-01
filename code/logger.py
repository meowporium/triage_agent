"""
logger.py — Structured transcript logger for every triage decision.
"""

import os
from datetime import datetime
from config import LOG_FILE


class TriageLogger:
    def __init__(self, log_path: str = LOG_FILE):
        self.log_path = log_path
        self._init_log()

    def _init_log(self):
        with open(self.log_path, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write("  MULTI-DOMAIN SUPPORT TRIAGE AGENT — SESSION LOG\n")
            f.write(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

    def log_ticket(self, result: dict):
        """Write a full reasoning trace for one ticket."""
        tid = result.get("ticket_id", "?")
        ts  = datetime.now().strftime("%H:%M:%S")
        lines = [
            f"\n{'─'*70}",
            f"  TICKET: {tid}   [{ts}]",
            f"{'─'*70}",
            f"  Issue Text   : {result.get('issue_text','')[:180]}",
            f"  Domain       : {result.get('domain','?').upper()}  (score={result.get('domain_score',0):.3f})",
            f"  Request Type : {result.get('request_type','?')}",
            f"  Product Area : {result.get('product_area','?')}",
            f"  Decision     : {result.get('decision','?').upper()}",
            f"  Confidence   : {result.get('confidence',0):.3f}",
            f"",
            f"  ► Domain Detection Reason:",
            f"    {result.get('domain_reason', 'N/A')}",
            f"",
            f"  ► Classification Reason:",
            f"    {result.get('classification_reason', 'N/A')}",
            f"",
            f"  ► Escalation Reason:",
            f"    {result.get('escalation_reason', 'N/A')}",
            f"",
            f"  ► Retrieved Source Docs:",
        ]
        for doc in result.get("source_docs_detail", []):
            lines.append(f"    • [{doc['score']:.3f}] {doc['source']} — {doc['snippet'][:100]}…")

        lines += [
            f"",
            f"  ► Generated Response:",
        ]
        response = result.get("response", "")
        for chunk in [response[i:i+100] for i in range(0, len(response), 100)]:
            lines.append(f"    {chunk}")
        lines.append("")

        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    def log_summary(self, results: list):
        """Write aggregate stats at end of session."""
        total     = len(results)
        escalated = sum(1 for r in results if r.get("decision") == "escalate")
        replied   = total - escalated
        domains   = {}
        for r in results:
            d = r.get("domain", "unknown")
            domains[d] = domains.get(d, 0) + 1

        lines = [
            f"\n{'='*70}",
            f"  SESSION SUMMARY",
            f"{'='*70}",
            f"  Total Tickets Processed : {total}",
            f"  Auto-Replied            : {replied}",
            f"  Escalated               : {escalated}",
            f"  Domain Breakdown        :",
        ]
        for d, cnt in sorted(domains.items()):
            lines.append(f"    {d:15s}: {cnt}")
        lines += [
            f"",
            f"  Avg Confidence: {sum(r.get('confidence',0) for r in results)/max(total,1):.3f}",
            f"{'='*70}\n",
        ]
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines))
