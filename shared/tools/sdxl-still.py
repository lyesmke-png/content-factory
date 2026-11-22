#!/usr/bin/env python3
"""Generate one still with SDXL base 1.0, as a measured alternative to Wan.

Why this file exists: the pictures in the first cut of KD-001 are the weakest
layer of it, and the reason is structural rather than a bad prompt. Wan 2.1
1.3B is a VIDEO model, and we are asking it for single frames. A 1.3B video
model spends most of its capacity on motion, so for a still it is competing
with image models many times its effective size - which is why anatomy breaks
at 512, the style collapses at 640, and 768 is a floor we cannot go below.

SDXL base 1.0 is ~2.6B parameters of image model, native at 1024, and its
licence (CreativeML OpenRAIL++-M) permits commercial use - which is a hard
requirement here, not a preference.

It does NOT fit in 4GB of VRAM, so ComfyUI streams it with --lowvram. That is
the trade this file is here to measure: more quality per step against fewer
steps per minute. Record the numbers in STACK_DECISION.md either way, and if
Wan wins, this file stays as the evidence that it was tested.

    python shared/tools/sdxl-still.py --prompt "..." --avoid "..." --out test
"""
import argparse
import json
import time
import urllib.request

import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location(
    "wan_still", pathlib.Path(__file__).resolve().with_name("wan-still.py"))
wan_still = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wan_still)

HOST = wan_still.HOST
CKPT = "sd_xl_base_1.0.safetensors"

# The same locked style and room as the Wan path, word for word. If the two
# models are given different prompts the comparison measures the prompt.
STYLE, ENV, NEG = wan_still.STYLE, wan_still.ENV, wan_still.NEG


def node(ct, inp):
    return {"class_type": ct, "inputs": inp}


def build(pos, neg, w, h, steps, cfg, seed, prefix, ref="", denoise=1.0):
    # `ref` is the character sheet, and it is the whole point of this path.
    # The model has no memory between shots: given the same sentence twice it
    # invents a different cat, which is what makes the first cut unpublishable
    # as a series. IPAdapter is the proper fix and needs a custom node the
    # owner has to approve installing. img2img needs nothing that is not
    # already here: start the sampler from the approved picture instead of
    # from noise, and spend only part of the schedule moving away from it.
    # Weaker than IPAdapter - the pose and framing come along with the
    # identity - but it is available today and it is measurable.
    latent = (node("VAEEncode", {"pixels": ["20", 0], "vae": ["1", 2]}) if ref
              else node("EmptyLatentImage", {"width": w, "height": h,
                                             "batch_size": 1}))
    g = {
        "1": node("CheckpointLoaderSimple", {"ckpt_name": CKPT}),
        "4": node("CLIPTextEncode", {"clip": ["1", 1], "text": pos}),
        "5": node("CLIPTextEncode", {"clip": ["1", 1], "text": neg}),
        "6": latent,
        "7": node("KSampler", {"model": ["1", 0], "positive": ["4", 0],
                               "negative": ["5", 0], "latent_image": ["6", 0],
                               "seed": seed, "steps": steps, "cfg": cfg,
                               "sampler_name": "dpmpp_2m", "scheduler": "karras",
                               "denoise": denoise}),
        "8": node("VAEDecode", {"samples": ["7", 0], "vae": ["1", 2]}),
        "9": node("SaveImage", {"images": ["8", 0], "filename_prefix": prefix}),
    }
    if ref:
        g["20"] = node("LoadImage", {"image": ref, "upload": "image"})
        g["21"] = node("ImageScale", {"image": ["20", 0], "width": w,
                                      "height": h, "upscale_method": "lanczos",
                                      "crop": "center"})
        g["6"]["inputs"]["pixels"] = ["21", 0]
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--avoid", default="")
    ap.add_argument("--out", default="sdxl-still")
    ap.add_argument("--size", type=int, default=1024, help="SDXL is native here")
    ap.add_argument("--steps", type=int, default=25)
    ap.add_argument("--cfg", type=float, default=7.0)
    ap.add_argument("--seed", type=int, default=20261122)
    ap.add_argument("--ref", default="",
                    help="filename in ComfyUI/input: the approved picture of "
                         "the character, used as the sampler's starting point")
    ap.add_argument("--denoise", type=float, default=1.0,
                    help="with --ref: how far to travel from it. 1.0 ignores "
                         "it entirely, 0.3 barely changes it. The usable band "
                         "has to be measured per character, not guessed.")
    a = ap.parse_args()

    neg = (a.avoid + ", " + NEG) if a.avoid else NEG
    wf = build(STYLE + ", " + ENV + ", " + a.prompt, neg, a.size, a.size,
               a.steps, a.cfg, a.seed, a.out, a.ref, a.denoise)
    t0 = time.time()
    pid = wan_still.post("/prompt", {"prompt": wf})["prompt_id"]
    print("submitted", pid, flush=True)
    while True:
        time.sleep(5)
        h = json.loads(urllib.request.urlopen(HOST + "/history/" + pid,
                                              timeout=30).read())
        if pid in h:
            break
    st = h[pid]["status"]
    imgs = [i["filename"] for o in h[pid]["outputs"].values()
            for i in o.get("images", [])]
    print("status:", st.get("status_str"), "|", ", ".join(imgs))
    print("ELAPSED %.1f s  (%dx%d, %d steps, cfg %.1f)"
          % (time.time() - t0, a.size, a.size, a.steps, a.cfg))


if __name__ == "__main__":
    main()
