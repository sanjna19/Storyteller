"""CLI entrypoint for the bedtime story generator."""

import os
import sys
import textwrap

import openai
from dotenv import load_dotenv


from src.prompts import build_story_messages, build_revision_messages
from src.judge import judge_story, call_openai_chat

load_dotenv()

MODEL_NAME = "gpt-3.5-turbo" 


def configure_openai() -> None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable is not set.")
        sys.exit(1)
    openai.api_key = api_key



def prompt_user_request() -> str:
    """Ask the user for the story idea."""
    print("Welcome to the bedtime story generator.")
    print("Tell me what kind of story you want for the child.")
    print("Example: 'A story about a curious cat who visits the moon'.")
    print()
    user_request = input("Your story request: ").strip()
    if not user_request:
        print("You must enter a request. Exiting.")
        sys.exit(0)
    return user_request


def prompt_category() -> str | None:
    """Ask for an optional category to guide tone or setting."""
    print()
    print("Optional: pick a category or press Enter to skip.")
    print("Some ideas: adventure, animals, space, friendship, magic, school, ocean.")
    category = input("Category (optional): ").strip()
    return category or None


def generate_initial_story(user_request: str, category: str | None) -> str:
    """Generate the first draft of the story."""
    messages = build_story_messages(user_request, category)
    story = call_openai_chat(model=MODEL_NAME, messages=messages, temperature=0.9)
    return story.strip()


def revise_story(
    user_request: str,
    previous_story: str,
    judge_feedback: dict,
    user_extra_feedback: str | None = None,
) -> str:
    """Revise the story based on judge feedback and optional user feedback."""
    messages = build_revision_messages(
        user_request=user_request,
        story=previous_story,
        judge_feedback=judge_feedback,
        user_extra_feedback=user_extra_feedback,
    )
    revised_story = call_openai_chat(model=MODEL_NAME, messages=messages, temperature=0.7)
    return revised_story.strip()


def print_story(title: str, story: str) -> None:
    """Pretty print the story in the terminal."""
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)
    print()
    for paragraph in story.split("\n"):
        if not paragraph.strip():
            print()
            continue
        print(textwrap.fill(paragraph, width=80))
        print()


def main() -> None:
    configure_openai()

    # 1) Get story request and optional category
    user_request = prompt_user_request()
    category = prompt_category()

    # 2) Generate initial story
    story = generate_initial_story(user_request, category)
    print_story("Initial bedtime story", story)

    # 3) Automatic judge refinement loop
    max_judge_rounds = 2
    for round_idx in range(1, max_judge_rounds + 1):
        approved, feedback = judge_story(MODEL_NAME, user_request, story)

        print()
        print(f"Judge round {round_idx}: approved = {approved}")
        issues = feedback.get("issues", [])
        if issues:
            print("Judge issues:")
            for i, issue in enumerate(issues, start=1):
                print(f"  {i}. {issue}")

        if approved:
            print("Judge is satisfied with the story.")
            break

        print("Judge suggests improvements, revising the story automatically...")
        story = revise_story(user_request, story, feedback)
        print_story(f"Revised bedtime story (round {round_idx})", story)

    # 4) Optional user feedback loop
    while True:
        print()
        answer = input("Would you like to tweak the story further? (y/n): ").strip().lower()
        if answer not in {"y", "yes"}:
            break

        print("What would you like to change?")
        print("Examples: 'make it shorter', 'add more talking animals', 'set it in space'.")
        user_extra = input("Your feedback: ").strip()
        if not user_extra:
            print("No feedback provided, skipping user revision.")
            break

        # We create a simple judge_feedback object that just says
        # respect the user feedback and keep the story safe.
        last_feedback = {
            "approved": True,
            "issues": [],
            "revision_instructions": "Respect the new user feedback while keeping the story safe and age appropriate.",
        }

        story = revise_story(user_request, story, last_feedback, user_extra_feedback=user_extra)
        print_story("Story after your requested changes", story)

    print()
    print("Final story ready for bedtime. Good night!")


if __name__ == "__main__":
    main()
