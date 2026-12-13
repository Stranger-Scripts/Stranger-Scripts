"""Build the animated profile banner (assets/banner.svg).

Usage, from the repository root:

    python3 tools/gen_banner.py                 # writes assets/banner.svg
    python3 tools/gen_banner.py some/other.svg  # writes somewhere else

Everything you are likely to want to change is in the SETTINGS section below:
the text, the colours, the size and speed of the voice ring, and the particles.
The banner is plain SVG with SMIL/CSS animation and no JavaScript, because GitHub
strips scripts from images. That is why the ring's ripple is precomputed here
into a list of animation frames instead of being calculated live.
"""
import math
import random
import sys
from html import escape
from pathlib import Path

# ════════════════════════════════════════════════════════════════════════════
#  SETTINGS
# ════════════════════════════════════════════════════════════════════════════

# ── Text ────────────────────────────────────────────────────────────────────
TITLE = "STRANGER-SCRIPTS"
SUBTITLE = "operator  Gabriel Geissler"
HEADER = "SIGNAL TRACE  //  CHANNEL 0x5C"      # small line above the title
LIVE_LABEL = "LIVE"                             # blinking label, top right
RING_LABEL = "OPERATOR CHANNEL // OPEN"         # bottom left, under the ring
FOOTER = "ORCID 0009-0000-4263-4835  ·  REFLECTDETECT (2025)"

# The readout rows. They type themselves in one after another (4 fit nicely).
# Give a row "bar": 0.0–1.0 to show a progress bar after its value, and
# "note" for the small label after the bar.
ROWS = [
    {"label": "ROLE", "value": "data science student · quality technician"},
    {"label": "FLUENT", "value": "python · vba"},
    {"label": "CALIBRATING", "value": "rust", "bar": 0.44, "note": "IN PROGRESS"},
    {"label": "DIRECTIVE", "value": "build small tools that do the busywork"},
]

# Read out by screen readers; describe what the banner shows.
ALT_TEXT = ("A ring of green light ripples like a voice speaking, sending out echoes, "
            "with particles in orbit; beside it a status readout for Stranger-Scripts: "
            "data science student and quality technician, fluent in Python and VBA, "
            "calibrating Rust")

# ── Colours ─────────────────────────────────────────────────────────────────
VOID = "#0b0d0a"    # background
PLATE = "#191c16"   # divider lines and outer border
OLIVE = "#4b4c3a"   # outer instrument ring, empty progress bar
SAGE = "#617367"    # tick ring and the inner voice ring
GREEN = "#538153"   # green glitch copy of the title
GLOW = "#8fbf86"    # the voice ring, echoes and green particles
PALE = "#9bb0a2"    # stars and the subtitle
BONE = "#e6dcc3"    # title and the ring's core
RUST = "#c4553a"    # highlights: corners, markers, LIVE, progress bar, rust particles
LABEL = "#7f8f82"   # row labels and small text
VALUE = "#d6dccb"   # row values

# ── Voice ring ──────────────────────────────────────────────────────────────
RING_CENTER = (172, 148)   # x, y in the 880 × 300 banner
RING_RADIUS = 52           # main (bright) ring
RIPPLE = 1.35              # how hard the main ring ripples when it speaks
INNER_RADIUS = 60          # second, fainter ring
INNER_RIPPLE = -0.8        # negative = moves against the main ring
ECHO_MAX_RADIUS = 110      # how far the echoes travel before fading out
LOOP_SECONDS = 6.0         # one loop: speaks for the first half, silent for the second
SYLLABLES = 7              # ripple bursts per loop (about half land while speaking)
FRAMES = 60                # animation frames per loop: more = smoother, bigger file
POINTS = 72                # points around the ring: more = smoother, bigger file

# ── Particles ───────────────────────────────────────────────────────────────
PARTICLES = 22
RUST_EVERY = 4                 # every 4th particle is rust and brightens with the voice
ORBIT_RADIUS = (80, 108)       # min, max
ORBIT_SECONDS = (22, 48)       # min, max time for one orbit
SEED = 5                       # change for a different random layout

GLITCH = True                  # occasional red/green split on the title

# ════════════════════════════════════════════════════════════════════════════
#  BUILD (you shouldn't need to edit below here)
# ════════════════════════════════════════════════════════════════════════════

TAU = 2 * math.pi
CX, CY = RING_CENTER
random.seed(SEED)


def speak(u):
    """Loudness 0..1 at loop position u in [0, 1): talks in the first half, silent after."""
    envelope = max(0.0, math.sin(TAU * u)) ** 0.8
    syllables = abs(math.sin(TAU * SYLLABLES * u))
    return envelope * syllables


def ring_points(u, radius, ripple):
    s = speak(u)
    pts = []
    for i in range(POINTS):
        a = i / POINTS * TAU
        d = s * (math.sin(a * 6 + TAU * 4 * u) * 7 + math.sin(a * 11 - TAU * 6 * u) * 3.5) * ripple
        d += 0.8 * math.sin(a * 3 + TAU * u) * ripple            # idle breathing
        r = radius + d
        pts.append(f"{CX + math.cos(a) * r:.1f},{CY + math.sin(a) * r:.1f}")
    return " ".join(pts)


