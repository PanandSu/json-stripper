import sys
import re
import json
import argparse
from json_stripper import strip_json_file

VERSION = "v11"

_ANSI_THEMES = {
    "cyan": "96",
    "green": "92",
    "yellow": "93",
    "blue": "94",
    "magenta": "95",
    "red": "91",
    "white": "97",
}


def colorize_keys(text: str, theme: str = "cyan") -> str:
    code = _ANSI_THEMES.get(theme, _ANSI_THEMES["cyan"])
    return re.sub(
        r'"[^"]*"',
        lambda m: f"\033[{code}m{m.group()}\033[0m",
        text,
    )


def _should_colorize(args, argv) -> bool:
    if args.color == "always":
        return True
    if args.color == "never":
        return False
    return sys.stdout.isatty()


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="json-stripper",
        description="Parse a JSON/JSONL file into a jq-keys-style key tree (keep keys, remove values).\n"
        "Format is detected by content, not by file extension.",
        epilog="Examples:\n"
        "  json-stripper data.json\n"
        "  json-stripper data.jsonl -o output.txt\n"
        "  json-stripper --version\n"
        "  json-stripper data --color-theme green\n"
        "  json-stripper data.log --color=always --color-theme=magenta | less -R",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=str,
        help="Path to input file (JSON or JSONL content, detected automatically)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Write output to file instead of stdout",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show version information and exit",
    )
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="When to colorize keys: auto (default, color if terminal), always, never",
    )
    parser.add_argument(
        "--no-color",
        action="store_const",
        dest="color",
        const="never",
        help="Alias for --color=never",
    )
    _BLOCK = "\u25a0"
    theme_help = (
        "Color theme for keys: "
        + ", ".join(
            f"{name}(\033[{code}m{_BLOCK}\033[0m)" for name, code in _ANSI_THEMES.items()
        )
        + f" (default: cyan(\033[96m{_BLOCK}\033[0m))"
    )
    parser.add_argument(
        "--color-theme",
        choices=list(_ANSI_THEMES.keys()),
        default="cyan",
        help=theme_help,
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if args.version:
        print(f"json-stripper {VERSION}")
        return 0

    if args.input is None:
        print("Error: the following arguments are required: input", file=sys.stderr)
        return 2

    try:
        result = strip_json_file(args.input, args.output)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: invalid JSON: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if not args.output:
        if _should_colorize(args, argv):
            result = colorize_keys(result, args.color_theme)
        print(result)

    return 0


if __name__ == "__main__":
    sys.exit(main())
