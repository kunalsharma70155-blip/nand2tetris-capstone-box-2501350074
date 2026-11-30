"""Tiny Hack CPU emulator, used only to self-test the assembler and Box.asm."""
SCREEN, KBD = 16384, 24576


class Hack:
    def __init__(self, hack_lines):
        self.rom = [int(l, 2) for l in hack_lines if l.strip()]
        self.ram = [0] * 32768
        self.a = self.d = self.pc = 0

    def run(self, steps):
        for _ in range(steps):
            if self.pc >= len(self.rom):
                break
            i = self.rom[self.pc]
            old_a = self.a
            if not i & 0x8000:                      # A-instruction
                self.a = i
                self.pc += 1
                continue
            y = self.ram[old_a] if i & 0x1000 else old_a
            x = self.d
            if i & 0x800: x = 0
            if i & 0x400: x = ~x & 0xFFFF
            if i & 0x200: y = 0
            if i & 0x100: y = ~y & 0xFFFF
            o = (x + y) & 0xFFFF if i & 0x80 else x & y
            if i & 0x40: o = ~o & 0xFFFF
            s = o - 0x10000 if o & 0x8000 else o
            if i & 0x8: self.ram[old_a] = o
            if i & 0x20: self.a = o
            if i & 0x10: self.d = o
            jump = (i & 4 and s < 0) or (i & 2 and s == 0) or (i & 1 and s > 0)
            self.pc = old_a if jump else self.pc + 1
