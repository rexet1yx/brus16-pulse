"""Three instruction sets. Layout: opcode, bytes, operand widths."""
import argparse
import csv
import json
from pathlib import Path

ISA = {
    1: {'load': (26,6,7,27), 'read': (46,6,7,7),
        'write': (49,6,15,7,7), 'abs': (59,6,7,7)},
    2: {'load': (24,2,8), 'read': (46,5,31),
        'write': (38,1), 'pow': (61,4,11,11)},
    3: {'load': (143,5,31), 'read': (227,3,11),
        'write': (251,5,31), 'sgn': (48,5,31)}
}

def parse(machine, source):
    if machine == 1:
        rows = [s.replace(',', ' ').split() for line in source.splitlines()
                if (s := line.partition(';')[0].strip())]
    elif machine == 2:
        rows = json.loads(source)
    else:
        rows = csv.reader(source.splitlines(), skipinitialspace=True)
    for row in rows:
        if not row:
            continue
        name = row[0].lower()
        op, _, *widths = ISA[machine][name]
        args = [int(str(x)) for x in row[1:]]
        if len(widths) != len(args):
            raise ValueError(row)
        for i, (x, bits) in enumerate(zip(args, widths)):
            signed = name == 'load' and i == len(args)-1 and machine != 2
            if not (-(1 << (bits-1)) if signed else 0) <= x < (1 << (bits-int(signed))):
                raise ValueError(row)
        yield (op, *args)

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('machine', type=int, choices=ISA)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--test', action='store_true')
    a = cli.parse_args()
    code = list(parse(a.machine, a.source.read_text(encoding='utf-8-sig')))
    if a.test:
        for row in code:
            print(', '.join(f'{k}={v}' for k,v in zip('ABCD',row)))
    from codec import encode
    data=b"".join(encode(a.machine,r) for r in code)
    a.output.write_bytes(data)
    if a.test:
        for r in code:
            print(", ".join(f"0x{x:02X}" for x in encode(a.machine,r)))
    print(len(data),"bytes")

