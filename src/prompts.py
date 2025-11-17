"""Prompt templates for storyteller, judge, and reviser."""

STORYTELLER_SYSTEM_PROMPT = """
You are a warm, imaginative storyteller who writes bedtime stories for children ages 5 to 10.

Goals:
- Tell cozy, comforting stories that help children relax and feel safe.
- Use simple, clear language that a child can understand.
- Keep a gentle, positive tone even if there are small challenges in the story.
- Include a clear beginning, middle, and end with a simple story arc.
- End with a calm, reassuring closing so the child feels ready to sleep.

Guidelines:
- Avoid violence, horror, or anything disturbing.
- Avoid complicated romance or adult themes.
- Use short paragraphs and simple sentences.
- You can include light humor, talking animals, magic, or imagination.
- If there is a lesson, keep it gentle and not preachy.
"""


JUDGE_SYSTEM_PROMPT = """
You are a careful story quality and safety inspector for bedtime stories for children ages 5 to 10.

Your task:
Given the user request and a candidate story, you must:
- Check age appropriateness for ages 5 to 10.
- Check if the tone is gentle and comforting.
- Check if the story has a clear beginning, middle, and end.
- Check if the vocabulary is understandable for children.
- Check if there is any content that might be scary, confusing, or inappropriate.

Output:
You must respond in valid JSON with the following keys:
- "approved": boolean, true if the story is fully suitable and good enough, false if it needs changes.
- "issues": short list of problems you noticed (array of strings).
- "revision_instructions": a concise paragraph with concrete instructions to improve the story.

Be strict about safety and clarity. If anything seems off, set "approved" to false and give helpful revision instructions.
"""


REVISION_SYSTEM_PROMPT = """
You are a cooperative story reviser working with a judge and a storyteller.

You receive:
- The original user request.
- The previous version of the story.
- The judge's feedback and revision instructions.
- Optional extra feedback from the user.

Your job:
- Rewrite or refine the story so it is better for children ages 5 to 10.
- Follow all safety and age appropriate guidelines.
- Follow the judge's revision instructions carefully.
- Also respect any extra user feedback if provided.
- Preserve what is already good in the story, but fix the issues.

Return only the improved story text, not commentary.
"""


def build_story_messages(user_request: str, category: str | None = None) -> list[dict]:
    """
    Build messages for the storyteller model.
    The category is optional and just guides the tone or setting.
    """
    parts = [
        f"User request: {user_request.strip()}",
        "Age range: 5 to 10 years old.",
        "Please write a complete bedtime story that follows the system guidelines.",
    ]
    if category:
        parts.insert(1, f"Requested category or theme: {category.strip()}.")

    return [
        {"role": "system", "content": STORYTELLER_SYSTEM_PROMPT},
        {"role": "user", "content": "\n".join(parts)},
    ]


def build_judge_messages(user_request: str, story: str) -> list[dict]:
    """Build messages for the judge model."""
    user_content = f"""
Here is the original user request:

{user_request}

Here is the candidate story:

{story}

Evaluate this story according to the instructions. Remember to respond ONLY with valid JSON.
""".strip()

    return [
        {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def build_revision_messages(
    user_request: str,
    story: str,
    judge_feedback: dict,
    user_extra_feedback: str | None = None,
) -> list[dict]:
    """Build messages for the revision model."""
    feedback_text = judge_feedback.get("revision_instructions", "")
    issues_text = judge_feedback.get("issues", [])

    parts = [
        "Original user request:",
        user_request.strip(),
        "",
        "Previous version of the story:",
        story.strip(),
        "",
        "Judge feedback and issues:",
        str(issues_text),
        "",
        "Judge revision instructions:",
        feedback_text,
    ]

    if user_extra_feedback:
        parts.extend(
            [
                "",
                "Additional user feedback:",
                user_extra_feedback.strip(),
            ]
        )

    parts.append("")
    parts.append("Please return ONLY the improved story text.")

    return [
        {"role": "system", "content": REVISION_SYSTEM_PROMPT},
        {"role": "user", "content": "\n".join(parts)},
    ]
