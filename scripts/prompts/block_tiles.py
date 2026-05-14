# Prompt dicts for Environment Tiles (Green Grass Tile)
# generate → edit  (no extra phases)

GENERATE = {
    1: """\
Make pixel art of a seamless ground tile with bright green grass on top and visible brown soil underneath. The grass layer should be dense and natural, with simple soil texture below.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 – 6 colors plus transparency
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- Clean 1px outline only if it does not break tiling

Output constraints:
- Single full tile, centered
- Canvas/frame size: 32x32 pixels
- Tile must be square and not isometric.
- Seamless on all edges (top, bottom, left, right)
- Transparent background not required, tile should be fully filled
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders.\
""",

    2: """\
Make 16-bit style pixel art of a seamless ground tile with bright green grass on top and visible brown soil underneath. The grass layer should be dense and natural, with simple soil texture below.

Style constraints:
- 16-bit era sprite, SNES and Sega Genesis inspired
- Limited palette: max 12 colors
- Crisp pixel clusters, mild shading, no blur, no painterly texture
- No anti-aliasing, no gradients

Output constraints:
- Single full tile, centered
- Canvas/frame size: 48x48 pixels
- Tile must be square and not isometric.
- Seamless on all edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders.\
""",

    3: """\
Create a modern 2D game tile sprite of a seamless bright green grass ground tile with visible soil underneath.

Style constraints:
- Modern 2D game art style (hand-drawn or vector illustrated)
- Clean shapes or smooth painted shading
- NOT pixel art
- Suitable for a contemporary indie or mobile game
- Clear material separation between grass and soil
- Soft gradients allowed

Output constraints:
- Single full tile
- Resolution: 1024x1024
- Tile must be square and not isometric.
- Seamless on all edges
- Fully filled tile
- No text, no watermark, no borders.\
""",
}

EDIT = """\
Edit the provided tile image.

Required changes:
1) Slightly increase contrast between primary material and secondary details.
2) Adjust hue subtly toward a cooler color tone while preserving original shading logic.
3) Preserve all edge continuity so the tile remains perfectly seamless.

Output constraints:
- Preserve the original art style and era feel of the input
- Tile must be square and not isometric.
- Preserve the exact canvas/frame size of the input
- Preserve seamless tiling on all four edges
- No rescaling, no blur, no smoothing
- Fully filled tile
- No text, no watermark, no borders.\
"""


"""
Prompts for other block tiles

## STONE GROUND TILE

(Repeat Prompt 1–3 structure with this description)

Description:
A cracked stone ground tile with light shading and rough texture. Uneven stone surfaces but seamless borders.

---

## DARK STONE TILE

Description:
A dark stone brick ground or wall tile with subtle moss details between bricks. Seamless edges and consistent brick spacing.

---

## MAGMA TILE

Description:
A lava ground tile with glowing red magma cracks and dark cooled rock between them. No animation, but imply heat and glow using color contrast.

---

## SPIKE TRAP TILE

Description:
A trap tile with sharp metallic spikes emerging from a stone base. The stone base fills the tile, spikes protrude upward but remain inside tile bounds.

Special rule:
- Base must be seamless
- Spikes must not cross tile borders

"""