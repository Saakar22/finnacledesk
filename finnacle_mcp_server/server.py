"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


def _load_expense_claims(asker_id: str) -> list[dict]:
    """Load expense claims for the given employee, newest first.
    
    Reads data/expense_claims.csv, filters to claims where employee_id matches
    asker_id, and returns them sorted by submitted_on date (newest first).
    Returns an empty list if no claims match.
    """
    claims = []
    with open("data/expense_claims.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "submitted_on": row["submitted_on"],
                }
                claims.append(claim)
    
    # Sort by submitted_on date, newest first (YYYY-MM-DD sorts correctly as strings)
    return sorted(claims, key=lambda c: c["submitted_on"], reverse=True)


# Module 3a: add the get_my_expense_claims tool below this line.

@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON array of the asker's expense claims, newest first
    (sorted by submission date). Each claim has these fields:
    - claim_id: string, the unique claim identifier (for example "EXP-0031")
    - employee_id: string, the employee's ID (for example "E012")
    - expense_date: string, date in YYYY-MM-DD format (for example "2026-12-02")
    - vendor: string, the vendor name
    - category: string, expense category (for example "meal", "local_conveyance", "client_entertainment")
    - amount: number, the expense amount in rupees
    - status: string, claim status (for example "approved", "pending")
    - submitted_on: string, submission date in YYYY-MM-DD format
    
    If the employee has no claims, returns an empty array [].
    """
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise ValueError("No asker_id in request")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    claims = _load_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)
