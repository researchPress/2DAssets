"""
Generates game assets using local Qwen HuggingFace models. Output goes to outputs/qwen/.
Loads text-to-image and edit models sequentially to stay within VRAM limits.
Optionally uploads each image to GCS immediately after saving (--bucket / --no-upload).
"""

import argparse
import gc
import io
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

import torch
from google.cloud import storage as gcs
from PIL import Image
from tqdm import tqdm

from prompts import block_tiles, background, door, question_block, ground_enemy, flying_enemy, player

TEXT2IMG_MODEL = "Qwen/Qwen-Image-2512"
EDIT_MODEL     = "Qwen/Qwen-Image-Edit-2511"

DEFAULT_RUNS   = 5
DEFAULT_BUCKET = "qwen-cog"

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
RETRYABLE   = ("out of memory", "cuda", "oom", "no_image_part")

TEXT2IMG_STEPS     = 50
TEXT2IMG_CFG       = 4.0
TEXT2IMG_SIZE      = (1024, 1024)
TEXT2IMG_NEG       = " "

EDIT_STEPS         = 40
EDIT_CFG           = 4.0
EDIT_GUIDANCE      = 1.0
EDIT_NEG           = " "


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


def _get_device_and_dtype() -> tuple[str, torch.dtype]:
    if torch.cuda.is_available():
        return "cuda", torch.bfloat16
    return "cpu", torch.float32


def load_text2img_pipeline():
    from diffusers import DiffusionPipeline

    device, dtype = _get_device_and_dtype()
    print(f"Loading {TEXT2IMG_MODEL} on {device} ({dtype}) …")
    pipe = DiffusionPipeline.from_pretrained(TEXT2IMG_MODEL, torch_dtype=dtype).to(device)
    return pipe


def load_edit_pipeline():
    from diffusers import QwenImageEditPlusPipeline

    device, dtype = _get_device_and_dtype()
    print(f"Loading {EDIT_MODEL} on {device} ({dtype}) …")
    pipe = QwenImageEditPlusPipeline.from_pretrained(EDIT_MODEL, torch_dtype=dtype)
    pipe.to(device)
    pipe.set_progress_bar_config(disable=None)
    return pipe


def unload_pipeline(pipe) -> None:
    del pipe
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
    print("Model unloaded, VRAM freed.\n")


