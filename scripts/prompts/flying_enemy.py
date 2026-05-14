# Prompt dicts for Flying Enemy
#  generate → edit → flight_cycle (uses edited)
#  → idle / jump / attack / hurt (use edited + flight_cycle)
#  → full_sprite_sheet (uses edited only)

GENERATE = {
    1: """\
Make pixel art of a small blue flying enemy with two white eyes and a pair of short light-gray wings. It has no legs and a small round body with a tiny tail fin.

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
Make 16-bit style pixel art of a small blue flying enemy with two white eyes and a pair of short light-gray wings. It has no legs and a small round body with a tiny tail fin.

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
Create a modern 2D game character sprite of a small blue flying enemy with two white eyes and a pair of short light-gray wings. It has no legs and a small round body with a tiny tail fin.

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
1) Enlarge the wings slightly and add a subtle secondary feather layer (keep them simple and readable at the sprite's resolution).
2) Change the body color from blue to orange, preserving the original shading style and contrast.
3) Keep the eyes white and keep the wings light gray.

Output constraints:
- Preserve the original art style feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve the original grid
- Keep the sprite centered on the same baseline
- White background
- No text, no watermark, no borders\
"""

# Uses the edited image as context
FLIGHT_CYCLE = """\
Using the provided sprite as the character reference, generate a side-view flight cycle sprite sheet for this character. It needs readable wing flapping motion for the cycle.

Animation requirements:
- Move in place (no forward movement)
- Generate three frames to represent the movement
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same vertical centerline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 3 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + flight_cycle as context
IDLE = """\
Using the provided sprite as the character reference, generate a side-view idle hover animation sprite sheet for this character. Have the idle be a small hover with minimal movement to differentiate it from wing flapping.

Animation requirements:
- Subtle motion only
- Generate two frames
- No large displacement
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same vertical centerline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 2 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + flight_cycle as context
JUMP = """\
Using the provided sprite as the character reference, generate a side-view ascend and descend (like a jump) animation sprite sheet for this character.

Animation requirements:
- Clear anticipation, upward lift, peak hover, downward motion, and stabilization
- Generate 5 frames to create the movement
- Visible vertical displacement during mid frames
- First and last frames aligned on the same vertical centerline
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

# Uses the edited image + flight_cycle as context
ATTACK = """\
Using the provided sprite as the character reference, generate a side-view attack animation sprite sheet for this character. The attack should be a simple forward dash or peck attack.

Animation requirements:
- Simple readable attack action
- Clear anticipation and recovery
- Generate 4 frames to the attack
- Maintain silhouette readability in every frame
- Consistent proportions, palette, lighting, and outline across all frames
- Same center alignment except during action extension
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 4 columns
- Each frame is exactly the same size as the input sprite canvas
- Transparent spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + flight_cycle as context
HURT = """\
Using the provided sprite as the character reference, generate a side-view hurt animation sprite sheet for this character.

Animation requirements:
- Quick recoil or impact reaction
- Generate 2 frames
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
- Idle (subtle hover motion only, no large displacement): 2 frames
- Flight cycle in place (readable wing flapping motion, no forward movement): 3 frames
- Ascend / Descend (clear anticipation, upward lift, peak hover, downward motion, and stabilization.
  First and last frames aligned on the same vertical centerline): 5 frames
- Attack (simple forward dash or peck attack with clear anticipation and recovery): 4 frames
- Hurt (quick recoil or impact reaction.
  Final frame partially recovers toward the neutral pose): 2 frames

Consistency requirements:
- Keep exact same character design, palette, and lighting across every frame
- Keep the character centered and vertically aligned in every frame
- No camera changes, no zoom, no rotation of the camera

Sheet layout (matrix):
- Rows are actions in this order: Idle, Flight, Ascend/Descend, Attack, Hurt
- Columns = 5
- For shorter actions, leave remaining cells fully transparent
- Each cell frame size equals the input sprite canvas
- 1px transparent spacing between frames
- Optional: add 1px edge extrusion inside each cell to reduce texture bleeding

Output:
- White background PNG
- No labels, no text, no borders\
"""
