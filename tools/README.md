# tools/

Scripts run by hand with `python3 -I` (stdlib only, plus Pillow for graphics). They read the base disc image from
`roms/` (not included). Each file's first comment says what it does and how to run it.

## build.py: builds `build/princess-maker-4-en.iso`

## rom/: reading the disc and building the patch
- `iso.py`: replace a file in the PSP disc image (from the Elkrone patch).
- `cvm.py`: read or extract the image inside DATA.BIN.

## text/: the script

- `g2.py`: the compiled script format. `dump_script.py`: dumps all Japanese text to `reference/text/`.

## exe/: code patches
- `patch_eboot.py`: patches applied to BOOT.BIN by the build.

## gfx/: graphics
- `spd.py`: SPD images to PNG and back.

Port tools from the sibling repos in `..` when needed rather than writing them again.
