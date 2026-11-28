"""Lệnh genvideo: doctor | plan | generate — MiniMax-H3 (FreeVideo) chạy cục bộ."""
import argparse
import json
from pathlib import Path

from video_studio import contract, genvideo
from video_studio.contract import VideoStudioError
from . import presets, run

DEFAULT_HINTS = {contract.ENGINE_ERROR: "video-studio genvideo doctor", contract.CONTRACT_ERROR:
                 "video-studio genvideo --help", contract.STATION_MISSING: genvideo.DOCS_HINT}


def _doctor(_args):
    genvideo.require_platform()
    python, entry, home = genvideo.resources()
    engine = home.parent
    genvideo.require_models(home)
    genvideo.tools()
    gpu = genvideo.gpu_info()
    if gpu is None:
        raise genvideo.with_hint(genvideo.StationMissing("nvidia-smi is missing or reports no NVIDIA GPU."),
                                 genvideo.DOCS_HINT)
    ram = genvideo.ram_status()
    lock = genvideo.load_lock()
    commit = genvideo.pinned_commit(engine)
    try:
        prepared = json.loads((home / "machine.json").read_text(encoding="utf-8")).get("prepared_format")
    except (OSError, ValueError):
        prepared = None
    return {"engine": {"freevideo": genvideo.engine_version(lock), "commit": commit,
                       "lock_match": commit == lock["upstream"]["sha"], "prepared_format": prepared},
            "gpu": gpu, "ram_gib": ram["total"], "ram_available_gib": ram["available"],
            "ram_ok": ram["ok"], "models_ok": True, "ffmpeg": True, "contract": genvideo.CONTRACT}


MIN_VRAM_GIB = 11.5
MEASURED_ON = "RTX 4070 12 GB, RAM 64 GB"


def _plan(args):
    spec = presets.resolve(args.preset, args.seconds)
    ram = genvideo.require_ram()
    gpu = genvideo.gpu_info()
    reason = None
    if gpu is None:
        fits, reason = None, "GPU not readable (not Windows or no nvidia-smi); cannot judge whether it fits."
    elif gpu["vram_gib"] < MIN_VRAM_GIB:
        fits, reason = False, f"GPU VRAM {gpu['vram_gib']} GiB is below the {MIN_VRAM_GIB} GiB the clips were measured on."
    else:
        fits = True
    result = {"preset": spec["name"], "width": spec["width"], "height": spec["height"], "seconds": spec["seconds"],
              "two_pass": True, "base_steps": presets.BASE_STEPS, "refine_steps": presets.REFINE_STEPS,
              "upscale_factor": spec["upscale_factor"], "fits": fits, "measured_on": MEASURED_ON,
              "ram_available_gib": ram["available"], "expected_seconds": spec["expected_seconds"],
              "source": presets.SOURCE, "new_prompt_extra_seconds": presets.NEW_PROMPT_EXTRA_SECONDS}
    if gpu is not None:
        result["gpu"] = {"name": gpu["name"], "vram_gib": gpu["vram_gib"]}
    if reason:
        result["reason"] = reason
    return result


def _generate(args):
    result = run.generate(args.prompt_file, args.out, preset=args.preset, seconds=args.seconds, seed=args.seed,
                          scene_id=args.scene_id, first_frame=args.first_frame, last_frame=args.last_frame,
                          timeout=args.timeout)
    contract.log(f"Đã sinh clip: {result['outputs'][0]['path']}")
    return result


def _execute(args):
    return {"doctor": _doctor, "plan": _plan, "generate": _generate}[args.action](args)


def build_parser():
    parser = argparse.ArgumentParser(prog="video-studio genvideo", description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    doctor = actions.add_parser("doctor", help="Kiểm engine, model, GPU, RAM và khớp bản ghim")
    plan = actions.add_parser("plan", help="Xem preset, thời gian dự kiến và RAM trước khi sinh")
    gen = actions.add_parser("generate", help="Sinh một clip từ prompt (và ảnh đầu/cuối)")
    for sub in (plan, gen):
        sub.add_argument("--preset", help=f"{' | '.join(presets.PRESETS)} (mặc định {presets.DEFAULT})")
        sub.add_argument("--seconds", type=int, help="độ dài clip; draft 4-5 s, final/quality 4-8 s")
    gen.add_argument("--prompt-file", required=True, type=Path, help="Văn bản prompt (trong trạm, ≤ 64 KiB)")
    gen.add_argument("--out", required=True, type=Path, help="Thư mục ra (trong trạm)")
    gen.add_argument("--first-frame", type=Path, help="Ảnh khung đầu (png/jpg/jpeg/webp, trong trạm)")
    gen.add_argument("--last-frame", type=Path, help="Ảnh khung cuối (png/jpg/jpeg/webp, trong trạm)")
    gen.add_argument("--seed", type=int, default=run.DEFAULT_SEED)
    gen.add_argument("--scene-id", default=run.DEFAULT_SCENE, help="Mã cảnh; tên file ra là <mã>-<seed>.mp4")
    gen.add_argument("--timeout", type=int, default=run.DEFAULT_TIMEOUT, help="Giây, 60-14400 (mặc định 2400)")
    for sub in (doctor, plan, gen):
        sub.add_argument("--json", action="store_true")
    return parser


def main(argv=None):
    args, rc = contract.parse(build_parser(), argv)
    if args is None:
        return rc
    failure = []

    def call(parsed):
        # contract.run has no hint field, so a failure travels as an `ok: false` result and keeps its own exit code.
        try:
            return _execute(parsed)
        except VideoStudioError as exc:
            failure.append(exc)
            contract.log(f"[video-studio] LỖI ({exc.code}): {exc}")
            hint = getattr(exc, "hint", None) or DEFAULT_HINTS[exc.code]
            return {"ok": False, "code": exc.code, "error": str(exc), "hint": hint}

    status = contract.run(call, args, as_json=args.json)
    return failure[0].code if failure else status
