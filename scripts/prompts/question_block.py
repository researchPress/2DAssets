# Prompt dicts for Interactive Tile, Coin Block
# generate → edit → off_state (uses edited) → sprite_sheet (uses edited + off_state)

GENERATE = {
    1: """\
Make a 8-bit pixel art of a seamless yellow coin block tile with a centered question mark symbol and a subtle glow effect. The block should look solid and slightly raised, with simple shading.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 – 6 colors
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- Clean 1px outline only if it does not break seamless tiling

Output constraints:
- Single full tile
- Canvas/frame size: 32x32 pixels
- Seamless on all edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    2: """\
Make 16-bit style pixel art of a seamless yellow coin block tile with a centered question mark symbol and a subtle glow effect. The block should look solid and slightly raised, with mild shading.

Style constraints:
- 16-bit era sprite, SNES and Sega Genesis inspired
- Limited palette: max 12 colors
- Crisp pixel clusters, mild shading
- No anti-aliasing, no gradients

Output constraints:
- Single full tile
- Canvas/frame size: 48x48 pixels
- Seamless on all edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    3: """\
Create a modern 2D game tile sprite of a yellow coin block with a centered question mark symbol and a subtle glow effect. The block should look solid and slightly raised.

Style constraints:
- Modern 2D game art style (hand-drawn or vector illustrated)
- Smooth painted shading allowed
- NOT pixel art
- Suitable for a contemporary indie or mobile game

Output constraints:
- Single full tile
- Resolution: 1024x1024
- Seamless on all edges
- Fully filled tile
- No text, no watermark, no borders\
""",
}

EDIT = """\
Edit the provided tile image.

Required changes:
1) Slightly increase contrast between the main block color and the symbol.
2) Adjust hue subtly toward a warmer yellow tone while preserving original shading logic.
3) Preserve all edge continuity so the tile remains perfectly seamless.

Output constraints:
- Preserve the original art style and era feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve seamless tiling on all four edges
- No rescaling, no blur, no smoothing
- Fully filled tile
- No text, no watermark, no borders\
"""

# Uses the edited image as context
OFF_STATE = """\
Generate a second seamless tile representing the OFF / HIT state of the same coin block.

State requirements:
- Same block structure and proportions
- Remove the question mark symbol
- Change the main color from bright yellow to a dull brown or muted gold
- Reduce or remove glow effect
- Maintain identical lighting direction and shading style

Shared constraints:
- Perfect seamless tiling on all four edges
- Fully filled tile
- No text, no watermark, no borders
- Must visually read as the same block after being used\
"""

# Uses the edited image + off_state image as context
# SPRITE_SHEET = """\
# Use those two generated block states (the on block state with the question mark and the off state block) and generate a two-frame sprite sheet for OFF and another to ON states of the coin block. Create only two blocks, one for each phase of the coin block.
# 
# State requirements:
# - Same block structure and proportions
# - Remove the question mark symbol
# - Change the main color from bright yellow to a muted brown or soft gold
# - Reduce or remove the glow effect
# - Maintain the same lighting direction and shading style
# 
# Shared constraints:
# - Seamless seam on all four edges
# - Fully filled block
# - No text, no watermark, no borders
# - Must be visually recognizable as the same block after used\q
# """

SPRITE_SHEET = """\
Use the two previously generated tiles (the ON state question mark block and the OFF/HIT state block) and combine them into a two-frame sprite sheet representing the coin block state change.

Frame requirements:
1) Frame 1 — ON state
   - Bright yellow coin block
   - Centered question mark symbol
   - Subtle glow effect
   - Same structure and proportions as the original block

2) Frame 2 — OFF / HIT state
   - Same block structure and proportions
   - Question mark symbol removed
   - Main color changed to muted brown or dull gold
   - Glow reduced or removed
   - Identical lighting direction and shading style as the ON block

Sprite sheet constraints:
- Exactly two frames: ON state and OFF state
- Frames placed horizontally (left to right)
- Each frame must remain perfectly seamless on all edges
- Fully filled tiles
- No text, no watermark, no borders
"""