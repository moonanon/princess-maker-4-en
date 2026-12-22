"""Patches to the game's code, applied to the plain BOOT.BIN, which the build writes over the encrypted EBOOT.BIN.

Addresses are module addresses (file offset = address + 0x54). Each patch checks the original word first.
"""

import struct

import menuwidth

SEG = 0x54
SPACING = 0x18  # extra advance per letter in 1/64 px before scaling; the game adds 0x6E, which spreads Latin text

NARROW = 0x3F4D  # upper half of the float 0.8008: letters are drawn at 80% width (height unchanged)

MENU_CAVE = 0xD8700  # inside a zero-filled run of .data (0xD86D0, 0x3248 bytes), still zero in play
MENU_CODE = menuwidth.build()

# The 96 KB display list at 0x138640 holds some 250 letters and nothing checks it: a long line over a shop list overruns
# it and the game hangs. It moves to new space past the program's end, four times as large.
LIST = 0x1B9D80  # the end of the module's memory
LIST_SIZE = 0x40000
MEMSZ = 0x34 + 20  # file offset of the program header's memory size

# Western buttons: Cross confirms, Circle cancels. The only pad read (0x40C20) hands the buttons word to 0x40C50 in a1;
# that call goes through this routine, which swaps bits 0x2000 (Circle) and 0x4000 (Cross) first. The jump back is
# relative, since the program is relocated when it loads.
PAD_CAVE = 0xD8900  # same zero-filled run
PAD_DECODE = 0x40C50
PAD_CODE = menuwidth.assemble(f"""
  .set noreorder
  move $24, $31
  bal 1f
  nop
1:
  lui $25, {(PAD_DECODE - PAD_CAVE - 12 + 0x8000) >> 16 & 0xFFFF}
  addiu $25, $25, {((PAD_DECODE - PAD_CAVE - 12 + 0x8000) & 0xFFFF) - 0x8000}
  addu $25, $25, $31
  move $31, $24
  srl $8, $5, 1
  xor $8, $8, $5
  andi $8, $8, 0x2000
  sll $9, $8, 1
  or $8, $8, $9
  jr $25
  xor $5, $5, $8
""")
CAVES = [(MENU_CAVE, MENU_CODE), (PAD_CAVE, PAD_CODE)]

PATCHES = [
    *[patch for hi, size_hi, lo, size_lo in ((0xA3EAC, 0xA3EB0, 0xA3EB8, 0xA3EC0), (0xA4098, 0xA409C, 0xA40A8, 0xA40B0))
      for patch in ((hi, 0x3C050014, 0x3C050000 | (LIST + 0x8000) >> 16), (lo, 0x24A58640, 0x24A50000 | LIST & 0xFFFF),
                    (size_hi, 0x3C020001, 0x3C020000 | LIST_SIZE >> 16), (size_lo, 0x34468000, 0x34460000))],
    # x scale *= 0.8 for all system-font text. The three words replaced only pass on a value nothing reads.
    (0x3F870, 0x00009821, 0x3C130000 | NARROW),  # lui s3, NARROW
    (0x3F8E0, 0x00133825, 0x44932000),  # mtc1 s3, f4
    (0xA4C18, 0xAFA7005C, 0x46047BC2),  # mul.s f15, f15, f4
    (0xA4E00, 0x2463006E, 0x24630000 | SPACING),  # addiu v1, v1, spacing (text drawing, after sceFontGetCharInfo)
    # Formatted strings (engine call 1807) keep ASCII: the converter to full-width copies every character as it is.
    (0x6BA38, 0x54400008, 0x10000008),  # bnezl v0, keep -> b keep
    # Choice and menu items are centred by drawn width (tools/exe/menuwidth.py; the boxes are tools/gfx/boxes.py).
    (0x557EC, 0x0C0061F3, 0x0C000000 | MENU_CAVE >> 2),  # jal std::string size -> measure
    (0x557F4, 0x00021042, 0x00000000),  # srl v0, v0, 1 -> nop: measure returns the width, not a byte count
    (0x55840, 0x46196B02, 0x4600CB06),  # mul.s f12, f13, f25 -> mov.s f12, f25
    (0x40C3C, 0x0C000000 | PAD_DECODE >> 2, 0x0C000000 | PAD_CAVE >> 2),  # jal decode -> swap the buttons first
    # System dialogs (save and load): language and button words of the common header, English and Cross confirms. The
    # three stores replaced only clear memory that the memset at 0xA5434 has cleared already.
    (0xA55F8, 0xAE0005B4, 0x24030001),  # addiu v1, zero, 1
    (0xA55FC, 0xAE0005B8, 0xAE030004),  # sw v1, 4(s0)
    (0xA5600, 0xAE0005BC, 0xAE030008),  # sw v1, 8(s0)
]


def patch(data: bytes) -> bytes:
    out = bytearray(data)
    size, = struct.unpack_from('<I', out, MEMSZ)
    if size != LIST:
        raise SystemExit(f'memory size {size:X}, expected {LIST:X}')
    struct.pack_into('<I', out, MEMSZ, LIST + LIST_SIZE)
    for addr, old, new in PATCHES:
        have, = struct.unpack_from('<I', out, addr + SEG)
        if have != old:
            raise SystemExit(f'{addr:X}: {have:08X}, expected {old:08X}')
        struct.pack_into('<I', out, addr + SEG, new)
    for at, words in CAVES:
        cave = slice(at + SEG, at + SEG + len(words))
        if any(out[cave]):
            raise SystemExit(f'cave at {at:X} is not empty')
        out[cave] = words
    return bytes(out)
