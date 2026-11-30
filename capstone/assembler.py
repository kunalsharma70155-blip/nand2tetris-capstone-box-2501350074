#!/usr/bin/env python3
"""
Hack assembler  -  Kunal Sharma, Roll No 2501350074, K = 74

Usage:  python assembler.py Prog.asm [-o Prog.hack]

Pass 1: strip comments/blank lines, record every (LABEL) -> ROM address.
Pass 2: translate each instruction to 16 bits; new variables get RAM 16, 17, ...

Extra feature (K mod 3 = 2):  print a WARNING if the same label is written twice.
(The first definition is kept; the later one is ignored.)
Bad lines are also reported with their line number instead of crashing.
"""
import re
import sys

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
PREDEFINED.update({f"R{i}": i for i in range(16)})

_comp_a0 = {
    "0": "101010", "1": "111111", "-1": "111010",
    "D": "001100", "A": "110000", "!D": "001101", "!A": "110001",
    "-D": "001111", "-A": "110011", "D+1": "011111", "A+1": "110111",
    "D-1": "001110", "A-1": "110010", "D+A": "000010", "D-A": "010011",
    "A-D": "000111", "D&A": "000000", "D|A": "010101",
}
COMP = {k: "0" + v for k, v in _comp_a0.items()}
for k, v in _comp_a0.items():              # same ops using M instead of A -> a-bit = 1
    if "A" in k:
        COMP[k.replace("A", "M")] = "1" + v

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


class AsmError(Exception):
    pass


def clean(line):
    """Remove comment and ALL whitespace."""
    return re.sub(r"\s+", "", line.split("//", 1)[0])


def comp_bits(c):
    if c in COMP:
        return COMP[c]
    for op in "+&|":                        # allow A+D, M&D ... (commutative)
        if op in c:
            left, right = c.split(op, 1)
            swapped = right + op + left
            if swapped in COMP:
                return COMP[swapped]
    raise AsmError(f"invalid computation '{c}'")


def dest_bits(d):
    if len(set(d)) != len(d) or any(ch not in "ADM" for ch in d):
        raise AsmError(f"invalid destination '{d}'")
    return "".join("1" if ch in d else "0" for ch in "ADM")


def assemble(lines):
    symbols = dict(PREDEFINED)
    label_line = {}
    warnings = []
    program = []                            # (source line number, text)

    # ---------- first pass ----------
    rom = 0
    for num, raw in enumerate(lines, 1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith("("):
            if not text.endswith(")") or not SYMBOL_RE.match(text[1:-1]):
                raise AsmError(f"Line {num}: invalid label '{text}'")
            name = text[1:-1]
            if name in label_line:          # <-- extra feature for K mod 3 == 2
                warnings.append(
                    f"Warning: line {num}: label '{name}' already defined on "
                    f"line {label_line[name]} (keeping the first definition)")
                continue
            if name in PREDEFINED:
                raise AsmError(f"Line {num}: '{name}' is a reserved symbol")
            label_line[name] = num
            symbols[name] = rom
        else:
            program.append((num, text))
            rom += 1

    # ---------- second pass ----------
    next_var = 16
    out = []
    for num, text in program:
        try:
            if text.startswith("@"):
                sym = text[1:]
                if sym == "":
                    raise AsmError("empty A-instruction")
                if sym.isdigit():
                    value = int(sym)
                    if value > 32767:
                        raise AsmError(f"constant {value} too large (max 32767)")
                elif SYMBOL_RE.match(sym):
                    if sym not in symbols:
                        symbols[sym] = next_var
                        next_var += 1
                    value = symbols[sym]
                else:
                    raise AsmError(f"invalid symbol '{sym}'")
                out.append(format(value, "016b"))
            else:
                dest, jump = "", ""
                body = text
                if "=" in body:
                    dest, body = body.split("=", 1)
                if ";" in body:
                    body, jump = body.split(";", 1)
                if jump not in JUMP:
                    raise AsmError(f"invalid jump '{jump}'")
                out.append("111" + comp_bits(body) + dest_bits(dest) + JUMP[jump])
        except AsmError as e:
            raise AsmError(f"Line {num}: invalid instruction - {e}  ->  '{text}'")
    return out, warnings


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 1
    src = argv[1]
    dst = src.rsplit(".", 1)[0] + ".hack"
    if "-o" in argv:
        dst = argv[argv.index("-o") + 1]
    try:
        with open(src) as f:
            lines = f.read().splitlines()
        binary, warnings = assemble(lines)
    except OSError as e:
        print(f"Error: cannot read '{src}': {e}")
        return 1
    except AsmError as e:
        print(f"Error: {e}")
        return 1
    for w in warnings:
        print(w, file=sys.stderr)
    with open(dst, "w", newline="\n") as f:
        f.write("\n".join(binary) + "\n")
    print(f"Assembled {len(binary)} instructions: {src} -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
