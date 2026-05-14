# Prompt dicts for Player Character
# generate → edit → walk_cycle (uses edited)
# → idle / jump / attack / hurt (use edited + walk_cycle)
# → door_entry / full_sprite_sheet (use edited only)

GENERATE = {
    1: """\
Make 8-bit pixel art of a small stubby warrior with spiky hair and a small sword and shoulder plates. The character has minimal armor and a simple heroic appearance. Generate him as if in game in a slight side view.

Style constraints:
- 8-bit era sprite, NES and Atari 2600 inspired
- Very limited palette, around 4 - 6 colors plus transparency
- No anti-aliasing, no gradients, no soft shading, no blur
- Simple dithering allowed
- Clean 1px outline where appropriate

Output constraints:
- Single sprite, centered
- Canvas/frame size: 32x32 pixels
- White background PNG
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    2: """\
Make 16-bit style pixel art of a small stubby warrior with spiky hair and a small sword and shoulder plates. The character has minimal armor and a simple heroic appearance. Generate him as if in game in a slight side view.

Style constraints:
- 16-bit era sprite, SNES and Sega Genesis inspired
- Limited palette: max 12 colors plus transparency
- Crisp pixel clusters, mild shading, no blur, no painterly texture
- No anti-aliasing, no gradients

Output constraints:
- Single sprite, centered
- Canvas/frame size: 48x48 pixels
- White background PNG
- 1x scale (pixel-perfect), no upscaling
- No text, no watermark, no borders\
""",

    3: """\
Create a modern 2D game character sprite of a small stubby warrior with spiky hair and a small sword and shoulder plates. The character has minimal armor and a simple heroic appearance. Generate him as if in game in a slight side view.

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
- White background PNG
- Resolution: 1024x1024
- Front or slight 3/4 view
- No text, no watermark, no borders\
""",
}

EDIT = """\
Edit the provided sprite image.

Required changes:
1) Make the sword larger and more readable while keeping the proportions consistent with the sprite resolution.
2) Remove the shoulder armor plate preserving the original shading style.

Output constraints:
- Preserve the original pixel art style and era feel of the input
- Preserve the exact canvas/frame size of the input
- Preserve the original grid
- Keep the sprite centered on the same baseline
- White background PNG
- No text, no watermark, no borders\
"""

# Uses the edited image as context
WALK_CYCLE = """\
Using the provided sprite as the character reference, generate a side-view walk cycle sprite sheet for this character. The character should walk while holding the sword and it should be visible.

Animation requirements:
- Move in place (no forward movement)
- 4 frames total
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same baseline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 4 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
IDLE = """\
Using the provided sprite as the character reference, generate a side-view idle animation sprite sheet for this character.

Animation requirements:
- Subtle motion only (breathing or slight sword movement)
- 2 frames total
- No large displacement
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same baseline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 2 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
JUMP = """\
Using the provided sprite as the character reference, generate a side-view jump animation sprite sheet for this character.

Animation requirements:
- Clear anticipation, lift, peak, fall, and landing
- Sword follows the motion naturally
- 5 frames total
- Visible ground separation during mid frames
- First and last frames aligned on the same baseline
- Consistent proportions, palette, lighting, and outline across all frames
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 5 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
ATTACK = """\
Using the provided sprite as the character reference, generate a side-view attack animation sprite sheet for this character. The attack should be a simple sword slash.

Animation requirements:
- Simple readable sword attack
- Clear anticipation and recovery
- 4 frames total
- Maintain silhouette readability in every frame
- Consistent proportions, palette, lighting, and outline across all frames
- Same baseline alignment except during action extension
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 4 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image + walk_cycle as context
HURT = """\
Using the provided sprite as the character reference, generate a side-view hurt animation sprite sheet for this character.

Animation requirements:
- Quick recoil or impact reaction
- Character briefly recoils while holding the sword
- 2 frames total
- Visible reaction without large displacement
- Final frame partially recovers toward the neutral pose, remaining midway between the hurt pose and the normal idle state
- Consistent proportions, palette, lighting, and outline across all frames
- No camera movement

Sheet layout:
- Horizontal strip, 1 row x 2 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

Output:
- White background PNG
- No labels, no text, no borders\
"""

# Uses the edited image only as context
DOOR_ENTRY = """\
Using the provided sprite as the character reference, generate a side-view transition sprite sheet where the character turns to face backward as if entering a door. The sword must stay on the character's back during the entire animation.

Animation requirements:
- Move in place
- 3 frames total
- Consistent proportions, palette, lighting, and outline across all frames
- Align every frame on the same baseline, same framing, no camera movement

Sheet layout:
- Horizontal strip, 1 row x 3 columns
- Each frame is exactly the same size as the input sprite canvas
- White spacing between frames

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
- Attack (simple sword slash with clear anticipation and recovery): 4 frames
- Hurt (quick recoil or impact reaction.
  Final frame partially recovers toward the neutral pose): 2 frames
- Door Entry / Turn Back (character turns to face backward as if entering a door; movement stays in place; sword remains on the back): 3 frames

Consistency requirements:
- Keep exact same character design, palette, and lighting across every frame
- Keep the character centered and aligned on the same baseline in every frame
- No camera changes, no zoom, no rotation of the camera

Sheet layout (matrix):
- Rows are actions in this order: Idle, Walk, Jump, Attack, Hurt
- Columns = 5
- For shorter actions, leave remaining cells fully white
- Each cell frame size equals the input sprite canvas
- 1px white spacing between frames
- Optional: add 1px edge extrusion inside each cell to reduce texture bleeding

Output:
- White background PNG
- No labels, no text, no borders\
"""
