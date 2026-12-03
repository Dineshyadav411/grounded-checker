#!/usr/bin/env python3
"""
Grounded or not: a small, deterministic checker that compares an AI assistant's
answer against a reference policy document, claim by claim.

No paid API, no network calls — just sentence splitting + token-overlap
similarity. Good enough to catch obvious unsupported or fabricated claims;
not a substitute for a real NLI model (see LIMITATIONS.md).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from typing import List

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "on", "at", "for", "and", "or", "but", "if", "that",
    "this", "it", "as", "by", "with", "from", "will", "would", "can",
    "could", "should", "may", "might", "must", "not", "no", "do", "does",
    "did", "has", "have", "had", "you", "your", "we", "our", "they",
    "their", "i", "he", "she", "its", "also", "than", "then", "so",
}

NEGATIONS = {"not", "no", "never", "n't", "cannot", "without"}

SUPPORTED_THRESHOLD = 0.3
PARTIAL_THRESHOLD = 0.15


def split_sentences(text: str) -> List[str]:
    """Split on sentence-ending punctuation. Deliberately simple."""
    text = text.strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def tokenize(sentence: str) -> set:
    words = re.findall(r"[a-z0-9]+", sentence.lower())
    return {w for w in words if w not in STOPWORDS and len(w) > 1}


def has_negation(sentence: str) -> bool:
    words = set(re.findall(r"[a-z']+", sentence.lower()))
    return bool(words & NEGATIONS)


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str          # "supported" | "unsupported" | "contradicted"
    score: float
    best_evidence: str


def best_match(claim_tokens: set, ref_sentences: List[str]):
    best_score = 0.0
    best_sentence = ""
    for ref_sentence in ref_sentences:
        ref_tokens = tokenize(ref_sentence)
        score = jaccard(claim_tokens, ref_tokens)
        if score > best_score:
            best_score = score
            best_sentence = ref_sentence
    return best_score, best_sentence


def check_claim(claim: str, ref_sentences: List[str]) -> ClaimVerdict:
    claim_tokens = tokenize(claim)
    score, evidence = best_match(claim_tokens, ref_sentences)

    if score >= SUPPORTED_THRESHOLD:
        # Same topic, strong overlap — check for a negation mismatch
        # (e.g. claim says "will", reference says "will not").
        if has_negation(claim) != has_negation(evidence):
            verdict = "contradicted"
        else:
            verdict = "supported"
    elif score >= PARTIAL_THRESHOLD:
        verdict = "unsupported"  # topic overlaps, but not a clear match — treat as in-between/unsupported
    else:
        verdict = "unsupported"

    return ClaimVerdict(claim=claim, verdict=verdict, score=round(score, 3), best_evidence=evidence)


def check_answer(reference_text: str, answer_text: str) -> List[ClaimVerdict]:
    ref_sentences = split_sentences(reference_text)
    claims = split_sentences(answer_text)
    return [check_claim(c, ref_sentences) for c in claims]


def main():
    parser = argparse.ArgumentParser(description="Check an AI answer against a reference document, claim by claim.")
    parser.add_argument("--reference", required=True, help="Path to the reference/policy text file")
    parser.add_argument("--answer", required=True, help="Path to the AI answer text file")
    parser.add_argument("--json", action="store_true", help="Print raw JSON instead of a readable report")
    args = parser.parse_args()

    with open(args.reference, encoding="utf-8") as f:
        reference_text = f.read()
    with open(args.answer, encoding="utf-8") as f:
        answer_text = f.read()

    results = check_answer(reference_text, answer_text)

    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
        return

    supported = sum(1 for r in results if r.verdict == "supported")
    print(f"Checked {len(results)} claim(s): {supported}/{len(results)} supported\n")
    for r in results:
        tag = {"supported": "✅", "unsupported": "❓", "contradicted": "⚠️ "}[r.verdict]
        print(f"{tag} [{r.verdict.upper()}] (score={r.score}) {r.claim}")
        if r.best_evidence:
            print(f"      closest reference line: \"{r.best_evidence}\"")
        print()


if __name__ == "__main__":
    main()