def _save_image(img: Image.Image, path: Path,
                bucket: gcs.Bucket | None = None,
                base_output: Path | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")
    if bucket is not None and base_output is not None:
        try:
            _upload_to_gcs(bucket, path, base_output)
        except Exception as exc:
            print(f"  [warn] GCS upload failed for {path.name}: {exc}")


def _load_existing_bytes(path: Path) -> bytes | None:
    if path.exists():
        return path.read_bytes()
    return None


def _load_existing_pil(path: Path) -> Image.Image | None:
    if path.exists():
        return Image.open(path).convert("RGB")
    return None


def _bytes_to_pil(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGB")


def _pil_to_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _gcs_blob_name(local_path: Path, base_output: Path) -> str:
    rel          = local_path.relative_to(base_output)
    parts        = list(rel.parts)
    stem         = Path(parts[-1]).stem
    folder_parts = "_".join(parts[:-1])
    prefix       = base_output.name
    return f"{prefix}_{folder_parts}_{stem}.png"


def _upload_to_gcs(bucket: gcs.Bucket, local_path: Path, base_output: Path) -> None:
    blob_name = _gcs_blob_name(local_path, base_output)
    blob = bucket.blob(blob_name)
    blob.upload_from_filename(str(local_path), content_type="image/png")


def _call_text2img(pipe, prompt: str, seed: int | None = None) -> Image.Image:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    kwargs = dict(
        prompt=prompt,
        negative_prompt=TEXT2IMG_NEG,
        width=TEXT2IMG_SIZE[0],
        height=TEXT2IMG_SIZE[1],
        num_inference_steps=TEXT2IMG_STEPS,
        true_cfg_scale=TEXT2IMG_CFG,
    )
    if seed is not None:
        kwargs["generator"] = torch.Generator(device=device).manual_seed(seed)
    return pipe(**kwargs).images[0]


def _call_edit(pipe, prompt: str, images: list[Image.Image], seed: int | None = None) -> Image.Image:
    kwargs = dict(
        image=images if len(images) > 1 else images[0],
        prompt=prompt,
        negative_prompt=EDIT_NEG,
        true_cfg_scale=EDIT_CFG,
        guidance_scale=EDIT_GUIDANCE,
        num_inference_steps=EDIT_STEPS,
        num_images_per_prompt=1,
    )
    if seed is not None:
        kwargs["generator"] = torch.manual_seed(seed)
    with torch.inference_mode():
        return pipe(**kwargs).images[0]


def _call_safe(fn, *args, pbar: tqdm | None = None, **kwargs) -> Image.Image | None:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            msg = str(exc).lower()
            if any(k in msg for k in RETRYABLE):
                if pbar:
                    pbar.write(f"  [retry {attempt}/{MAX_RETRIES}] {exc}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    if pbar:
                        pbar.write(f"\n  [failed after {MAX_RETRIES} attempts]")
                    return None
            else:
                raise
    return None


def run_pipeline(asset: str, style_idx: int, output_dir: Path,
                 text2img_pipe, edit_pipe,
                 bucket: gcs.Bucket | None = None,
                 base_output: Path | None = None) -> None:
    prompts = get_prompts(asset, style_idx)

    steps = list(prompts.keys())
    with tqdm(total=len(steps), desc=f"{asset} style{style_idx}", unit="step") as pbar:

        gen_path = output_dir / "01_generated.png"
        gen_img = _load_existing_pil(gen_path)
        if gen_img is not None:
            pbar.set_postfix_str("generate (skipped)")
        else:
            pbar.set_postfix_str("generate")
            gen_img = _call_safe(_call_text2img, text2img_pipe,
                                 prompts["generate"], pbar=pbar)
            if gen_img is None:
                pbar.write("  ✗ Generation failed – aborting this asset.")
                return
            _save_image(gen_img, gen_path, bucket, base_output)
        gen_bytes = _pil_to_bytes(gen_img)
        pbar.update(1)

        def edit_call(key: str, path: Path,
                      image_parts_bytes: list[bytes]) -> tuple[Image.Image | None, bytes | None]:
            existing = _load_existing_pil(path)
            if existing is not None:
                pbar.set_postfix_str(f"{key} (skipped)")
                pbar.update(1)
                return existing, _pil_to_bytes(existing)
            pbar.set_postfix_str(key)
            pil_inputs = [_bytes_to_pil(b) for b in image_parts_bytes]
            result = _call_safe(_call_edit, edit_pipe, prompts[key],
                                pil_inputs, pbar=pbar)
            pbar.update(1)
            if result is not None:
                _save_image(result, path, bucket, base_output)
                return result, _pil_to_bytes(result)
            return None, None

        edit_img, edit_bytes = edit_call("edit", output_dir / "02_edited.png", [gen_bytes])
        if edit_img is None:
            pbar.write("  [warn] Edit failed – falling back to generated image.")
            edit_img, edit_bytes = gen_img, gen_bytes

        if asset == "door":
            edit_call("opening_animation",
                      output_dir / "03_opening_animation.png", [edit_bytes])

        elif asset == "background":
            edit_call("variations_base",
                      output_dir / "03_variations_base.png", [gen_bytes])
            edit_call("variations_edited",
                      output_dir / "04_variations_edited.png", [edit_bytes])

        elif asset == "question_block":
            off_img, off_bytes = edit_call(
                "off_state", output_dir / "03_off_state.png", [edit_bytes])
            context = [edit_bytes] + ([off_bytes] if off_bytes else [])
            edit_call("sprite_sheet",
                      output_dir / "04_sprite_sheet.png", context)

        elif asset in ("ground_enemy", "flying_enemy"):
            cycle_key = "walk_cycle" if asset == "ground_enemy" else "flight_cycle"
            _, cycle_bytes = edit_call(
                cycle_key, output_dir / f"03_{cycle_key}.png", [edit_bytes])

            anim_context = [edit_bytes] + ([cycle_bytes] if cycle_bytes else [])
            for phase, anim_key in enumerate(("idle", "jump", "attack", "hurt"), start=4):
                edit_call(anim_key,
                          output_dir / f"{phase:02d}_{anim_key}.png", anim_context)

            edit_call("full_sprite_sheet",
                      output_dir / f"{4+4:02d}_full_sprite_sheet.png", [edit_bytes])

        elif asset == "player":
            _, cycle_bytes = edit_call(
                "walk_cycle", output_dir / "03_walk_cycle.png", [edit_bytes])

            anim_context = [edit_bytes] + ([cycle_bytes] if cycle_bytes else [])
            for phase, anim_key in enumerate(("idle", "jump", "attack", "hurt"), start=4):
                edit_call(anim_key,
                          output_dir / f"{phase:02d}_{anim_key}.png", anim_context)

            edit_call("door_entry",
                      output_dir / "08_door_entry.png", [edit_bytes])
            edit_call("full_sprite_sheet",
                      output_dir / "09_full_sprite_sheet.png", [edit_bytes])

    print(f"\n✅  Done → {output_dir.resolve()}")


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate game assets using Qwen HuggingFace image models.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--asset", "-a", choices=list(ASSET_MODULES.keys()),
                   help="Asset to generate. Omit to generate all assets.")
    p.add_argument("--style", "-s", type=int, choices=[1, 2, 3],
                   help="1=8-bit (32px)  2=16-bit (48px)  3=Modern 2D (1024px). "
                        "Omit to run all styles.")
    p.add_argument("--output", "-o", default=None,
                   help="Output directory. Default: ./output_qwen/<asset>_style<N>_run<NN>/")
    p.add_argument("--runs", "-r", type=int, default=DEFAULT_RUNS,
                   help=f"Number of independent generation runs. Default: {DEFAULT_RUNS}")
    p.add_argument("--text2img-model", default=TEXT2IMG_MODEL,
                   help=f"Text-to-image model (default: {TEXT2IMG_MODEL})")
    p.add_argument("--edit-model", default=EDIT_MODEL,
                   help=f"Image edit model (default: {EDIT_MODEL})")
    p.add_argument("--bucket", "-b", default=DEFAULT_BUCKET,
                   help=f"GCS bucket name to upload images to (default: {DEFAULT_BUCKET}). "
                        "Pass empty string to disable: --bucket ''")
    p.add_argument("--no-upload", action="store_true",
                   help="Disable GCS upload entirely (save to local disk only)")
    return p


def main() -> None:
    args = _build_parser().parse_args()

    assets      = [args.asset] if args.asset else list(ASSET_MODULES.keys())
    styles      = [args.style] if args.style else [1, 2, 3]
    base_output = Path(args.output) if args.output else Path(__file__).parent.parent / "outputs" / "qwen"

    bucket: gcs.Bucket | None = None
    if not args.no_upload and args.bucket:
        print(f"  Connecting to GCS bucket: gs://{args.bucket} …")
        gcs_client = gcs.Client(project="akcit-gaming-486403")
        bucket = gcs_client.bucket(args.bucket)
        print(f"  GCS ready — images will be uploaded immediately after generation.\n")
    else:
        print("  GCS upload disabled — saving to local disk only.\n")

    jobs: list[tuple[str, int, Path]] = []
    for run in range(1, args.runs + 1):
        for asset in assets:
            for style in styles:
                if args.output:
                    output_dir = base_output / f"run{run:02d}" if args.runs > 1 else base_output
                else:
                    run_suffix = f"_run{run:02d}" if args.runs > 1 else ""
                    output_dir = base_output / f"{asset}_style{style}{run_suffix}"
                jobs.append((asset, style, output_dir))

    needs_gen = any(
        not (od / "01_generated.png").exists() for _, _, od in jobs
    )

    if needs_gen:
        print(f"\n{'═'*60}")
        print(f"  Phase 1 / 2 — Text-to-Image  ({args.text2img_model})")
        print(f"{'═'*60}\n")

        text2img_pipe = load_text2img_pipeline()

        for asset, style, output_dir in jobs:
            gen_path = output_dir / "01_generated.png"
            if gen_path.exists():
                print(f"  [skip] {gen_path}")
                continue

            prompts = get_prompts(asset, style)
            output_dir.mkdir(parents=True, exist_ok=True)
            print(f"  Generating {gen_path} …")
            img = _call_safe(_call_text2img, text2img_pipe, prompts["generate"])
            if img is not None:
                _save_image(img, gen_path, bucket, base_output)
                print(f"    ✓ saved{' + uploaded' if bucket else ''}")
            else:
                print(f"    ✗ failed")

        unload_pipeline(text2img_pipe)
    else:
        print("\n  All 01_generated.png files exist — skipping text-to-image phase.\n")

    print(f"\n{'═'*60}")
    print(f"  Phase 2 / 2 — Image Editing  ({args.edit_model})")
    print(f"{'═'*60}\n")

    edit_pipe = load_edit_pipeline()

    for asset, style, output_dir in jobs:
        run_pipeline(asset=asset, style_idx=style, output_dir=output_dir,
                     text2img_pipe=None, edit_pipe=edit_pipe,
                     bucket=bucket, base_output=base_output)

    unload_pipeline(edit_pipe)

    print(f"\n{'═'*60}")
    print(f"  All done.")
    print(f"{'═'*60}")


if __name__ == "__main__":
    main()