def ring_anim(radius, ripple):
    frames = [ring_points(f / FRAMES, radius, ripple) for f in range(FRAMES)]
    frames.append(frames[0])            # close the loop seamlessly
    return frames[0], ";".join(frames)


outer0, outerV = ring_anim(RING_RADIUS, RIPPLE)
inner0, innerV = ring_anim(INNER_RADIUS, INNER_RIPPLE)

# echoes launch at the loudest syllable peaks
peaks = [u for u in [(j + 0.5) / (2 * SYLLABLES) for j in range(SYLLABLES)] if speak(u) > 0.55]
echo_svg = []
for p in peaks:
    p2 = min(p + 0.3, 0.999)
    kt = f"0;{p:.3f};{p2:.3f};1"
    echo_svg.append(
        f'<circle cx="{CX}" cy="{CY}" r="{INNER_RADIUS}" fill="none" stroke="{GLOW}" stroke-width="1" opacity="0">'
        f'<animate attributeName="r" values="{INNER_RADIUS};{INNER_RADIUS};{ECHO_MAX_RADIUS};{ECHO_MAX_RADIUS}" keyTimes="{kt}" dur="{LOOP_SECONDS}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;.8;0;0" keyTimes="{kt}" dur="{LOOP_SECONDS}s" repeatCount="indefinite"/>'
        f"</circle>"
    )

# loudness envelope for things that react to the voice
env_vals = ";".join(f"{0.15 + 0.85 * max(0.0, math.sin(TAU * f / 12)) ** 0.8:.2f}" for f in range(13))

particles = []
for i in range(PARTICLES):
    rust = i % RUST_EVERY == 0
    rad = random.uniform(*ORBIT_RADIUS)
    dur = random.uniform(*ORBIT_SECONDS) * random.choice([1, -1])
    start = random.uniform(0, 360)
    size = random.uniform(0.9, 2.0) if rust else random.uniform(0.6, 1.6)
    end = start + (360 if dur > 0 else -360)
    fade = (f'<animate attributeName="opacity" values="{env_vals}" dur="{LOOP_SECONDS}s" repeatCount="indefinite"/>'
            if rust else "")
    particles.append(
        f'<g transform="translate({CX} {CY}) scale(1 .55)"><g>'
        f'<animateTransform attributeName="transform" type="rotate" from="{start:.0f}" to="{end:.0f}" '
        f'dur="{abs(dur):.1f}s" repeatCount="indefinite"/>'
        f'<circle cx="{rad:.1f}" cy="0" r="{size:.2f}" fill="{RUST if rust else GLOW}" '
        f'opacity="{"1" if rust else f"{random.uniform(.45, .95):.2f}"}">{fade}</circle></g></g>'
    )

stars = "".join(
    f'<circle cx="{x}" cy="{y}" r="{r}" class="t{n}"/>'
    for x, y, r, n in [(30, 60, .9, 1), (300, 44, 1.1, 2), (52, 262, 1, 3), (318, 230, .8, 1),
                       (22, 160, 1, 2), (296, 130, .8, 3), (846, 52, 1, 3), (616, 22, .8, 1), (860, 244, 1, 2)]
)

# readout rows: each one is revealed left to right by a growing clip rectangle
clips, rows = [], []
for i, row in enumerate(ROWS):
    y = 141 + 26 * i
    begin = 0.5 + 0.4 * i
    clips.append(f'<clipPath id="r{i + 1}"><rect x="370" y="{y - 15}" height="20" width="0">'
                 f'<animate attributeName="width" to="490" begin="{begin:.1f}s" dur="0.5s" fill="freeze"/></rect></clipPath>')
    line = (f'<text x="372" y="{y}"><tspan class="lbl">{escape(row["label"]):<13}</tspan>'
            f'<tspan class="val">{escape(row["value"])}</tspan></text>')
    if "bar" in row:
        bx = round(485 + len(row["value"]) * 8.1 + 15)
        full = round(row["bar"] * 136)
        line += (f'\n        <rect x="{bx}" y="{y - 9}" width="140" height="8" fill="none" stroke="{OLIVE}"/>'
                 f'\n        <rect x="{bx + 2}" y="{y - 7}" width="0" height="4" fill="{RUST}">'
                 f'<animate attributeName="width" values="0;{full - 2};{full - 8};{full}" keyTimes="0;.5;.75;1" '
                 f'begin="{begin + 0.1:.1f}s" dur="2.4s" fill="freeze"/></rect>')
        if row.get("note"):
            line += f'\n        <text x="{bx + 150}" y="{y}" class="lbl" style="fill:{RUST}">{escape(row["note"])}</text>'
        rows.append(f'<g clip-path="url(#r{i + 1})">\n        {line}\n      </g>')
    else:
        rows.append(f'<g clip-path="url(#r{i + 1})">{line}</g>')

