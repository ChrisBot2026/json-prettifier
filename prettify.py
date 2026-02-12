#!/usr/bin/env python3
"""
JSON Prettifier CLI
Pretty-print JSON files with color syntax highlighting
"""

import json
import sys
import argparse
from pathlib import Path


# ANSI color codes
class Colors:
    RESET = '\033[0m'
    KEY = '\033[94m'      # Blue
    STRING = '\033[92m'   # Green
    NUMBER = '\033[93m'   # Yellow
    BOOL = '\033[95m'     # Magenta
    NULL = '\033[91m'     # Red
    BRACKET = '\033[90m'  # Gray


def colorize_json(obj, indent=0):
    """Recursively colorize JSON output"""
    spaces = '  ' * indent
    
    if isinstance(obj, dict):
        if not obj:
            return f"{Colors.BRACKET}{{}}{Colors.RESET}"
        
        lines = [f"{Colors.BRACKET}{{{Colors.RESET}"]
        items = list(obj.items())
        for i, (key, value) in enumerate(items):
            comma = ',' if i < len(items) - 1 else ''
            colored_value = colorize_json(value, indent + 1)
            lines.append(f"{spaces}  {Colors.KEY}\"{key}\"{Colors.RESET}: {colored_value}{comma}")
        lines.append(f"{spaces}{Colors.BRACKET}}}{Colors.RESET}")
        return '\n'.join(lines)
    
    elif isinstance(obj, list):
        if not obj:
            return f"{Colors.BRACKET}[]{Colors.RESET}"
        
        lines = [f"{Colors.BRACKET}[{Colors.RESET}"]
        for i, item in enumerate(obj):
            comma = ',' if i < len(obj) - 1 else ''
            colored_item = colorize_json(item, indent + 1)
            lines.append(f"{spaces}  {colored_item}{comma}")
        lines.append(f"{spaces}{Colors.BRACKET}]{Colors.RESET}")
        return '\n'.join(lines)
    
    elif isinstance(obj, str):
        return f"{Colors.STRING}\"{obj}\"{Colors.RESET}"
    elif isinstance(obj, bool):
        return f"{Colors.BOOL}{str(obj).lower()}{Colors.RESET}"
    elif obj is None:
        return f"{Colors.NULL}null{Colors.RESET}"
    elif isinstance(obj, (int, float)):
        return f"{Colors.NUMBER}{obj}{Colors.RESET}"
    
    return str(obj)


def prettify(data, compact=False, color=True):
    """Prettify JSON data"""
    if compact:
        return json.dumps(data, separators=(',', ':'))
    
    if color and sys.stdout.isatty():
        return colorize_json(data)
    else:
        return json.dumps(data, indent=2)


def main():
    parser = argparse.ArgumentParser(
        description='Pretty-print JSON files with color syntax highlighting',
        epilog='Examples:\n'
               '  prettify data.json\n'
               '  cat data.json | prettify\n'
               '  prettify --compact data.json',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('file', nargs='?', help='JSON file to prettify (use - or omit for stdin)')
    parser.add_argument('--compact', '-c', action='store_true', help='Output compact JSON')
    parser.add_argument('--no-color', action='store_true', help='Disable color output')
    
    args = parser.parse_args()
    
    try:
        # Read input
        if args.file and args.file != '-':
            file_path = Path(args.file)
            if not file_path.exists():
                print(f"Error: File not found: {args.file}", file=sys.stderr)
                sys.exit(1)
            with open(file_path) as f:
                data = json.load(f)
        else:
            # Read from stdin
            if sys.stdin.isatty():
                print("Error: No input provided. Use 'prettify <file>' or pipe JSON to stdin", file=sys.stderr)
                sys.exit(1)
            data = json.load(sys.stdin)
        
        # Output
        output = prettify(data, compact=args.compact, color=not args.no_color)
        print(output)
    
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
