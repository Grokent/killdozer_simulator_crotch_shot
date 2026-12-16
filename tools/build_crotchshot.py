#!/usr/bin/env python3
"""Build the Crotch Shot mod overlay (dist/crotchshot.kdp).

Usage:
  python3 tools/build_crotchshot.py [--out PATH] [--orig PCK]
                                    [--skip-extract] [--skip-apply]

The default pristine PCK is backup/killdozer_simulator.pck.orig when present,
otherwise the Steam install (override with KILLDOZER_GAME_DIR or --orig).
The resulting .kdp is installed into the modloader's mods/ directory.
"""
from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import apply_crotchshot  # noqa: E402
import build_overlay  # noqa: E402
import extract_pck  # noqa: E402

ROOT = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(ROOT, "dist", "crotchshot.kdp")

EXPECTED_CHANGED = {
    "res://src/game/upgrades.gd",
    "res://src/game/garage.gd",
    "res://src/game/card_code.gd",
    "res://src/game/upgrade_icons.gd",
    "res://src/game/spikes.gd",
    "res://src/game/lasers.gd",
    "res://src/game/arcs.gd",
    "res://src/game/run_stats.gd",
    "res://src/audio.gd",
    "res://src/game/hud.gd",
    "res://src/game/achievements.gd",
    "res://src/game/game_over.gd",
    "res://assets/sounds/sounds.json",
}
EXPECTED_ADDED = {
    "res://src/crotch_shots.gd",
    "res://assets/sounds/crotch_shot.ogg",
    "res://assets/sounds/crotch_master.ogg",
    "res://assets/sounds/crotch_domination.ogg",
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build the Crotch Shot .kdp overlay for the Killdozer Simulator modloader."
    )
    ap.add_argument("--out", default=DEFAULT_OUT, help="output .kdp path")
    ap.add_argument(
        "--orig",
        default=None,
        help="pristine killdozer_simulator.pck (default: backup or Steam install)",
    )
    ap.add_argument(
        "--skip-extract",
        action="store_true",
        help="reuse an existing extracted_game/ tree",
    )
    ap.add_argument(
        "--skip-apply",
        action="store_true",
        help="reuse an existing build_game_crotchshot/ tree",
    )
    args = ap.parse_args(argv)
    orig = args.orig or build_overlay.ORIG_PCK
    if not os.path.isfile(orig):
        raise SystemExit(
            f"[crotchshot] pristine game PCK not found: {orig}\n"
            "Set KILLDOZER_GAME_DIR or pass --orig."
        )

    if not args.skip_extract and not os.path.isdir(apply_crotchshot.PRISTINE):
        print(f"[crotchshot] extracting pristine game to {apply_crotchshot.PRISTINE} ...")
        extract_pck.extract(orig, apply_crotchshot.PRISTINE)

    if not args.skip_apply:
        apply_crotchshot.main()

    if not os.path.isdir(apply_crotchshot.BUILD):
        raise SystemExit(
            f"[crotchshot] missing build tree {apply_crotchshot.BUILD}; "
            "run without --skip-apply first"
        )

    info = build_overlay.build_overlay(orig, apply_crotchshot.BUILD, args.out)
    changed = set(info["changed"])
    added = set(info["added"])
    if changed != EXPECTED_CHANGED:
        raise SystemExit(
            "[crotchshot] unexpected changed file set:\n"
            f"  missing={sorted(EXPECTED_CHANGED - changed)}\n"
            f"  extra={sorted(changed - EXPECTED_CHANGED)}"
        )
    if added != EXPECTED_ADDED:
        raise SystemExit(
            "[crotchshot] unexpected added file set:\n"
            f"  missing={sorted(EXPECTED_ADDED - added)}\n"
            f"  extra={sorted(added - EXPECTED_ADDED)}"
        )
    out_abs = os.path.abspath(args.out)
    print(f"[crotchshot] overlay ready: {out_abs}")
    print(f"[crotchshot] install with modloader: python3 kdmod.py install {out_abs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