title = escape(TITLE)
glitch = ""
if GLITCH:
    glitch = "\n".join(
        f'        <text x="370" y="88" fill="{color}" opacity=".7"><animateTransform attributeName="transform" '
        f'type="translate" calcMode="discrete" values="0 0;0 0;{a} 0;{b} 0;0 0;0 0" keyTimes="0;.86;.88;.9;.92;1" '
        f'dur="5s" repeatCount="indefinite"/>{title}</text>'
        for color, a, b in [(GREEN, -3, 2), (RUST, 3, -2)]
    ) + "\n"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="300" viewBox="0 0 880 300" role="img" aria-label="{escape(ALT_TEXT)}">
  <style>
    text {{ white-space: pre; }}
    .m   {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; }}
    .lbl {{ fill: {LABEL}; font-size: 12px; letter-spacing: 1.5px; }}
    .val {{ fill: {VALUE}; font-size: 13.5px; }}
    @keyframes blink {{ 0%,49% {{ opacity: 1; }} 50%,100% {{ opacity: .2; }} }}
    @keyframes tw {{ 0%,100% {{ opacity: .1; }} 50% {{ opacity: .75; }} }}
    .live {{ animation: blink 1.6s step-end infinite; }}
    .t1 {{ animation: tw 3.1s ease-in-out infinite; }}
    .t2 {{ animation: tw 4.3s ease-in-out 1.2s infinite; }}
    .t3 {{ animation: tw 2.5s ease-in-out .6s infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .live, .t1, .t2, .t3 {{ animation: none; }} }}
  </style>
  <defs>
    <clipPath id="frame"><rect x="1" y="1" width="878" height="298" rx="6"/></clipPath>
    {chr(10).join("    " + c if n else c for n, c in enumerate(clips))}
  </defs>

  <g clip-path="url(#frame)">
    <rect width="880" height="300" fill="{VOID}"/>
    <path d="M344 0 V300 M0 268 H880" stroke="{PLATE}"/>
    <g fill="{PALE}">{stars}</g>

    <!-- instrument ring -->
    <g fill="none">
      <circle cx="{CX}" cy="{CY}" r="118" stroke="{OLIVE}" stroke-opacity=".7"/>
      <circle cx="{CX}" cy="{CY}" r="112" stroke="{SAGE}" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="1.5 7">
        <animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="90s" repeatCount="indefinite"/>
      </circle>
      <path d="M{CX} {CY - 126} v12 M{CX} {CY + 114} v12 M{CX - 126} {CY} h12 M{CX + 114} {CY} h12" stroke="{RUST}" stroke-width="2"/>
    </g>

    <!-- echoes -->
    {"".join(echo_svg)}

    <!-- the voice -->
    <polygon fill="none" stroke="{SAGE}" stroke-width="1" points="{inner0}">
      <animate attributeName="points" dur="{LOOP_SECONDS}s" repeatCount="indefinite" values="{innerV}"/>
    </polygon>
    <polygon fill="none" stroke="{GLOW}" stroke-width="1.8" stroke-linejoin="round" points="{outer0}">
      <animate attributeName="points" dur="{LOOP_SECONDS}s" repeatCount="indefinite" values="{outerV}"/>
    </polygon>
    <circle cx="{CX}" cy="{CY}" r="3.2" fill="{BONE}">
      <animate attributeName="r" values="3.2;4.6;3.2;3.2" keyTimes="0;.25;.5;1" dur="{LOOP_SECONDS}s" repeatCount="indefinite"/>
    </circle>

    <!-- orbiting particles -->
    {"".join(particles)}

    <text x="36" y="291" class="m lbl">{escape(RING_LABEL)}</text>

    <!-- readout -->
    <g class="m">
      <text x="370" y="40" class="lbl">{escape(HEADER)}</text>
      <g class="live"><circle cx="782" cy="36" r="3.5" fill="{RUST}"/><text x="792" y="40" class="lbl" style="fill:{RUST}">{escape(LIVE_LABEL)}</text></g>

      <g font-size="30" font-weight="700" letter-spacing="4">
{glitch}        <text x="370" y="88" fill="{BONE}">{title}</text>
      </g>
      <text x="372" y="110" class="val" style="fill:{PALE}">{escape(SUBTITLE)}</text>

      {(chr(10) + "      ").join(rows)}

      <text x="370" y="289" class="lbl">{escape(FOOTER)}</text>
    </g>

    <g fill="none" stroke="{RUST}" stroke-width="2">
      <path d="M8 26 V8 H26 M854 8 H872 V26 M872 274 V292 H854 M26 292 H8 V274"/>
    </g>
  </g>
  <rect x="1" y="1" width="878" height="298" rx="6" fill="none" stroke="{PLATE}" stroke-width="1.5"/>
</svg>
'''

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
out.write_text(svg, encoding="utf-8")
print(f"wrote {out} ({len(svg) // 1024} KB)")
