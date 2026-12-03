# Grounded or not

A small, deterministic checker that compares an AI assistant's answer against
a reference policy document, claim by claim, and says which parts are
supported, unsupported, or contradicted.

## Run it

```bash
./run.sh
```

This runs the test suite and a worked example. No API key, no network.

Or use it directly:

```bash
python3 checker.py --reference examples/policy.txt --answer examples/answer.txt
```

Add `--json` for machine-readable output.

## How it works

1. Split the reference document and the answer into sentences.
2. For each answer sentence ("claim"), find the reference sentence with the
   highest token (word) overlap — a plain Jaccard similarity over
   stopword-filtered words.
3. Score decides the verdict:
   - High overlap → **supported**
   - High overlap *and* a negation word (`not`, `never`, `no`, ...) appears
     on only one side → **contradicted**
   - Everything else → **unsupported**

It's deliberately simple: no embeddings, no paid API, just string overlap.
That's enough to catch answers that add numbers, dates, or exceptions the
policy never mentions — the actual failure mode in the brief — but it is not
a real entailment model. See `LIMITATIONS.md`.

## Tests

`test_checker.py` has four cases:

- **Supported** — every claim in the answer is backed by the reference.
- **Unsupported** — the answer invents more generous terms (90 days instead
  of 30, no receipt needed, refundable shipping) that the policy never states.
- **In-between** — one claim is backed, the other ("same-day support") is a
  plausible-sounding stretch not in the reference.
- **Contradicted** (stretch) — the answer asserts the opposite of an explicit
  policy statement ("shipping fees are always refundable" vs. "non-refundable
  under any circumstance").

Run them with `python3 test_checker.py` or via `./run.sh`.

## What I'd change with more time

Token overlap can't tell paraphrase from coincidence — "the store is open on
weekdays" and "the store is not open on weekdays" share almost every word, so
a real system needs actual NLI (or an LLM judge) rather than bag-of-words
similarity, especially to reliably catch contradictions instead of my
negation-word heuristic, which is easy to fool.

## How I used the coding agent

I asked it to scaffold the sentence-splitting + overlap-scoring approach and
three example cases first, then ran the tests myself — two of the three
initial cases failed because the similarity thresholds were miscalibrated
and one test sentence didn't split the way I expected, so I tuned the
thresholds and rewrote that test case against the actual scores rather than
assuming the first version was right.
