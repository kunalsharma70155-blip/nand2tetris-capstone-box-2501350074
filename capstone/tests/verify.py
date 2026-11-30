#!/usr/bin/env python3
"""Self-test: assembler output + Box behaviour. Run:  python tests/verify.py"""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import assembler
from hack_emulator import Hack, SCREEN, KBD

fails = 0
def check(name, cond):
    global fails
    print(("  PASS  " if cond else "  FAIL  ") + name)
    fails += 0 if cond else 1

def asm(name):
    with open(os.path.join(ROOT, "asm", name)) as f:
        return assembler.assemble(f.read().splitlines())

print("Assembler tests")
out, _ = asm("Add.asm")
check("Add.hack matches official output",
      out == ["0000000000000010", "1110110000010000", "0000000000000011",
              "1110000010010000", "0000000000000000", "1110001100001000"])

out, _ = asm("Max.asm")
for r0, r1 in [(3, 7), (9, 2), (5, 5), (0, 0)]:
    cpu = Hack(out); cpu.ram[0], cpu.ram[1] = r0, r1; cpu.run(100)
    check(f"Max({r0},{r1}) = {max(r0, r1)}", cpu.ram[2] == max(r0, r1))

out, _ = asm("Rect.asm")
cpu = Hack(out); cpu.ram[0] = 5; cpu.run(2000)
check("Rect draws 5 rows of 16px at top-left",
      all(cpu.ram[SCREEN + 32 * r] == 0xFFFF for r in range(5)) and cpu.ram[SCREEN + 32 * 5] == 0)

out, _ = asm("Add.asm")
cpu = Hack(out); cpu.run(10)
check("Add computes RAM[0] = 5", cpu.ram[0] == 5)

_, warns = asm("DupLabel.asm")
check("Duplicate label gives a warning (K mod 3 = 2)", len(warns) == 1 and "LOOP" in warns[0])
print("     ->", warns[0] if warns else "")

try:
    asm("BadLine.asm"); check("Bad line reports an error", False)
except assembler.AsmError as e:
    check("Bad line reports line number, no crash", str(e).startswith("Line 3"))

print("Box test (K = 74 -> row 74, 20 rows, 48 px wide)")
box, _ = asm("Box.asm")
K, H, W = 74, 20, 3
cpu = Hack(box)
cpu.ram[KBD] = 0; cpu.run(3000)
check("No key: screen is blank", not any(cpu.ram[SCREEN:KBD]))
cpu.ram[KBD] = 75; cpu.run(3000)                 # any key code
for_box = {SCREEN + 32 * r + w for r in range(K, K + H) for w in range(W)}
check("Key down: exactly the 3x20 words are black",
      all(cpu.ram[a] == 0xFFFF for a in for_box) and
      all(cpu.ram[a] == 0 for a in range(SCREEN, KBD) if a not in for_box))
cpu.ram[KBD] = 0; cpu.run(3000)
check("Key released: box disappears", not any(cpu.ram[SCREEN:KBD]))
print("     variables: color=RAM16, addr=RAM17, rows=RAM18")

print("\nALL TESTS PASSED" if not fails else f"\n{fails} TEST(S) FAILED")
sys.exit(1 if fails else 0)
