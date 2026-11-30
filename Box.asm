// Box.asm  -  Kunal Sharma, Roll 2501350074, K = 74
// While ANY key is pressed a black box is drawn; when released it is erased.
//   start row   = K            = 74
//   height      = 20 rows
//   width       = 16*((K mod 4)+1) = 16*(2+1) = 48 pixels = 3 words
//   first word  = SCREEN + 32*74 = 16384 + 2368 = 18752
// Variables: color (RAM16), addr (RAM17), rows (RAM18)

(MAIN)
    @KBD
    D=M
    @PRESSED
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white (erase)
    @DRAW
    0;JMP
(PRESSED)
    @color
    M=-1            // all 16 bits = 1 -> black
(DRAW)
    @18752          // SCREEN + 32*74
    D=A
    @addr
    M=D
    @20             // 20 rows
    D=A
    @rows
    M=D
(ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // word 0 (16 px)
    A=A+1
    M=D             // word 1 (16 px)
    A=A+1
    M=D             // word 2 (16 px)  -> 48 px total
    @32
    D=A
    @addr
    M=D+M           // next screen row
    @rows
    M=M-1
    D=M
    @ROW
    D;JGT
    @MAIN
    0;JMP
