#!/usr/bin/env python3
"""argparse_gen - Generate argparse boilerplate from a spec.

One file. Zero deps. Bootstrap CLIs fast.

Usage:
  argparse_gen.py "name:myapp desc:'My cool app' args:input,output flags:verbose,debug,json opts:format:str:pretty,indent:int:2"
  argparse_gen.py --interactive     → guided CLI builder
  argparse_gen.py --template basic  → starter template
"""

import argparse
import sys
import textwrap


TEMPLATES = {
    "basic": '''#!/usr/bin/env python3
"""{{name}} - {{desc}}"""

import argparse
import sys


def main():
    p = argparse.ArgumentParser(description="{{desc}}")
    p.add_argument("input", help="Input file")
    p.add_argument("-o", "--output", help="Output file")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()
    
    # TODO: implement
    print(f"Processing {args.input}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
    "subcommands": '''#!/usr/bin/env python3
"""{{name}} - {{desc}}"""

import argparse
import sys


def cmd_run(args):
    print(f"Running with {args}")
    return 0


def cmd_status(args):
    print("Status: OK")
    return 0


def main():
    p = argparse.ArgumentParser(description="{{desc}}")
    sub = p.add_subparsers(dest="cmd")
    
    s = sub.add_parser("run", help="Run the thing")
    s.add_argument("target", help="Target to run")
    s.add_argument("-n", "--count", type=int, default=1)
    s.set_defaults(func=cmd_run)
    
    s = sub.add_parser("status", help="Show status")
    s.set_defaults(func=cmd_status)
    
    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return 1
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
''',
    "fileprocessor": '''#!/usr/bin/env python3
"""{{name}} - {{desc}}"""

import argparse
import json
import sys


def process(data: str, args) -> str:
    # TODO: implement processing
    return data


def main():
    p = argparse.ArgumentParser(description="{{desc}}")
    p.add_argument("file", nargs="?", help="Input file (or stdin)")
    p.add_argument("-o", "--output", help="Output file (or stdout)")
    p.add_argument("--json", action="store_true", help="JSON output")
    args = p.parse_args()
    
    if args.file and args.file != "-":
        with open(args.file) as f:
            data = f.read()
    else:
        data = sys.stdin.read()
    
    result = process(data, args)
    
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
    else:
        print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
}


def parse_spec(spec: str) -> dict:
    result = {"name": "mytool", "desc": "A CLI tool", "args": [], "flags": [], "opts": []}
    parts = spec.split()
    for part in parts:
        if ":" not in part:
            continue
        key, val = part.split(":", 1)
        val = val.strip("'\"")
        if key == "name":
            result["name"] = val
        elif key == "desc":
            result["desc"] = val
        elif key == "args":
            result["args"] = val.split(",")
        elif key == "flags":
            result["flags"] = val.split(",")
        elif key == "opts":
            for opt in val.split(","):
                optparts = opt.split(":")
                name = optparts[0]
                typ = optparts[1] if len(optparts) > 1 else "str"
                default = optparts[2] if len(optparts) > 2 else None
                result["opts"].append({"name": name, "type": typ, "default": default})
    return result


def generate(spec: dict) -> str:
    lines = [
        f'#!/usr/bin/env python3',
        f'"""{spec["name"]} - {spec["desc"]}"""',
        '',
        'import argparse',
        'import sys',
        '',
        '',
        'def main():',
        f'    p = argparse.ArgumentParser(description="{spec["desc"]}")',
    ]
    for arg in spec["args"]:
        lines.append(f'    p.add_argument("{arg}", help="{arg.title()}")')
    for flag in spec["flags"]:
        short = f'-{flag[0]}' if not any(f2[0] == flag[0] for f2 in spec["flags"] if f2 != flag) else ''
        short_part = f'"{short}", ' if short else ''
        lines.append(f'    p.add_argument({short_part}"--{flag}", action="store_true")')
    for opt in spec["opts"]:
        typ = opt["type"]
        default = opt["default"]
        default_str = f', default={repr(default)}' if default else ''
        type_str = f', type={typ}' if typ != "str" else ''
        lines.append(f'    p.add_argument("--{opt["name"]}"{type_str}{default_str})')
    lines += [
        '    args = p.parse_args()',
        '',
        '    # TODO: implement',
        '    print(args)',
        '    return 0',
        '',
        '',
        'if __name__ == "__main__":',
        '    sys.exit(main())',
        '',
    ]
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="Generate argparse boilerplate")
    p.add_argument("spec", nargs="?", help="Spec string: name:myapp args:a,b flags:v opts:n:int:5")
    p.add_argument("--template", "-t", choices=list(TEMPLATES.keys()), help="Use a starter template")
    p.add_argument("--name", default="mytool")
    p.add_argument("--desc", default="A CLI tool")
    args = p.parse_args()

    if args.template:
        code = TEMPLATES[args.template].replace("{{name}}", args.name).replace("{{desc}}", args.desc)
        print(code)
        return 0

    if not args.spec:
        p.print_help()
        print("\nTemplates: basic, subcommands, fileprocessor")
        print('Example: argparse_gen.py "name:myapp args:input flags:verbose opts:format:str:json"')
        return 1

    spec = parse_spec(args.spec)
    print(generate(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main())
