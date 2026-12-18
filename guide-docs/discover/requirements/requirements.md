# Module 2 Requirements: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for the most relevant rules, provides them to Gemini as context, and shows only the rules that the search actually found as sources. This ensures every answer can be verified by the Finance team.

## Functional Requirements

### FR1: Parse the handbook into searchable passages

**Requirement:** The handbook is split into one passage per rule (12 rules total). Each passage contains the rule ID (e.g., FIN-001), title (e.g., Meals), the rule's text, and the full content that will be embedded.

**How it works:** The `split_into_rules()` function scans the cleaned handbook text using the given `RULE_ID_PATTERN` regex (which matches headings like `### FIN-001 Meals`). For each rule, it extracts:
- `rule_id`: captured from group 1 of the pattern (e.g., "FIN-001")
- `title`: captured from group 2 (e.g., "Meals")
- `text`: everything from the end of this rule's heading until the start of the next rule's heading (detected by the next pattern match), with leading and trailing whitespace stripped
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are returned with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 contains "2,500" in its text but does not swallow FIN-003's content.

### FR2: Find the closest handbook passages by meaning

**Requirement:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked best-match first. Each passage includes the rule metadata and a score from 0.0 (completely different) to 1.0 (identical meaning).

**How it works:** The `search()` function uses `embed_question()` to convert the question into a vector using Gemini's embedding model (task type RETRIEVAL_QUERY). It queries the Chroma collection (opened by `open_collection()`) for the TOP_K nearest neighbors using cosine similarity. For each result, it builds a dict with `rule_id`, `title`, `text`, `source` (all from Chroma's metadata), and `score` calculated as `1 - distance`, clamped to [0.0, 1.0] using `max(0.0, min(1.0, score))`.

**Test:** `test_the_closest_rule_comes_first()` checks that the fake embedder's query vector points at FIN-003, which should be first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies descending score order, range [0.0, 1.0], and all required fields present.

### FR3: Show only real rule IDs as sources

**Requirement:** The desk cites only rule IDs that the reply mentions AND that the search found. A made-up rule ID (like FIN-099) never appears as a source, even if Gemini names it in the reply.

**How it works:** The `found_rule_ids()` function scans the reply for rule IDs using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`, which enforces word boundaries and uppercase). It collects IDs in the order they first appear in the reply, deduplicating them (so "FIN-001 and FIN-003, also FIN-001" becomes ["FIN-001", "FIN-003"]). It then filters this list, keeping only IDs that appear in the passages list (by checking each passage's `rule_id` field).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` passes passages [FIN-001, FIN-003] and a reply mentioning FIN-099 and FIN-001; only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` uses the full handler flow to confirm that FIN-099 (mentioned in the reply but not in passages) is excluded from citations.

## Guardrails

**G1: No hallucinated sources**  
A rule ID that the search didn't find must never appear in the citations list. `found_rule_ids()` enforces this by filtering the reply's IDs against the passages' IDs. The handler then uses only these filtered IDs to build the citations list.

**G2: No code changes to given files**  
The download, cleaning, embedding and storage logic in `build_index.py`, the helper functions in `handbook_search.py` (`open_collection()`, `embed_question()`), and the locked test file `tests/test_module2.py` are not modified. Only `split_into_rules()`, `search()` and `found_rule_ids()` are implemented.

**G3: Chromadb version stays pinned**  
The project uses `chromadb==1.5.9`. This version is not changed, ensuring compatibility with the existing index structure and API.

## Testing Strategy

- **Unit tests** (locked in `tests/test_module2.py`): Use the saved handbook and a fake embedder with known vectors, so no API key is needed. They verify rule splitting, search scoring and ordering, and source filtering.
- **Integration test** (`uv run build_index.py`): Rebuilds the real index and confirms 12 rules are indexed.
- **End-to-end tests** (via `ask.py`): Query "What is my meal limit?" should cite FIN-001; query "What does rule FIN-099 say?" should show no citation.
- **Code quality** (`uv run check.py`): All linting, formatting and type checks must pass.

---

**Summary:** This module implements retrieval-augmented generation by filling three functions that parse the handbook, search it by meaning, and filter sources to prevent hallucinated citations. The result is verifiable answers grounded in the company's actual policies.
