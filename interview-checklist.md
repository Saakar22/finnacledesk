# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes


1. My architecture consists of a chat interface, a backend server, a `handle()` function, and an AI agent with tools. In Module 3b, the agent uses a graph to decide which tool to call and how to generate the final answer. For example, when Karan asks about his claims, the model calls `get_my_claims` and uses the returned data to generate a response.

2. I know the AI's answer is grounded because `handbook_search.py` searches the Finance handbook and retrieves relevant passages. `found_rule_ids()` identifies valid rule IDs so the system can remove made-up IDs such as FIN-099, while the meal-limit test correctly cites FIN-001.

3. The agent cannot access another employee's claims because `get_my_claims` gets the employee's identity from the application context, and a case-insensitive guard rejects requests containing another employee's ID, such as `e012`, before any AI call. A 4-call limit prevents infinite loops. In Module 4, the AI is not allowed to decide whether a claim qualifies; instead, Python code applies the rules from a rule card, ensuring that the same claim receives a consistent decision regardless of how the question is phrased.

4. If the model's API fails or reaches its rate limit, the system makes up to three attempts using exponential backoff, where the waiting time doubles between attempts. If all attempts fail, the system returns a user-friendly apology instead of crashing.

5. My application uses fictional employee and financial data to protect sensitive information. API keys are stored in `.env`, and the employee's identity comes from the application context rather than the user's message.

6. The handbook search uses vector similarity to retrieve the top 5 closest passages (`TOP_K = 5`) from ChromaDB, and a set of retrieved rule IDs helps validate citations. In Module 4, I use a decision table stored in a rule card so policy limits can be updated without changing the code. I also use a Python set of `(vendor, date)` pairs from the employee's previous claims to detect duplicates efficiently, with an average lookup time of O(1).

7. The agent cannot access another employee’s claims because the guard rejects another employee’s ID, such as e012, before any AI call. A 4-call limit prevents infinite loops, and Python—not the AI—uses the rule card to decide whether a claim qualifies.

8. The system uses a set of retrieved rule IDs to validate handbook citations efficiently. For approvals, exactly-once processing uses a signed link and one guarded UPDATE: the first click wins, while a changed or reused link is refused.
