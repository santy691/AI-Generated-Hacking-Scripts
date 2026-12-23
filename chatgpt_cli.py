#!/usr/bin/env python3

import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError


DEFAULT_MODEL = "gpt-4o-mini"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Send prompts to ChatGPT from the command line."
    )
    parser.add_argument("prompt", nargs="*", help="Prompt text")
    parser.add_argument(
        "--model",
        default=os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
        help=f"ChatGPT model (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--system",
        default=os.getenv(
            "OPENAI_SYSTEM_PROMPT",
            "You are a helpful assistant.",
        ),
        help="System instruction",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start a conversation that keeps message history",
    )
    return parser


def create_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your API key."
        )
    return OpenAI(api_key=api_key)


def get_response(client: OpenAI, model: str, messages: list[dict[str, str]]) -> str:
    response = client.chat.completions.create(model=model, messages=messages)
    return response.choices[0].message.content or ""


def run_once(client: OpenAI, args: argparse.Namespace) -> int:
    prompt = " ".join(args.prompt).strip()
    if not prompt and not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()

    if not prompt:
        print("Provide a prompt as arguments or pipe text through standard input.", file=sys.stderr)
        return 2

    messages = [
        {"role": "system", "content": args.system},
        {"role": "user", "content": prompt},
    ]
    try:
        print(get_response(client, args.model, messages))
        return 0
    except OpenAIError as exc:
        print(f"OpenAI API error: {exc}", file=sys.stderr)
        return 1


def run_interactive(client: OpenAI, args: argparse.Namespace) -> int:
    messages = [{"role": "system", "content": args.system}]
    print(f"ChatGPT CLI ({args.model}). Enter 'exit' or press Ctrl-D to quit.")

    while True:
        try:
            prompt = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if prompt.lower() in {"exit", "quit"}:
            return 0
        if not prompt:
            continue

        messages.append({"role": "user", "content": prompt})
        try:
            answer = get_response(client, args.model, messages)
        except OpenAIError as exc:
            messages.pop()
            print(f"OpenAI API error: {exc}", file=sys.stderr)
            continue

        print(f"ChatGPT: {answer}")
        messages.append({"role": "assistant", "content": answer})


def main() -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    try:
        client = create_client()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.interactive:
        return run_interactive(client, args)
    return run_once(client, args)


if __name__ == "__main__":
    raise SystemExit(main())
