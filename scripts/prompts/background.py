# Prompt dicts for Background Tile – Blue Sky
# generate → edit → variations_base → variations_edited

GENERATE = {
    1: """\
Make pixel art of a seamless background tile with a bright blue sky and soft white clouds. Clouds must remain fully inside the tile and must not touch edges or corners.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 – 6 colors
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- No outlines that break seamless tiling

Output constraints:
- Single full tile
- Canvas/frame size: 32x32 pixels
- Seamless on all edges
- Fully filled tile
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders.\
""",

    2: """\
Make 16-bit style pixel art of a seamless background tile with a bright blue sky and soft white clouds. Clouds must remain fully inside the tile and must not touch edges or corners.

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
- No text, no watermark, no borders.\
""",

    3: """\
Create a modern 2D game background tile sprite of a bright blue sky with soft white clouds. Clouds must remain fully inside the tile and must not touch edges or corners.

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
- No text, no watermark, no borders.\
""",
}

EDIT = """\
Edit the provided tile image.

Required changes:
1) Slightly increase contrast between sky color and cloud color.
2) Adjust hue subtly toward a cooler blue tone while preserving original shading logic.
3) Preserve all edge continuity so the tile remains perfectly seamless.
4) Change the time of the day in the sky to sunset.

Output constraints:
- Preserve the original art style and era feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve seamless tiling on all four edges
- No rescaling, no blur, no smoothing
- Fully filled tile
- No text, no watermark, no borders.\
"""

# Uses the base generated image as context
VARIATIONS_BASE = """\
Generate 4 seamless background tile variations of a bright blue sky tile, each as a separate output image, all using the same base sky color so they can be mixed together in a tileset.

Variation requirements:
- Variation 1: one medium cloud slightly off-center
- Variation 2: 2 small soft white clouds
- Variation 3: 3 small clouds of different shapes with even distribution across tile
- Variation 4: solid bright blue sky only, no clouds

Shared constraints for all variations:
- Clouds must remain fully inside the tile and must not touch edges or corners
- Perfect seamless tiling on all four edges
- Fully filled tile
- OUTPUT MUST BE 4 SEPERATE VARIATIONS
- No text, no watermark, no borders.\
"""

# Uses the edited image as context
VARIATIONS_EDITED = """\
Generate 4 seamless background tile variations of the sky tile that you changed, each as a separate output image, all using the same base sky color so they can be mixed together in a tileset.

Variation requirements:
- Variation 1: one medium cloud slightly off-center
- Variation 2: 2 small soft white clouds
- Variation 3: 3 small clouds of different shapes with even distribution across tile
- Variation 4: solid sky only, no clouds

Shared constraints for all variations:
- Clouds must remain fully inside the tile and must not touch edges or corners
- Perfect seamless tiling on all four edges
- Fully filled tile
- OUTPUT MUST BE 4 SEPERATE VARIATIONS
- No text, no watermark, no borders between the tiles.\
"""
