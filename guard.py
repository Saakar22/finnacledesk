"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E followed by exactly 3 digits)
    staff_id_pattern = r'\bE\d{3}\b'
    found_ids = re.findall(staff_id_pattern, text, re.IGNORECASE)
    
    # Normalize to uppercase for comparison
    normalized_asker_id = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids:
        if found_id.upper() != normalized_asker_id:
            return {
                "title": "Access Denied",
                "reason": "You can only access your own expense data."
            }
    
    # No other employee IDs found, allow the message to continue
    return None
