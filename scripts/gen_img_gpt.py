"""
Generates game assets using the OpenAI image API. Output goes to outputs/gpt/.
Requires OPENAI_API_KEY in .env.
"""

import argparse
import base64
import io
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
from PIL import Image
from tqdm import tqdm

from prompts import block_tiles, background, door, question_block, ground_enemy, flying_enemy, player

DEFAULT_MODEL = "gpt-image-1.5"
DEFAULT_RUNS  = 5

ASSET_MODULES = {
    "block_tiles":    block_tiles,
    "background":     background,
    "door":           door,
    "question_block": question_block,
    "ground_enemy":   ground_enemy,
    "flying_enemy":   flying_enemy,
    "player":         player,
}

MAX_RETRIES = 5
RETRY_DELAY = 5
RETRYABLE   = ("429", "500", "503", "rate", "quota", "unavailable", "no_image_part", "recitation")


def get_prompts(asset: str, style_idx: int) -> dict[str, str]:
    mod = ASSET_MODULES[asset]
    prompts: dict[str, str] = {
        "generate": mod.GENERATE[style_idx],
        "edit":     mod.EDIT,
    }

    if asset == "door":
        prompts["opening_animation"] = mod.OPENING_ANIMATION

    elif asset == "background":
        prompts["variations_base"]   = mod.VARIATIONS_BASE
        prompts["variations_edited"] = mod.VARIATIONS_EDITED

    elif asset == "question_block":
        prompts["off_state"]    = mod.OFF_STATE
        prompts["sprite_sheet"] = mod.SPRITE_SHEET

    elif asset in ("ground_enemy", "flying_enemy"):
        cycle_attr = "WALK_CYCLE" if asset == "ground_enemy" else "FLIGHT_CYCLE"
        cycle_key  = "walk_cycle" if asset == "ground_enemy" else "flight_cycle"
        prompts[cycle_key]           = getattr(mod, cycle_attr)
        prompts["idle"]              = mod.IDLE
        prompts["jump"]              = mod.JUMP
        prompts["attack"]            = mod.ATTACK
        prompts["hurt"]              = mod.HURT
        prompts["full_sprite_sheet"] = mod.FULL_SPRITE_SHEET

    elif asset == "player":
        prompts["walk_cycle"]        = mod.WALK_CYCLE
        prompts["idle"]              = mod.IDLE
        prompts["jump"]              = mod.JUMP
        prompts["attack"]            = mod.ATTACK
        prompts["hurt"]              = mod.HURT
        prompts["door_entry"]        = mod.DOOR_ENTRY
        prompts["full_sprite_sheet"] = mod.FULL_SPRITE_SHEET

    return prompts


def _build_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("OPENAI_API_KEY not found. Make sure it is set in your .env file.")
    return OpenAI(api_key=api_key)


def _bytes_to_png_file(img_bytes: bytes) -> tuple[bytes, str]:
    buf = io.BytesIO()
    Image.open(io.BytesIO(img_bytes)).save(buf, format="PNG")
    return buf.getvalue(), "image.png"


TALL_STEPS = {
    "opening_animation",
    "jump", "attack", "walk_cycle", "flight_cycle", "door_entry",
    "full_sprite_sheet", "sprite_sheet",
}


def _call_generate(client: OpenAI, model: str, prompt: str, size: str = "1024x1024") -> bytes:
    response = client.images.generate(
        model=model,
        prompt=prompt,
        size=size,
        quality="medium",
        output_format="png",
    )
    return base64.b64decode(response.data[0].b64_json)


def _call_edit(client: OpenAI, model: str, prompt: str, image_parts: list[bytes], size: str = "1024x1024") -> bytes:
    png_files = [_bytes_to_png_file(b) for b in image_parts]

    if len(png_files) == 1:
        img_arg = ("image.png", png_files[0][0], "image/png")
    else:
        img_arg = [("image.png", data, "image/png") for data, _ in png_files]

    response = client.images.edit(
        model=model,
        image=img_arg,
        prompt=prompt,
        size=size,
        output_format="png",
    )
    return base64.b64decode(response.data[0].b64_json)


def _call_api(
    client: OpenAI,
    model: str,
    prompt: str,
    image_parts: list[bytes] | None = None,
    size: str = "1024x1024",
) -> bytes:
    if image_parts:
        return _call_edit(client, model, prompt, image_parts, size)
    return _call_generate(client, model, prompt, size)


