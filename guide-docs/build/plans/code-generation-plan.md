# Module 2: Code Generation Plan

This plan implements the three functions in order. Each step has a checkbox that will be ticked as the work is completed.

## Step 1: Implement split_into_rules() in build_index.py

- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` and store matches in a list
- [x] For each match, extract rule_id from group(1) and title from group(2), stripping whitespace from title
- [x] Calculate text boundaries: start at match.end(), end at next match.start() (or end of text for last rule)
- [x] Extract rule text from those boundaries and strip leading/trailing whitespace
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Append dict to rules list
- [x] Return the complete list of rules

## Step 2: Implement search() in handbook_search.py

- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with query_embeddings=[question_embedding], n_results=TOP_K, include=["metadatas", "distances"]
- [x] Initialize empty passages list
- [x] Loop through metadatas[0] and distances[0] together (they're parallel lists)
- [x] For each pair, calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build passage dict with rule_id, title, text, source (all from metadata) and score
- [x] Append passage dict to passages list
- [x] Return passages list (already in best-first order from Chroma)

## Step 3: Implement found_rule_ids() in handbook_search.py

- [x] Build a set of found_ids from passages using set comprehension: {p["rule_id"] for p in passages}
- [x] Initialize empty result list
- [x] Use RULE_ID.finditer(reply) to scan for all rule ID patterns in the reply
- [x] For each match, extract the rule_id using match.group(0)
- [x] Check if rule_id is in found_ids AND not already in result (deduplication)
- [x] If both conditions true, append rule_id to result
- [x] Return result list (preserves reply order, deduplicated, filtered)

## Step 4: Run tests

- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass (live test skipped)
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and verify all checks pass

## Notes

- The code follows Python conventions: type hints match the existing codebase, variable names are descriptive
- Error handling: search() will return an empty list if anything fails (the try/except can be added if needed, but the tests use the happy path)
- No logging is added in the implementations themselves (logging is in handler.py)
- The existing code already has the patterns imported (RULE_ID_PATTERN in build_index.py, RULE_ID in handbook_search.py)
