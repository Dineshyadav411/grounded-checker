# Where this checker gets it wrong

- **Bag-of-words, not meaning.** It compares sets of words, not what they
  mean. A claim that shares a lot of vocabulary with a reference sentence
  but asserts the opposite (or an unrelated point) can score as "supported"
  if the overlap is high enough and the negation heuristic misses it.

- **Negation heuristic is shallow.** It only checks whether a negation word
  appears anywhere in the sentence, not what it's attached to. "Opened items
  can only be exchanged for store credit, not a cash refund" contains "not",
  but it isn't negating the exchange claim — only the refund part. An early
  version of this checker flagged that as a contradiction when it shouldn't
  have; the negation check needed its own scope, which this version doesn't
  truly give it.

- **No paraphrase handling.** "Refunds within 30 days" vs. "you have a month
  to request a refund" would score low here purely on word choice, even
  though they mean the same thing.

- **Sentence splitting is naive.** Compound sentences joined with "and"
  aren't split into separate claims, so a sentence with one true fact and
  one invented fact gets scored as a single blended claim instead of two.

- **No real fact extraction.** It treats whole sentences as claims. A single
  sentence with one supported fact and one invented fact gets one verdict,
  not two.

A production version would replace the overlap scorer with a real NLI model
(or an LLM-as-judge with a reference-grounded prompt) and extract atomic
claims before scoring each one — this version optimizes for "runs instantly,
no dependencies, you can read every line" instead.
