"""Judge module that calls the LLM to evaluate stories."""

import json
from typing import Any, Dict, Tuple

import openai

from src.prompts import build_judge_messages


def call_openai_chat(model: str, messages: list[dict], temperature: float = 0.3) -> str:
    """
    Simple wrapper around ChatCompletion for reuse.

    Assumes the classic openai.ChatCompletion API.
    """
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return response["choices"][0]["message"]["content"]


def parse_judge_json(raw_content: str) -> Dict[str, Any]:
    """
    Try to parse the judge's JSON response safely.
    If there is extra text, attempt to extract the JSON object.

    If parsing fails, return a conservative "needs revision" structure.
    """
    raw_content = raw_content.strip()

    # First attempt: direct JSON
    try:
        return json.loads(raw_content)
    except json.JSONDecodeError:
        pass

    # Try to find a JSON object inside the text
    start = raw_content.find("{")
    end = raw_content.rfind("}")
    if start != -1 and end != -1 and end > start:
        snippet = raw_content[start : end + 1]
        try:
            return json.loads(snippet)
        except json.JSONDecodeError:
            pass

    # Fallback if everything fails
    return {
        "approved": False,
        "issues": ["Judge response was not valid JSON."],
        "revision_instructions": "Rewrite the story to be clearly safe, simple, and age appropriate for children 5 to 10.",
    }


def judge_story(model: str, user_request: str, story: str) -> Tuple[bool, Dict[str, Any]]:
    """
    Ask the LLM judge to evaluate the story.

    Returns:
        approved (bool), feedback (dict)
    """
    messages = build_judge_messages(user_request, story)
    raw_content = call_openai_chat(model=model, messages=messages, temperature=0.0)
    feedback = parse_judge_json(raw_content)

    approved = bool(feedback.get("approved", False))
    return approved, feedback
