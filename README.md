# Capstone Project - Make the Computer Draw a Box

| | |
|---|---|
| **Name** | Kunal Sharma |
| **Roll No.** | 2501350074 |
| **K** (last two digits) | **74** |
| **K mod 3** | 2 -> extra assembler feature: *warn if the same label is written twice* |
| **K mod 4** | 2 -> box width = 16 x (2+1) = **48 pixels (3 words)** |
| **Box** | starts at row 74, 20 rows tall, from the left edge |
| First word address | SCREEN + 32*74 = 16384 + 2368 = **18752** |

## Layout
```
capstone/
  hdl/   CPU.hdl  Memory.hdl  Computer.hdl          (Part A)
  assembler.py                                      (Part B)
  asm/   Box.asm  Box.hack                          (Part C)
         Add.asm Max.asm Rect.asm (+ .hack)         (assembler tests)
         DupLabel.asm BadLine.asm                   (extra-feature tests)
  tests/ verify.py  hack_emulator.py                (self-test)
         make_screenshots.py                        (regenerates screenshots/)
  screenshots/ 01..06 .png                          (outputs: tests, assembler, box)
REPORT.md                                           (report outline for ZOSIMA)
push.ps1                                            (creates GitHub repo + pushes)
```

## Part A - Computer (nand2tetris Hardware Simulator)
Copy `capstone/hdl/*.hdl` into your project folder (next to your lab chips) and load
`CPU.tst`, `Memory.tst`, `ComputerAdd.tst`, `ComputerMax.tst`, `ComputerRect.tst`
from the official nand2tetris `projects/` folder. Take one screenshot of each result.
These HDL files use the built-in `ALU`, `ARegister`, `DRegister`, `PC`, `RAM16K`,
`Screen`, `Keyboard`, `ROM32K`; replace them with your own lab chips if they work
(otherwise keep the built-in and say so in the report).

## Part B - Assembler
```
python capstone/assembler.py capstone/asm/Box.asm        # writes Box.hack
```
Pass 1 removes comments/blank lines and records `(LABEL)` addresses; pass 2 converts to
16 bits, giving new variables RAM 16, 17, 18, ...
Extra feature (K mod 3 = 2): duplicate labels print
`Warning: line 5: label 'LOOP' already defined on line 2 ...` (first definition is kept).
Bad lines print `Line N: invalid instruction ...` instead of crashing.

Compare with the official assembler on `Add.asm`, `Max.asm`, `Rect.asm`, `Pong.asm`
(Pong.asm is in the official nand2tetris `projects/06` folder; not copied here).

## Part C - Box
Load `capstone/asm/Box.hack` in the **CPU Emulator**, set *Animate: No change / Fast*,
click a key in the keyboard area -> black box appears (row 74, 48x20 px); release -> it disappears.

## Self-test
```
python capstone/tests/verify.py
```

## Screenshots (capstone/screenshots/)
| File | Shows |
|---|---|
| 01_self_tests.png | all assembler + Box tests passing |
| 02_assembler_output.png | assembler run on Add/Max/Rect/Box and the start of Box.hack |
| 03_extra_feature_duplicate_label.png | K mod 3 = 2 duplicate-label warning + bad-line error |
| 04/05/06_box_*.png | Box with no key / key pressed / key released |

These come from my Python emulator, not the nand2tetris tools. For the report, take
the real screenshots of the official Hardware Simulator tests (Part A) and the CPU Emulator box (Part C).
