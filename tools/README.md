# Banner generator

`gen_banner.py` builds the animated banner at the top of the profile
(`assets/banner.svg`). It uses only the Python standard library.

## Changing the banner

1. Open `gen_banner.py` and edit the **SETTINGS** section at the top. That's
   where the text, readout rows, colours, ring size and speed, and particles live.
2. From the repository root, run:

   ```bash
   python3 tools/gen_banner.py
   ```

   This overwrites `assets/banner.svg`. To try something without touching the
   real banner, pass another path: `python3 tools/gen_banner.py /tmp/test.svg`.
3. Open the SVG in a browser to check it, then commit both files.

## Good to know

- **Don't edit `banner.svg` by hand.** The next run of the script overwrites it.
- **Fitting text:** the readout has room for about 45 characters per value. The
  title fits about 20 characters at its current size.
- **File size:** `FRAMES` and `POINTS` control smoothness and file size. The
  defaults give about 115 KB.
- **Same randomness each run:** the particles are random, but `SEED` keeps the
  layout the same every time. Change it for a new arrangement.
- **Why no JavaScript:** GitHub strips scripts from images, so all motion is
  SVG/CSS animation. The ring's ripple is calculated here and saved as keyframes.
- **Palette:** greens `#617367`, `#4b4c3a` and `#538153` with lighter tints for
  glowing lines, bone `#e6dcc3` and rust `#c4553a` as highlights. Rust was
  chosen over bright orange because it stays distinct from the green for
  colour-blind viewers.
