#!/usr/bin/env python3
"""argparse_gen - Generate Python argparse boilerplate from a spec."""
import sys, json

def generate(spec):
    name = spec.get('name', 'tool')
    desc = spec.get('description', 'A CLI tool.')
    args_spec = spec.get('arguments', [])
    
    lines = [
        '#!/usr/bin/env python3',
        f'"""{ name} - {desc}"""',
        'import argparse',
        '',
        'def main():',
        f'    parser = argparse.ArgumentParser(description="{desc}")',
    ]
    for arg in args_spec:
        flags = arg.get('flags', [arg.get('name', '--flag')])
        opts = []
        if 'type' in arg: opts.append(f"type={arg['type']}")
        if 'default' in arg: opts.append(f"default={repr(arg['default'])}")
        if 'help' in arg: opts.append(f"help={repr(arg['help'])}")
        if 'required' in arg: opts.append(f"required={arg['required']}")
        if 'action' in arg: opts.append(f"action={repr(arg['action'])}")
        if 'choices' in arg: opts.append(f"choices={arg['choices']}")
        flags_str = ', '.join(repr(f) for f in flags)
        opts_str = ', '.join(opts)
        lines.append(f"    parser.add_argument({flags_str}, {opts_str})")
    
    lines.extend([
        '    args = parser.parse_args()',
        '    print(args)',
        '',
        'if __name__ == "__main__":',
        '    main()',
    ])
    return '\n'.join(lines)

def quick(name, *flags):
    lines = [
        f'#!/usr/bin/env python3\n"""{name}"""\nimport argparse\n\ndef main():\n    p = argparse.ArgumentParser()',
    ]
    for f in flags:
        lines.append(f'    p.add_argument("{f}")')
    lines.append('    args = p.parse_args()\n    print(args)\n\nif __name__ == "__main__":\n    main()')
    return '\n'.join(lines)

def main():
    args = sys.argv[1:]
    if not args or '-h' in args:
        print("Usage:\n  argparse_gen.py SPEC.json [-o FILE]\n  argparse_gen.py quick NAME --flag1 --flag2"); return
    if args[0] == 'quick':
        print(quick(args[1], *args[2:]))
    else:
        spec = json.loads(open(args[0]).read())
        code = generate(spec)
        if '-o' in args:
            with open(args[args.index('-o')+1], 'w') as f: f.write(code)
        else: print(code)

if __name__ == '__main__': main()
