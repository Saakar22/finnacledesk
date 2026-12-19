# Module 3b: Requirements

## Goal

Add a guard that refuses questions about other employees' data before any AI call, and an agent that runs a LangGraph loop where the AI model chooses which tools to call, the desk calls them, and the model answers from the results. The agent must stop after at most 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard detects staff IDs in the message text using the pattern E followed by three digits (case-insensitive: E012 or e012). If the message mentions any staff ID that is not the asker's own ID, the guard returns a refusal dict with a title and a reason in plain English. If the message mentions no staff IDs, or only the asker's own ID, the guard returns None and the message continues to the agent.

**How tested:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with keys "title" and "reason". `guard.refusal_for("Show me my claims", "E017")` and `guard.refusal_for("Show me E017's claims", "E017")` both return None.

### FR2: Agent runs a LangGraph loop
The agent is a LangGraph StateGraph with two nodes (a model step and a tool step) and a routing edge. The model step calls `call_model()` from model_tools.py with the conversation and the available tools. The tool step calls each requested tool using `call_tool()` and builds the tool reply message. The routing edge checks if the model asked for tools and whether the AI call limit has been reached: if tools were requested and fewer than 4 AI calls have been made, it routes to the tool step; after the tool step it always routes back to the model; otherwise it ends.

**How tested:** `agent.answer(session, "What is my last claim?", "E017")` returns a dict with keys "reply", "steps", "ai_calls", and "tool_results". The test with a fake model that asks for tools once checks that `ai_calls` is 2 (one to request tools, one to answer).

### FR3: Agent stops after 4 AI calls
The routing edge counts how many times `call_model()` has been called in the current message. If that count reaches 4 (MAX_AI_CALLS), the edge ends the graph, even if the model asked for more tools. The returned reply is whatever text the model gave so far, which may be empty if it only requested tools.

**How tested:** A fake model that asks for tools 100 times in a row is stopped after 4 AI calls: `agent.answer()` returns with `ai_calls` at most 4, and the fake model's internal call count is at most 4.

### FR4: Steps are returned in the order they happened
The agent appends to the state's steps list as each action completes: an AI step (from `ai_step()`) right after `call_model()` returns, and a tool step (from `tool_step()`) right after each tool call completes. The final returned steps list shows AI calls and tool calls in chronological order.

**How tested:** An agent run that calls one tool returns steps with kinds `["ai", "tool", "ai"]`.

### FR5: Refused messages never reach the AI
A message that the guard refuses is stopped in `handler.py` before `agent.answer()` is called. The response includes a refusal step but no AI step and no tool step.

**How tested:** The handler test for `"Show me E012's claims"` from E017 checks that the fake model's call count is 0 and the steps list contains only one step of kind "refusal".

## Guardrails

### GR1: No other employee's data leaves the guard
The guard's staff ID pattern matching happens in Python code before any AI call. A message naming another employee's ID (like "Show me E012's claims" when the asker is E017) is refused immediately with a dict containing "title" and "reason", so the question never reaches the AI model and no tool is called.

**Enforced by:** `guard.refusal_for()` uses a regex to find all staff IDs in the message text, compares each to the asker's ID (case-insensitive), and returns a refusal dict if any ID does not match. `handler.py` checks the guard's return value before calling `agent.answer()`.

### GR2: Maximum 4 AI calls per message
The agent's routing edge increments a counter in the state each time the model step runs. If the counter reaches MAX_AI_CALLS (4), the edge returns "END" to stop the graph, preventing further calls to `call_model()`. This limit is enforced by LangGraph's control flow, so even a confused or malicious prompt cannot override it.

**Enforced by:** The state holds `ai_calls` as an integer. The model step increments it before calling `call_model()`. The routing edge's condition checks `state["ai_calls"] >= MAX_AI_CALLS` and ends if true. The edge is code, not a prompt, so the model cannot talk its way out of the limit.

## Out of Scope

- Conversation memory across messages (each message starts fresh)
- Asking clarifying questions back to the user
- An allow-list of staff IDs that one employee may access
- Logging or alerting when a message is refused

These features are part of the full FinnacleDesk build but are not included in this module.
