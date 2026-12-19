# Module 3b: Requirement Verification Questions

Before I write the requirements, I need to clarify a few design decisions. Each question has options A to D, plus "Other". Please fill in `[Answer]:` under each question.

---

## Question 1: Staff ID pattern matching

When detecting staff IDs in messages, should the guard match only strict patterns like E012 or e012, or also catch partial variations like "employee 012" or "staff 012"?

- **A) Match only the strict pattern E012/e012 (case-insensitive, with the E)** (Recommended)
- B) Also match variations like "employee 012" or "staff 012"
- C) Match any three-digit number after the letter E
- D) Other (please describe)

**Why I recommend A:** The tests show the pattern E012 or e012. Matching loose variations might refuse legitimate questions like "I need to hire 012 people" that have nothing to do with employee IDs. Strict matching keeps false positives low.

[Answer]: **A) Match only the strict pattern E012/e012 (case-insensitive, with the E)** 

---

## Question 2: Multiple staff IDs in one message

If a message mentions several staff IDs (for example "Show me E012's and E013's claims"), should the guard:

- **A) Refuse if ANY of the IDs is not the asker's own** (Recommended)
- B) Allow it if at least one ID is the asker's own
- C) Only refuse if ALL IDs are other employees
- D) Other (please describe)

**Why I recommend A:** The guardrail is "refuse a question about another employee's claims." If the message names E012 and the asker is E017, that question is about E012's claims, so it should be refused, even if E017 is also mentioned.

[Answer]: **A) Refuse if ANY of the IDs is not the asker's own** 

---

## Question 3: LangGraph state structure

The state needs to hold the conversation (Gemini's Content objects), the reply text, the steps, token counts, and tool results. Should the state be:

- **A) A TypedDict with explicit keys for conversation, reply, steps, counters, and tool_results** (Recommended)
- B) A Pydantic model inheriting from BaseModel
- C) A plain dict without type hints
- D) Other (please describe)

**Why I recommend A:** TypedDict gives clear types for LangGraph's state without requiring Pydantic's extra setup. It is lightweight and the tests show the returned dict has keys like "reply", "steps", "ai_calls", which map naturally to state keys.

[Answer]: A) A TypedDict with explicit keys for conversation, reply, steps, counters, and tool_results**

---

## Question 4: Stopping condition in the routing edge

The edge decides whether to continue to tools, return to the model, or end. When the model asks for tools but MAX_AI_CALLS (4) has been reached, should the agent:

- **A) End immediately with whatever reply text the model gave so far (may be empty)** (Recommended)
- B) Call the tools one last time, then answer
- C) Ask the model one more time to answer without tools
- D) Other (please describe)

**Why I recommend A:** The guardrail is "stop after 4 AI calls," which means at most 4 calls to `call_model()`. If the 4th call asked for tools, calling the model again would be a 5th call. The simplest enforcement is to end at the limit and return whatever we have.

[Answer]: A) End immediately with whatever reply text the model gave so far (may be empty)

---

## Question 5: Tool call error handling

When a tool call fails (for example the MCP server raises an error), should the agent:

- **A) Pass the error to the model in the tool reply, so the model can explain the failure** (Recommended)
- B) Stop the agent immediately and return a generic error message
- C) Retry the tool call once before giving the error to the model
- D) Other (please describe)

**Why I recommend A:** The given `tool_reply()` already handles errors by wrapping them as `{"error": str(result)}`. Passing the error to the model lets it say "I couldn't retrieve your claims" instead of stopping cold. The tests show the agent keeps running after a tool call.

[Answer]: A) Pass the error to the model in the tool reply, so the model can explain the failure

---

## Question 6: Order of steps in the returned list

The steps list shows what happened, in order. When the agent calls a tool, should the tool step be added:

- **A) Immediately after the tool call completes, before returning to the model** (Recommended)
- B) After the next model call, once we see what the model does with the result
- C) All tool steps at the end, in a batch
- D) Other (please describe)

**Why I recommend A:** The test checks that the steps are "in the order they happened," and expects `["ai", "tool", "ai"]` for one tool call. That means the tool step is added right after the tool runs, not deferred.

[Answer]: A) Immediately after the tool call completes, before returning to the model

---

## Assumptions I'm making

1. **Staff ID format:** Staff IDs are always one letter E followed by exactly three digits (E012, E017). Case-insensitive (e012 is the same as E012).

2. **Refusal wording:** The refusal title and reason can be in plain English without quoting the exact ID, something like "Cannot access other employees' data" rather than a formal error code.

3. **LangGraph version:** The pinned langgraph 1.2.16 uses the StateGraph API with `.add_node()`, `.add_edge()`, `.add_conditional_edges()`, and `.compile()`. (I will verify the API if something changes.)

4. **Token accounting:** The state accumulates `input_tokens`, `output_tokens`, and `total_tokens` from each AI call's `usage_metadata`, and the final `ai_calls` is the count of calls made.

5. **Tool results structure:** Each tool result is `{"name": tool_name, "data": result_or_exception}`, where `data` is what `call_tool()` returned (or the exception if it failed).

6. **Conversation initialization:** The conversation starts with one `Content` object: the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.

If any of these assumptions is wrong, please let me know in your answers.

---

Please fill in `[Answer]:` for each question, and I'll write the requirements next.
