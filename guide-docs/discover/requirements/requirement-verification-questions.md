# Module 2: Requirement Verification Questions

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Parsing rule text boundaries

The handbook has headings at different levels (## for sections, ### for rules). When extracting a rule's text, should the text stop at the next ### heading only, or at any heading (## or ###)?

**A.** Stop at the next ### heading only (rule-level heading)  
**B.** Stop at any heading (## or ###)  
**C.** Stop at the next line that starts with #  
**D.** Use the RULE_ID_PATTERN to detect the next rule and stop there  

**Recommended: D** — The pattern explicitly identifies rule headings, making the boundary clear and avoiding confusion with section headings.

[Answer]: **D.** Use the RULE_ID_PATTERN to detect the next rule and stop there

---

## Question 2: Whitespace in rule text

After extracting a rule's text (the content between its heading and the next rule), should we:

**A.** Keep all whitespace exactly as is  
**B.** Strip leading and trailing whitespace only  
**C.** Normalize all internal whitespace to single spaces  
**D.** Remove all blank lines  

**Recommended: B** — Preserves the handbook's formatting while removing accidental spaces at the edges.

[Answer]: **B.** Strip leading and trailing whitespace only

---

## Question 3: Rule ID matching in found_rule_ids()

When scanning the reply for rule IDs, should we match:

**A.** Only standalone IDs with word boundaries (FIN-001 yes, PREFIX-FIN-001 no)  
**B.** Any occurrence of the pattern anywhere (PREFIX-FIN-001 yes)  
**C.** Case-sensitive only (FIN-001 yes, fin-001 no)  
**D.** Both A and C (word boundaries, case-sensitive)  

**Recommended: D** — Matches the RULE_ID pattern in handbook_search.py which uses `\b[A-Z]+-\d{3}\b` (word boundaries and uppercase).

[Answer]: **D.** Both A and C (word boundaries, case-sensitive)

---

## Question 4: Score clamping

When converting Chroma's cosine distance to a score (1 - distance), should we clamp the result:

**A.** To [0.0, 1.0] using max(0.0, min(1.0, score))  
**B.** Only if the distance is negative or greater than 1  
**C.** No clamping, trust Chroma's distances are always valid  
**D.** Clamp to [0.0, 1.0] and log a warning if clamping was needed  

**Recommended: A** — Ensures the score is always in the expected range, handling any floating-point rounding issues.

[Answer]: **A.** To [0.0, 1.0] using max(0.0, min(1.0, score))

---

## Question 5: Order of found_rule_ids() results

The requirement says "in the order the reply first names them." If the reply says "FIN-001 and FIN-003, also FIN-001 again":

**A.** Return ["FIN-001", "FIN-003", "FIN-001"] (every occurrence)  
**B.** Return ["FIN-001", "FIN-003"] (first occurrence only, deduplicated)  
**C.** Return ["FIN-003", "FIN-001"] (sorted by rule ID)  
**D.** Return in the order passages appear, not reply order  

**Recommended: B** — "first names them" implies the first occurrence matters, and showing a source twice is redundant.

[Answer]: **B.** Return ["FIN-001", "FIN-003"] (first occurrence only, deduplicated)

---

## Question 6: Empty or no matching results

If embed_question() or the collection query fails, or no passages are found, should search():

**A.** Return an empty list []  
**B.** Raise an exception  
**C.** Return a list with a single "no results" dict  
**D.** Log the error and return []  

**Recommended: D** — Gracefully handles the error, allowing the desk to continue without handbook context (falling back to Gemini's general knowledge).

[Answer]: **D.** Log the error and return []

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The handbook format is stable**: Each rule starts with `### **RULE-ID Title**` as matched by RULE_ID_PATTERN.

2. **The cleaned text has no asterisks in headings**: `clean_markdown()` already converts `### **FIN-001** Meals` to `### FIN-001 Meals` (the cleaning removes the extra asterisk after the ID but keeps the pattern-matched ones).

3. **Chroma returns exactly TOP_K results**: The query will request TOP_K passages and we'll process whatever it returns.

4. **The score calculation is simple**: 1 minus the cosine distance, no other transformations.

5. **found_rule_ids() is defensive**: It only returns IDs that are both in the reply AND in the passages, never inventing sources.

6. **Tests define correctness**: The locked test file is the source of truth for expected behavior.
