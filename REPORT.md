# Capstone Report (3-4 pages) - fill in screenshots, export to PDF, upload on ZOSIMA

**Name:** Kunal Sharma  **Roll No.:** 2501350074  **K = 74**

**Box size:** 20 rows tall x 48 pixels wide (3 words), starts at row 74
(first word RAM[18752] = SCREEN + 32*74).  K mod 3 = 2, K mod 4 = 2.

## 1. Part A - Computer
Screenshots: CPU.tst / Memory.tst / ComputerAdd.tst / ComputerMax.tst / ComputerRect.tst
(note any built-in chip used instead of your own: ______ )

## 2. Part B - Assembler
Two passes, symbol table (predefined, labels, variables from 16).
Output compared with the official assembler on Add, Max, Rect, Pong: ______
Extra feature (K mod 3 = 2): duplicate-label warning - screenshot of DupLabel.asm.

## 3. Part C - Box
Screenshot of the box in the CPU Emulator (built with my assembler).
Logic: read KBD -> color = -1 (key) or 0 (no key) -> write 3 words x 20 rows, row step +32.

## 4. One mistake I fixed
(Write 1 paragraph, e.g.: In Memory.hdl, writing to address 24576 (keyboard) also wrote
to Screen[0] because I only checked address[14]. I fixed it by enabling the screen only when
address[13] = 0.  / or your own real mistake from testing.)

---
Extra evidence in the repo: `capstone/screenshots/` (self-tests, assembler output,
duplicate-label warning, box with key pressed / released).
