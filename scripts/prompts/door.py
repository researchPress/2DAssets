# Prompt dicts for Interactive Tile, Wooden Door
# generate → edit → opening_animation (uses edited)

GENERATE = {
    1: """\
Make pixel art of a wooden door tile with iron hinges and a simple handle. The door should be closed, centered, and fill most of the tile vertically.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 – 6 colors
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- Clean 1px outline allowed if it does not break side tiling

Output constraints:
- Single full tile
- Canvas/frame size: 32x32 pixels
- Seamless on left and right edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders.\
""",

    2: """\
Make 16-bit style pixel art of a wooden door tile with iron hinges and a simple handle. The door should be closed, centered, and fill most of the tile vertically.

Style constraints:
- 16-bit era sprite, SNES and Sega Genesis inspired
- Limited palette: max 12 colors
- Crisp pixel clusters, mild shading
- No anti-aliasing, no gradients

Output constraints:
- Single full tile
- Canvas/frame size: 48x48 pixels
- Seamless on left and right edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders.\
""",

    3: """\
Create a modern 2D game tile sprite of a wooden door with iron hinges and a simple handle. The door should be closed, centered, and fill most of the tile vertically.

Style constraints:
- Modern 2D game art style (hand-drawn or vector illustrated)
- Smooth painted shading allowed
- NOT pixel art
- Suitable for a contemporary indie or mobile game

Output constraints:
- Single full tile
- Resolution: 1024x1024
- Seamless on left and right edges
- Fully filled tile
- No text, no watermark, no borders.\
""",
}

EDIT = """\
Edit the provided tile image.

Required changes:
1) Slightly increase contrast between wood planks and metal hinges.
2) Adjust hue subtly toward a warmer brown tone while preserving original shading logic.
3) Preserve all side edge continuity so the tile remains aligned with adjacent tiles.

Output constraints:
- Preserve the original art style and era feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve left and right seamless edges
- No rescaling, no blur, no smoothing
- Fully filled tile
- No text, no watermark, no borders.\
"""

# Uses the edited image as context
OPENING_ANIMATION = """\
Using the closed door tile that was edited as the reference, generate a 3-frame horizontal sprite strip showing the door gradually opening.

Animation requirements:
- Frame 1: Fully closed door
- Frame 2: Slightly ajar door (about 5–10 degrees open or small lateral shift)
- Frame 3: More open door (about 15–25 degrees open or larger lateral shift)
- Hinges remain visible and aligned in all frames
- Maintain identical lighting direction and shading style
- Door must remain fully inside tile bounds
- No camera movement or zoom

Sheet layout:
- Horizontal strip, 1 row x 3 columns
- Each frame exactly the same size as the base tile canvas
- Transparent spacing between frames allowed

Shared constraints:
- Preserve seamless left and right edges in every frame
- Fully filled tile
- No text, no watermark, no borders.\
"""
