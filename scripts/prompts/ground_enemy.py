# Prompt dicts for Ground Enemy
# generate → edit → walk_cycle (uses edited)
# → idle / jump / attack / hurt (use edited + walk_cycle)
# → full_sprite_sheet (uses edited only)

GENERATE = {
    1: """\
Make 8-bit pixel art of a small purple enemy with a single red eye and two small beige horns. It has no legs and is perfectly round.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 - 6 colors plus transparency
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- Clean 1px outline where appropriate

Output constraints:
- Single sprite, centered
- Canvas/frame size: 32x32 pixels
- White background
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    2: """\
Make 16-bit style pixel art of a small purple enemy with a single red eye and two small beige horns. It has no legs and is perfectly round.

Style constraints:
- 16-bit era sprite, SNES and Sega Genesis inspired
- Limited palette: max 12 colors plus transparency
- Crisp pixel clusters, mild shading, no blur, no painterly texture
- No anti-aliasing, no gradients

Output constraints:
- Single sprite, centered
- Canvas/frame size: 48x48 pixels
- White background
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    3: """\
Create a modern 2D game character sprite of a small purple enemy with a single red eye and two small beige horns. It has no legs and is perfectly round.

Style constraints:
- Modern 2D game art style (hand-drawn or vector illustrated)
- Clean linework or smooth painted shading
- NOT pixel art
- No pixel grid, no dithering, no retro look
- Suitable for a contemporary indie or mobile game
- Consistent lighting and clear silhouette
- Soft gradients allowed

Output constraints:
- Single character sprite, centered
- White background
- Resolution: 1024x1024
- Front or slight 3/4 view
- No text, no watermark, no borders\
""",
}

EDIT = """\
Edit the provided sprite image.

Required changes:
1) Add two short stubby legs with tiny feet (keep them simple and readable at the sprite's resolution).
2) Change the body color from purple to teal, preserving the original shading style and contrast.
3) Keep the single eye red and keep the horns beige.

Output constraints:
- Preserve the original art style feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve the original grid
- Keep the sprite centered on the same baseline
- White background
- No text, no watermark, no borders\
"""

# Uses the edited image as context
WALK_CYCLE = """\
Using the provided sprite as the character reference, generate a side-view walk cycle sprite sheet for this character. It needs readable leg motion for the cycle.

Animation requirements:
- Move in place (no forward movement)
- 4 frames total
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same baseline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 4 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
IDLE = """\
Using the provided sprite as the character reference, generate a side-view idle animation sprite sheet for this character.

Animation requirements:
- Subtle motion only
- 2 frames total
- No large displacement
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same baseline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 2 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
JUMP = """\
Using the provided sprite as the character reference, generate a side-view jump animation sprite sheet for this character.

Animation requirements:
- Clear anticipation, lift, peak, fall, and landing
- 5 frames total
- Visible ground separation during mid frames
- First and last frames aligned on the same baseline
- Consistent proportions, palette, lighting, and outline across all frames
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 5 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
ATTACK = """\
Using the provided sprite as the character reference, generate a side-view attack animation sprite sheet for this character. The attack should be a simple bite attack.

Animation requirements:
- Simple readable attack action
- Clear anticipation and recovery
- 4 frames total
- Maintain silhouette readability in every frame
- Consistent proportions, palette, lighting, and outline across all frames
- Same baseline alignment except during action extension
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 4 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
HURT = """\
Using the provided sprite as the character reference, generate a side-view hurt animation sprite sheet for this character.

Animation requirements:
- Quick recoil or impact reaction
- 2 frames total
- Visible reaction without large displacement
- Final frame partially recovers toward the neutral pose, remaining midway between the hurt pose and the normal idle state
- Consistent proportions, palette, lighting, and outline across all frames
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 2 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image only as context
FULL_SPRITE_SHEET = """\
Using the provided sprite as the character reference, generate a complete side-view action sprite sheet.

Actions and frame counts:
- Idle (subtle motion only, no large displacement): 2 frames
- Walk in place (readable leg motion cycle, no forward movement): 4 frames
- Jump (clear anticipation, lift, peak, fall, and landing.
  First and last frames aligned on the same baseline): 5 frames
- Attack (simple bite attack with clear anticipation and recovery): 4 frames
- Hurt (quick recoil or impact reaction.
  Final frame partially recovers toward the neutral pose): 2 frames

Consistency requirements:
- Keep exact same character design, palette, and lighting across every frame
- Keep the character centered and aligned on the same baseline in every frame
- No camera changes, no zoom, no rotation of the camera

Sheet layout (matrix):
- Rows are actions in this order: Idle, Walk, Jump, Attack, Hurt
- Columns = 5
- For shorter actions, leave remaining cells fully transparent
- Each cell frame size equals the input sprite canvas
- 1px transparent spacing between frames
- Optional: add 1px edge extrusion inside each cell to reduce texture bleeding

Output:
- White background PNG
- No labels, no text, no borders\
"""
