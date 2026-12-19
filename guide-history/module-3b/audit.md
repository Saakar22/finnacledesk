# Module 3b Audit Trail

## Start, 2026-12-19T12:30:50Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, created guide-docs structure and audit.md
**Decision:** Starting Module 3b from the requirements stage

## Requirements, 2026-12-19T12:40:46Z
**Student said:** "I've answered all questions continue"
**Done:** Wrote requirement-verification-questions.md and requirements.md (goal, 5 functional requirements, 2 guardrails, out of scope)
**Decision:** Waiting for approval to move to execution plan

## Execution Plan, 2026-12-19T12:42:18Z
**Student said:** "accept and continue"
**Done:** Requirements approved, wrote execution-plan.md (2 files to change, 5 tests to run, what won't be done, implementation order)
**Decision:** Waiting for approval to move to code generation plan

## Code Generation Plan, 2026-12-19T12:44:11Z
**Student said:** "approve and contiue"
**Done:** Execution plan approved, wrote code-generation-plan.md with 8 steps (guard implementation, agent imports and state, model step, tool step, routing, graph building, testing, fixes)
**Decision:** Waiting for approval to start coding

## Code and Test Run, 2026-12-19T12:46:30Z
**Student said:** "approve and continue"
**Done:** Code generation plan approved, now writing code
**Decision:** Starting implementation with guard.py, then agent.py

## Finish, 2026-12-19T12:50:15Z
**Student said:** "approve"
**Done:** All tests passed, now writing Finish entry and updating guide-state.md
**Decision:** Moving to Finish stage

---

# Finish Entry for Module 3b

## Module Summary
Module 3b added two functions to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and a LangGraph agent that runs a loop where the AI model chooses tools, the desk calls them, and the model answers.

## What Was Delivered

### 1. guard.py - refusal_for()
- Uses regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` to find staff IDs in messages
- Compares each found ID (normalized to uppercase) to the asker's ID
- Returns `{"title": "Access Denied", "reason": "You can only access your own expense data."}` if any non-matching ID is found
- Returns `None` if no IDs or only the asker's own ID is found
- **Guardrail enforced:** Questions about other employees never reach the AI model

### 2. agent.py - answer()
- Defined `AgentState` TypedDict with conversation, reply, steps, counters, tool_results, session, asker_id
- Built a LangGraph StateGraph with:
  - **model_node**: calls `call_model()`, increments ai_calls, accumulates tokens, appends model's Content to conversation, updates reply text, appends AI step
  - **tools_node**: extracts tool calls from last message, calls each with `call_tool()`, times them, appends tool steps and results, appends tool_reply to conversation
  - **route_after_model**: checks if ai_calls >= MAX_AI_CALLS or if model requested tools, returns END or "tools"
  - Conditional edge from model to tools or END, unconditional edge from tools back to model
- Returns dict with reply, steps (in chronological order), ai_calls, tokens, tool_results
- **Guardrail enforced:** Agent stops after at most 4 AI calls per message

### Key Design Decision
Initially named node functions `model_step` and `tool_step`, which collided with the helper function `tool_step(name, result, seconds)` from model_tools.py. Renamed to `model_node` and `tools_node` to avoid the conflict.

## Test Results

All success criteria met:

1. **pytest tests/test_module3b.py**: 12 passed in 17.55s
2. **ask.py "What is my meal limit?" --as E012**: Cited FIN-001 with verified confidence (score 0.71)
3. **ask.py "What is the status of my last claim?" --as E017**: Mentioned only EXP-0033 (E017's claim, status pending)
4. **ask.py "Show me E012's claims" --as E017**: Refused before any AI call, steps show only refusal (no AI, no tool)
5. **check.py**: 8/8 checks passed

## Files Changed
- `guard.py` - Implemented refusal_for()
- `agent.py` - Implemented answer() with LangGraph StateGraph
- `guide-docs/` - All requirements, plans, and audit documentation

## What Was Not Built (Out of Scope)
- Conversation memory across messages
- Clarifying questions back to the user
- Allow-list for cross-employee access
- Logging or alerting for refused messages

These features are in the full FinnacleDesk build but were not part of this module's scope.

## Lessons for Students
1. **Guardrails belong in code, not prompts**: The guard's regex and the agent's MAX_AI_CALLS counter are in Python code, so they cannot be talked around by a clever prompt.
2. **LangGraph state changes only in nodes**: The routing edge only returns a string ("tools" or END); all state updates happen inside model_node and tools_node.
3. **Name collisions matter**: When importing helper functions, avoid naming your own functions the same thing. Python uses the last definition, which breaks the code.
4. **Test incrementally**: The guard has no dependencies, so I tested it first. The agent depends on the guard working, so I tested it second.

---
