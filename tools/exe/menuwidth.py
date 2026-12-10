"""Machine code for centring choice/menu items (BOOT.BIN module 0x55658, the call at 0x557ec).

The game centres each item from the string's byte count (size * bytes / 2). This routine takes that call's place and
returns the string's drawn width in layout units instead (patch_eboot.py drops the caller's halving and multiply): ASCII
uses the proportional pixel table, a Shift-JIS pair counts as one full-width cell, half-width kana as half. It reads the
font size from the caller's object ($fp + 0x8c). Position independent: the table address comes from `bal`.
"""

import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
WIDTHS = json.loads((HERE.parent / 'text' / 'widths.json').read_text('utf-8'))
SPACING = 0x18
SCALE = 2050  # same as tools/text/wrap.py


def px(c):
    """Drawn advance in layout units: the layout's font size (lh 0x8c) is in 1.5 x screen pixels."""
    return round((((WIDTHS.get(c, 1024) + SPACING) * SCALE >> 12 >> 6) + 1) * 1.5) + 1  # + 1: measured on screen


ASM = """
  .set noreorder
  .set noat
  move $24, $31
  bal 1f
  nop
1:
  move $25, $31
  move $31, $24
  lw $8, 0($4)
  andi $9, $8, 1
  beqz $9, 2f
  addiu $10, $4, 1
  lw $10, 8($4)
2:
  lh $11, 0x8c($30)
  move $8, $0
3:
  lbu $13, 0($10)
  beqz $13, 9f
  addiu $10, $10, 1
  sltiu $14, $13, 0x20
  bnez $14, 3b
  nop
  sltiu $14, $13, 0x80
  beqz $14, 5f
  nop
  addu $13, $13, $25
  lbu $13, OFS($13)
  b 3b
  addu $8, $8, $13
5:
  sltiu $14, $13, 0xa0
  bnez $14, 6f
  sltiu $14, $13, 0xe0
  bnez $14, 7f
  nop
6:
  lbu $14, 0($10)
  beqz $14, 3b
  nop
  addiu $10, $10, 1
  b 3b
  addu $8, $8, $11
7:
  srl $14, $11, 1
  b 3b
  addu $8, $8, $14
9:
  jr $31
  move $2, $8
TABLE:
"""


def assemble(asm):
    with tempfile.TemporaryDirectory() as t:
        s, o, b = Path(t, 'm.s'), Path(t, 'm.o'), Path(t, 'm.bin')
        s.write_text(asm)
        subprocess.run(['llvm-mc', '-triple=mipsel', '-mcpu=mips32', '-filetype=obj', str(s), '-o', str(o)], check=True)
        subprocess.run(['llvm-objcopy', '-O', 'binary', '-j', '.text', str(o), str(b)], check=True)
        return b.read_bytes()


def build():
    table = '  .byte ' + ','.join(str(px(chr(c))) for c in range(0x20, 0x7F)) + '\n  .align 2\n'
    n = len(assemble(ASM.replace('OFS', '0')))  # the table starts right after the code; label 1 is 12 bytes in
    return assemble(ASM.replace('OFS', str(n - 12 - 0x20)) + table)


if __name__ == '__main__':
    print(len(build()), 'bytes')
