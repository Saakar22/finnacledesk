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

## Your Notes

Module 1

1. Walk me through your architecture. Why this many parts?

I built a chat page, backend server, handle() function, AI agent, and tools. Each part has one job: the page collects the request, the server handles it, and the agent uses guarded tools to answer.

2. What happens when the model’s API fails or limits you?

The system tries the API up to three times using exponential backoff. If all attempts fail, it returns a friendly apology instead of crashing.

3. What data goes to the model, and should it?

The application uses made-up employee and financial data. API keys are stored in .env, and the employee’s identity comes from the application context instead of the user’s message.

Module 2

4. How do you know the AI’s answer is right?

The handbook search uses vector similarity to retrieve the top five passages from ChromaDB. The system checks the cited rule IDs against the IDs returned by the search and removes made-up IDs such as FIN-099.

Module 3a and 3b

5. What is the agent not allowed to do, and how is that enforced?

The claims tool does not accept an employee ID from the user; it gets the employee from the application context. A case-insensitive guard rejects another employee’s ID, such as e012, before any AI call, and a four-call limit prevents infinite loops.

Module 4

6. Which data structure or algorithm does your system rely on, and why?

The system uses a decision table in the rule card so policy limits can change without a code change. It also uses a set of vendor and date pairs to detect duplicate claims efficiently with an average lookup time of O(1).

Module 5

7. What is the agent not allowed to do, and how is that enforced?

The AI is not allowed to decide whether a claim qualifies. Python applies the rules from the rule card, and a signed approval link with a guarded UPDATE ensures that only the first valid click changes the claim.

8. Which data structure or algorithm does your system rely on, and why?

The claim uses a state machine that moves from waiting to approved or rejected. The guarded UPDATE enforces exactly-once approval, while the signed link prevents altered or reused links.

Module 6

9. What does one answer cost, and how slow is it?

The cost and response time depend on the number of model calls and tokens used. Module 3b may need two or three AI calls because the agent can call a tool before producing its final answer, and the exact cost and latency can be checked in LangSmith.

10. What did you build, and how did you work?

I built the application module by module and tested each completed step before continuing. I implemented the claims tool, handbook search, agent guards, rule-card decisions, approval workflow, and final evaluations.

