# Module 2 Execution Plan

## Files to modify (in order)

### 1. `build_index.py`
**Function:** `split_into_rules(text)`  
**Change:** Implement the rule splitting logic.
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of file)
- Strip whitespace from text
- Build dict with rule_id, title, text, and full_content
- Return list of rule dicts

**Why first:** The index builder needs this before we can test search functionality.

### 2. `handbook_search.py`
**Function:** `search(question)`  
**Change:** Implement the handbook search.
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Query the collection for TOP_K results with distances
- For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Build passage dicts with rule_id, title, text, source (from metadata), and score
- Return list of passages in best-first order (Chroma returns them sorted)

**Function:** `found_rule_ids(reply, passages)`  
**Change:** Implement the source filtering.
- Build a set of found IDs from passages (for fast lookup)
- Use `RULE_ID.finditer(reply)` to scan the reply for rule IDs
- For each matched ID, check if it's in the found set
- Keep only the first occurrence of each ID (deduplicate)
- Return list of IDs in reply order

**Why second:** Search depends on the index being built, and found_rule_ids() can be tested independently.

## Tests to run

### Unit tests
`uv run pytest tests/test_module2.py`  
Verifies:
- 12 rules are extracted with correct structure
- FIN-001 contains "2,500" but not "FIN-003"
- Search returns passages best-first with scores 0-1
- found_rule_ids() filters out made-up IDs

### Build the index
`uv run build_index.py`  
Should end with "Rules indexed: 12"

### End-to-end tests
`uv run ask.py "What is my meal limit?" --as E012`  
Should cite FIN-001 (and possibly other meal-related rules)

`uv run ask.py "What does rule FIN-099 say?" --as E012`  
Should show no citation for FIN-099 (made-up rule)

### Code quality
`uv run check.py`  
All linting, formatting, and type checks must pass.

## What we will NOT do

- **No changes to given code:** We will not modify the download, cleaning, embedding, or storage logic in `build_index.py`. We will not change `open_collection()` or `embed_question()` in `handbook_search.py`. We will not modify `handler.py`, `main.py`, or the UI.

- **No changes to locked tests:** `tests/test_module2.py` remains unchanged. If we write additional tests, they go in a new file.

- **No version changes:** `chromadb` stays at 1.5.9 as pinned.

- **No error handling beyond requirements:** We'll implement basic error handling (empty results return empty list), but won't add elaborate retry logic or fallbacks beyond what the tests require.

- **No optimization:** We won't add caching, batch processing, or other optimizations. The straightforward implementation is sufficient for the module's scope.

## Summary

This is a small, focused change: three functions totaling approximately 40-50 lines of code. The first function parses the handbook using regex. The second queries an embedding database. The third filters a list using set operations. All are pure data transformations with no external side effects (except the Chroma query, which is wrapped by the given helper).