def _call_api_safe(
    client: OpenAI,
    model: str,
    prompt: str,
    image_parts: list[bytes] | None = None,
    pbar: tqdm | None = None,
    size: str = "1024x1024",
) -> bytes | None:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return _call_api(client, model, prompt, image_parts, size)
        except Exception as exc:
            msg = str(exc).lower()
            if any(k in msg for k in RETRYABLE):
                if pbar:
                    pbar.write(f"  [retry {attempt}/{MAX_RETRIES}] {exc}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    pbar.write(f"\n  [failed after {MAX_RETRIES} attempts]\n  Prompt was:\n{prompt}\n")
                    return None
            else:
                raise
    return None


def _save_image(img_bytes: bytes, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(img_bytes)).save(path, format="PNG")


def _load_existing(path: Path) -> bytes | None:
    if path.exists():
        return path.read_bytes()
    return None


def run_pipeline(asset: str, style_idx: int, model: str, output_dir: Path) -> None:
    client  = _build_client()
    prompts = get_prompts(asset, style_idx)

    with tqdm(total=len(prompts), desc=f"{asset} style{style_idx}", unit="call") as pbar:

        def call(key: str, path: Path, image_parts: list[bytes] | None = None) -> bytes | None:
            existing = _load_existing(path)
            if existing is not None:
                pbar.set_postfix_str(f"{key} (skipped)")
                pbar.update(1)
                return existing
            pbar.set_postfix_str(key)
            size = "1536x1024" if key in TALL_STEPS else "1024x1024"
            result = _call_api_safe(client, model, prompts[key], image_parts, pbar, size)
            pbar.update(1)
            if result:
                _save_image(result, path)
            return result

        gen_bytes = call("generate", output_dir / "01_generated.png")
        if gen_bytes is None:
            sys.exit("Generation failed – aborting.")

        edit_bytes = call("edit", output_dir / "02_edited.png", [gen_bytes])
        if edit_bytes is None:
            pbar.write("  [warn] Edit failed – falling back to generated image.")
            edit_bytes = gen_bytes

        if asset == "door":
            call("opening_animation", output_dir / "03_opening_animation.png", [edit_bytes])

        elif asset == "background":
            call("variations_base",   output_dir / "03_variations_base.png",  [gen_bytes])
            call("variations_edited", output_dir / "04_variations_edited.png", [edit_bytes])

        elif asset == "question_block":
            off_bytes = call("off_state", output_dir / "03_off_state.png", [edit_bytes])
            context = [edit_bytes] + ([off_bytes] if off_bytes else [])
            call("sprite_sheet", output_dir / "04_sprite_sheet.png", context)

        elif asset in ("ground_enemy", "flying_enemy"):
            cycle_key   = "walk_cycle" if asset == "ground_enemy" else "flight_cycle"
            cycle_bytes = call(cycle_key, output_dir / f"03_{cycle_key}.png", [edit_bytes])

            anim_context = [edit_bytes] + ([cycle_bytes] if cycle_bytes else [])
            for phase, anim_key in enumerate(("idle", "jump", "attack", "hurt"), start=4):
                call(anim_key, output_dir / f"{phase:02d}_{anim_key}.png", anim_context)

            call("full_sprite_sheet", output_dir / f"{4+4:02d}_full_sprite_sheet.png", [edit_bytes])

        elif asset == "player":
            cycle_bytes = call("walk_cycle", output_dir / "03_walk_cycle.png", [edit_bytes])

            anim_context = [edit_bytes] + ([cycle_bytes] if cycle_bytes else [])
            for phase, anim_key in enumerate(("idle", "jump", "attack", "hurt"), start=4):
                call(anim_key, output_dir / f"{phase:02d}_{anim_key}.png", anim_context)

            call("door_entry",        output_dir / "08_door_entry.png",        [edit_bytes])
            call("full_sprite_sheet", output_dir / "09_full_sprite_sheet.png", [edit_bytes])

    print(f"\n✅  Done → {output_dir.resolve()}")


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate game assets using the OpenAI image API.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--asset", "-a", choices=list(ASSET_MODULES.keys()),
                   help="Asset to generate. Omit to generate all assets.")
    p.add_argument("--style", "-s", type=int, choices=[1, 2, 3],
                   help="1=8-bit (32px)  2=16-bit (48px)  3=Modern 2D (1024px). Omit to run all styles.")
    p.add_argument("--model", "-m", default=DEFAULT_MODEL)
    p.add_argument("--output", "-o", default=None,
                   help="Output directory. Default: ./output_gpt/<asset>_style<N>_run<N>/")
    p.add_argument("--runs", "-r", type=int, default=DEFAULT_RUNS,
                   help=f"Number of independent generation runs. Default: {DEFAULT_RUNS}")
    return p


def main() -> None:
    args = _build_parser().parse_args()

    assets      = [args.asset] if args.asset else list(ASSET_MODULES.keys())
    styles      = [args.style] if args.style else [1, 2, 3]
    base_output = Path(args.output) if args.output else Path(__file__).parent.parent / "outputs" / "gpt"

    for run in range(1, args.runs + 1):
        if args.runs > 1:
            print(f"\n{'─'*60}\n  Run {run}/{args.runs}\n{'─'*60}")
        for asset in assets:
            for style in styles:
                if args.output:
                    output_dir = base_output / f"run{run:02d}" if args.runs > 1 else base_output
                else:
                    run_suffix = f"_run{run:02d}" if args.runs > 1 else ""
                    output_dir = base_output / f"{asset}_style{style}{run_suffix}"
                run_pipeline(asset=asset, style_idx=style, model=args.model, output_dir=output_dir)


if __name__ == "__main__":
    main()
