import argparse
import json
import sys

from .processor import MeetingAssistant


def run_process(args: argparse.Namespace) -> None:
    chunk = args.text
    if args.stdin:
        chunk = sys.stdin.read().strip()

    if not chunk:
        raise SystemExit("Provide --text or --stdin with transcript input")

    assistant = MeetingAssistant(model=args.model, max_output_tokens=args.max_output_tokens)
    result = assistant.process(text=chunk, context=args.context)
    print(json.dumps(result, ensure_ascii=False))


def run_server(args: argparse.Namespace) -> None:
    import uvicorn

    uvicorn.run(
        "meeting_assistant.web_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Real-time AI Meeting Assistant")
    subparsers = parser.add_subparsers(dest="command", required=True)

    process_parser = subparsers.add_parser("process", help="Process a transcript chunk")
    process_parser.add_argument("--context", default="", help="Previous context (last 5 cleaned sentences)")
    process_parser.add_argument("--text", help="Current transcript chunk")
    process_parser.add_argument("--stdin", action="store_true", help="Read transcript chunk from stdin")
    process_parser.add_argument("--model", default="gpt-4.1-mini", help="OpenAI model name")
    process_parser.add_argument("--max-output-tokens", default=220, type=int, help="Max output tokens")
    process_parser.set_defaults(func=run_process)

    server_parser = subparsers.add_parser("serve", help="Run multi-client web server")
    server_parser.add_argument("--host", default="0.0.0.0")
    server_parser.add_argument("--port", default=8000, type=int)
    server_parser.add_argument("--reload", action="store_true")
    server_parser.set_defaults(func=run_server)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
