#!/usr/bin/env python3
"""Build the Crotch Shot perk mod project from the pristine extracted game.

Copies extracted_game/ -> build_game_crotchshot/, applies the Crotch Shot
patches (selectable rule perk, garage armory purchase and starting-card
support, flat-chance crotch rolls and armor-ignore hit hooks in bullet/laser/arc
weapons, multikill chain manager, HUD banner/alerts, run stats, achievements,
incident report line, announcer audio events) and installs the three original announcer OGG clips
converted unchanged from the mod author's supplied MP3 takes.  The result is a
complete runnable Godot project and the input for tools/build_crotchshot.py.
"""
from __future__ import annotations

import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRISTINE = os.path.join(ROOT, "extracted_game")
BUILD = os.path.join(ROOT, "build_game_crotchshot")
MOD = os.path.join(ROOT, "mod")

NEW_SOUNDS = {
    "crotch_shot": {
        "lufs": -13.0, "alarm": None, "dist": 4000.0, "max": 2, "gap": 0.06,
        "pv": 0.0, "prio": 5,
    },
    "crotch_master": {
        "lufs": -12.0, "alarm": None, "dist": 4000.0, "max": 1, "gap": 0.1,
        "pv": 0.0, "prio": 5,
    },
    "crotch_domination": {
        "lufs": -11.0, "alarm": None, "dist": 4000.0, "max": 1, "gap": 0.1,
        "pv": 0.0, "prio": 5,
    },
}
# Integrated loudness measured from the generated OGGs with ffmpeg ebur128.
SOUND_LOUDNESS = {"crotch_shot": -11.7, "crotch_master": -12.3, "crotch_domination": -10.9}


def replace_once(path: str, old: str, new: str, label: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"[patch error] {label}: expected 1 match in {os.path.relpath(path, BUILD)}, got {count}")
    text = text.replace(old, new, 1)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def append_text(path: str, extra: str, label: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if extra.strip() and extra.strip() in text:
        raise SystemExit(f"[patch error] {label}: block already present in {os.path.relpath(path, BUILD)}")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.rstrip("\n") + "\n" + extra)


def patch_upgrades(p: str) -> None:
    replace_once(
        p,
        '\t"drone_speed": 1.0,\n}\n',
        '\t"drone_speed": 1.0,\n'
        '\t"crotchshot": 0.0,\n'
        '}\n',
        "upgrades BASE crotchshot",
    )
    replace_once(
        p,
        '\t"all_terrain": ["ALL-TERRAIN TRACKS", "drive", 3, "Wide tracks with deep cleats. Off-road slowdown -{v} on rubble, grass, dirt and mud.", "offroad", -0.2, "%"],\n}\n',
        '\t"all_terrain": ["ALL-TERRAIN TRACKS", "drive", 3, "Wide tracks with deep cleats. Off-road slowdown -{v} on rubble, grass, dirt and mud.", "offroad", -0.2, "%"],\n'
        '\t"crotchshot": ["CROTCH SHOT", "weapon", 1, "Every hit has a 20% chance to be a crotch shot, ignoring 75% of body armor. Chain lethal crotch shots within 4 s: 3 for CROTCH MASTER, 5 for CROTCH DOMINATION. Every kill refreshes the timer.", "crotchshot", 0.75, "r"],\n'
        '}\n',
        "upgrades ALL crotchshot",
    )
    replace_once(
        p,
        'const WEIGHT := {"plating": 1.3, "engine": 1.2, "radiator": 1.15, "tank": 1.1}\n',
        'const WEIGHT := {"plating": 1.3, "engine": 1.2, "radiator": 1.15, "tank": 1.1, "crotchshot": 1.5}\n',
        "upgrades WEIGHT crotchshot",
    )


def patch_icons(p: str) -> None:
    replace_once(
        p,
        '\t\t"all_terrain": _all_terrain(ci, c, t, col)\n'
        '\t\t_:\n'
        '\t\t\tci.draw_arc(c, 18.0, 0.0, TAU, 24, _dim, LINE, true)\n',
        '\t\t"all_terrain": _all_terrain(ci, c, t, col)\n'
        '\t\t"crotchshot": _crotchshot(ci, c, t, col)\n'
        '\t\t_:\n'
        '\t\t\tci.draw_arc(c, 18.0, 0.0, TAU, 24, _dim, LINE, true)\n',
        "upgrade_icons dispatch crotchshot",
    )
    icon_fn = '''

static func _crotchshot(ci: CanvasItem, c: Vector2, t: float, col: Color) -> void:
	_pal(col)
	var pulse := 0.5 + 0.5 * sin(t * 4.2)
	var r := 14.5 + 1.2 * pulse
	for a: float in [0.0, PI * 0.5, PI, PI * 1.5]:
		ci.draw_arc(c, r, a + 0.18, a + 0.52, 6, _ink, BOLD, true)
		var d := Vector2.from_angle(a)
		_lines(ci, PackedVector2Array([c + d * (r + 2.0), c + d * (r + 5.5)]), _dim, LINE)
	var hip_l := c + Vector2(-8.5, -1.5)
	var hip_r := c + Vector2(8.5, -1.5)
	var groin := c + Vector2(0.0, 8.5)
	_lines(ci, PackedVector2Array([hip_l, c + Vector2(-5.2, 4.2), groin, c + Vector2(5.2, 4.2), hip_r]), _ink, BOLD)
	ci.draw_arc(c, 6.0, 0.0, TAU, 12, _dim, LINE, true)
	ci.draw_circle(groin, 2.2 + 0.6 * pulse, _acc)
	_flash(ci, groin, 4.5, 0.4 + 0.25 * pulse)
'''
    append_text(p, icon_fn, "upgrade_icons _crotchshot")


def patch_spikes(p: str) -> None:
    replace_once(
        p,
        'const Smooth := preload("res://src/game/smooth.gd")\n',
        'const Smooth := preload("res://src/game/smooth.gd")\n'
        'const CrotchShots := preload("res://src/crotch_shots.gd")\n',
        "spikes CrotchShots preload",
    )
    replace_once(
        p,
        '\tvar dmg := s.damage * float(s.armor[armor]) * _falloff_k(s, at)\n',
        '\tvar armor_mult: float = float(s.armor[armor])\n'
        '\tvar crotch := false\n'
        '\tif alive:\n'
        '\t\tvar ignore := _mod("crotchshot")\n'
        '\t\tif ignore > 0.0 and CrotchShots.roll_hit(p):\n'
        '\t\t\tcrotch = true\n'
        '\t\t\tarmor_mult = CrotchShots.armor_multiplier(armor_mult, ignore)\n'
        '\tvar dmg := s.damage * armor_mult * _falloff_k(s, at)\n',
        "spikes _hit_person crotch armor ignore",
    )
    replace_once(
        p,
        '\tvar killed: bool = _people.projectile_hit(p, dmg, s.dir, at, z)\n'
        '\tif s.hot and _people.has_method("ignite_person"):\n'
        '\t\t_people.ignite_person(p)\n'
        '\t_people.set("by", "")\n',
        '\tvar killed: bool = _people.projectile_hit(p, dmg, s.dir, at, z)\n'
        '\tif s.hot and _people.has_method("ignite_person"):\n'
        '\t\t_people.ignite_person(p)\n'
        '\t_people.set("by", "")\n'
        '\tif crotch:\n'
        '\t\tCrotchShots.register_hit(p, at, killed, _game)\n',
        "spikes _hit_person crotch register",
    )


def patch_lasers(p: str) -> None:
    # preload near the other script constants at the top of lasers.gd
    replace_once(
        p,
        'const Replay := preload("res://src/replay/replay.gd")\n',
        'const Replay := preload("res://src/replay/replay.gd")\n'
        'const CrotchShots := preload("res://src/crotch_shots.gd")\n',
        "lasers CrotchShots preload",
    )
    replace_once(
        p,
        '\t\t\tvar dmg := float(def["damage"]) * k * float(arm[clampi(int(p.armor), 0, arm.size() - 1)])\n',
        '\t\t\tvar armor_mult: float = float(arm[clampi(int(p.armor), 0, arm.size() - 1)])\n'
        '\t\t\tvar crotch := false\n'
        '\t\t\tif alive and (by == "laser" or by == "lasers" or by == "lasersentry"):\n'
        '\t\t\t\tvar ignore := float(mods.get("crotchshot", 0.0))\n'
        '\t\t\t\tif ignore > 0.0 and CrotchShots.roll_hit(p):\n'
        '\t\t\t\t\tcrotch = true\n'
        '\t\t\t\t\tarmor_mult = CrotchShots.armor_multiplier(armor_mult, ignore)\n'
        '\t\t\tvar dmg := float(def["damage"]) * k * armor_mult\n',
        "lasers _burn crotch armor ignore",
    )
    replace_once(
        p,
        '\t\t\tif not pulse or killed or float(p.charred) >= IGNITE_AT:\n'
        '\t\t\t\t_people.ignite_person(p)\n'
        '\t\t\t_people.set("by", "")\n',
        '\t\t\tif not pulse or killed or float(p.charred) >= IGNITE_AT:\n'
        '\t\t\t\t_people.ignite_person(p)\n'
        '\t\t\t_people.set("by", "")\n'
        '\t\t\tif crotch:\n'
        '\t\t\t\tCrotchShots.register_hit(p, at, killed)\n',
        "lasers _burn crotch register",
    )


def patch_garage(p: str) -> None:
    replace_once(
        p,
        '\t"incendiary": 66, "hot_blade": 66, "chain": 66, "hardpoint": 66,\n',
        '\t"incendiary": 66, "hot_blade": 66, "chain": 66, "hardpoint": 66, "crotchshot": 66,\n',
        "garage LOCKED crotchshot",
    )


def patch_card_code(p: str) -> None:
    replace_once(
        p,
        '\t\t"mk2", "mk3", "mk4", "mk5", "mk6"]\n',
        '\t\t"mk2", "mk3", "mk4", "mk5", "mk6", "crotchshot"]\n',
        "card_code START_CARDS crotchshot",
    )
    replace_once(
        p,
        '\t\tif at >= START_MK:\n'
        '\t\t\tn += at - START_MK + 1\n',
        '\t\tif at >= START_MK and id.begins_with("mk"):\n'
        '\t\t\tn += at - START_MK + 1\n',
        "card_code starts_cards non-mk start card",
    )


def patch_arcs(p: str) -> None:
    replace_once(
        p,
        'const Spikes := preload("res://src/game/spikes.gd")\n',
        'const Spikes := preload("res://src/game/spikes.gd")\n'
        'const CrotchShots := preload("res://src/crotch_shots.gd")\n',
        "arcs CrotchShots preload",
    )
    replace_once(
        p,
        '\t\t\tvar p = t["obj"]\n'
        '\t\t\tvar alive: bool = p.state != People.State.DEAD\n'
        '\t\t\tif alive and float(mods.get("marksman", 0.0)) > 0.0 and (float(p.crouch) > 0.5 or float(p.speed) < 1.0):\n'
        '\t\t\t\tdmg *= Spikes.MARKSMAN_MULT\n'
        '\t\t\tvar killed: bool = _people.arc_hit(p, dmg, from, p.pos)\n'
        '\n'
        '\t\t\tvar stun := float(mods.get("static", 0.0))\n',
        '\t\t\tvar p = t["obj"]\n'
        '\t\t\tvar alive: bool = p.state != People.State.DEAD\n'
        '\t\t\tif alive and float(mods.get("marksman", 0.0)) > 0.0 and (float(p.crouch) > 0.5 or float(p.speed) < 1.0):\n'
        '\t\t\t\tdmg *= Spikes.MARKSMAN_MULT\n'
        '\t\t\tvar crotch := false\n'
        '\t\t\tif alive and float(mods.get("crotchshot", 0.0)) > 0.0:\n'
        '\t\t\t\tif CrotchShots.roll_hit(p):\n'
        '\t\t\t\t\tcrotch = true\n'
        '\t\t\tvar killed: bool = _people.arc_hit(p, dmg, from, p.pos)\n'
        '\t\t\tif crotch:\n'
        '\t\t\t\tCrotchShots.register_hit(p, p.pos, killed)\n'
        '\n'
        '\t\t\tvar stun := float(mods.get("static", 0.0))\n',
        "arcs _strike crotch hit",
    )


def patch_run_stats(p: str) -> None:
    replace_once(
        p,
        'const XP_KEYS := ["grudge"]\n',
        'const XP_KEYS := ["grudge", "crotchshot"]\n',
        "run_stats XP_KEYS",
    )
    replace_once(
        p,
        'const XP := {\n\t"kill": 15.0,\n',
        'const XP := {\n\t"kill": 15.0,\n'
        '\t"crotchshot": 25.0,\n'
        '\t"crotch_master": 150.0,\n'
        '\t"crotch_domination": 350.0,\n',
        "run_stats XP crotchshot",
    )


    replace_once(
        p,
        'static func kill(kind: String, pos: Vector2, armed := false, as_ := "crew", by := "") -> void:\n'
        '\tif not counting() or by == UNPAID_BY or (by == "" and kind in UNPAID_KINDS and in_unpaid_zone(pos)):\n'
        '\t\treturn\n'
        '\t_own = true\n',
        'static func kill(kind: String, pos: Vector2, armed := false, as_ := "crew", by := "") -> void:\n'
        '\tif not counting() or by == UNPAID_BY or (by == "" and kind in UNPAID_KINDS and in_unpaid_zone(pos)):\n'
        '\t\treturn\n'
        '\tvar crotch_shots = load("res://src/crotch_shots.gd")\n'
        '\tif crotch_shots != null:\n'
        '\t\tcrotch_shots.on_kill()\n'
        '\t_own = true\n',
        "run_stats kill crotch chain timer reset",
    )


def patch_audio(p: str) -> None:
    old = '\t"amb_dog": {"lufs": -40.0, "dist": 3000.0, "max": 1, "gap": 10.0, "pv": 0.05, "bus": "Amb", "att": 0.4},\n}'
    new = (
        '\t"amb_dog": {"lufs": -40.0, "dist": 3000.0, "max": 1, "gap": 10.0, "pv": 0.05, "bus": "Amb", "att": 0.4},\n'
        '\t"crotch_shot": {"lufs": -13.0, "alarm": null, "dist": 4000.0, "max": 2, "gap": 0.06, "pv": 0.0, "prio": 5},\n'
        '\t"crotch_master": {"lufs": -12.0, "alarm": null, "dist": 4000.0, "max": 1, "gap": 0.1, "pv": 0.0, "prio": 5},\n'
        '\t"crotch_domination": {"lufs": -11.0, "alarm": null, "dist": 4000.0, "max": 1, "gap": 0.1, "pv": 0.0, "prio": 5},\n'
        '}'
    )
    replace_once(p, old, new, "audio EVENTS")


def patch_hud(p: str) -> None:
    replace_once(
        p,
        'func _ready() -> void:\n\tlayer = 20\n',
        'func _ready() -> void:\n\tlayer = 20\n'
        '\tvar crotch_cfg = load("res://src/crotch_shots.gd")\n'
        '\tif crotch_cfg != null:\n'
        '\t\tcrotch_cfg.ensure_config()\n',
        "hud crotch config ensure",
    )
    replace_once(
        p,
        'var _alerts: Array = []\nvar _alert_n := 0\nvar _popups: Array = []\n',
        'var _alerts: Array = []\nvar _alert_n := 0\n'
        'var _crotch_age := -1.0\n'
        'var _crotch_text := "CROTCH SHOT!"\n'
        'var _crotch_sub := ""\n'
        'var _crotch_life := 2.4\n'
        'var _crotch_color := Color(1.0, 0.78, 0.16)\n'
        'var _popups: Array = []\n',
        "hud crotch fields",
    )
    replace_once(
        p,
        'func flash(kind: String) -> void:\n\t_flash[kind] = 1.0\n',
        'func flash(kind: String) -> void:\n\t_flash[kind] = 1.0\n'
        '\n\n'
        'func crotch_banner(text := "CROTCH SHOT!", sub := "", color := Color(1.0, 0.78, 0.16), seconds := 2.4) -> void:\n'
        '\t_crotch_age = 0.0\n'
        '\t_crotch_text = text\n'
        '\t_crotch_sub = sub\n'
        '\t_crotch_color = color\n'
        '\t_crotch_life = maxf(seconds, 0.5)\n'
        '\t_flash["chain"] = 1.0\n',
        "hud crotch_banner method",
    )
    replace_once(
        p,
        'func _process(delta: float) -> void:\n\tif game == null or game.systems == null:\n\t\treturn\n',
        'func _process(delta: float) -> void:\n\tif game == null or game.systems == null:\n\t\treturn\n'
        '\tif _crotch_age >= 0.0:\n'
        '\t\t_crotch_age += delta\n'
        '\t\tif _crotch_age > _crotch_life:\n'
        '\t\t\t_crotch_age = -1.0\n',
        "hud crotch aging",
    )
    alert_tail = '\t\t_text(ci, r.position + Vector2(40, 21), text, size, Color(col, alpha), _heavy, HORIZONTAL_ALIGNMENT_LEFT, w - 52.0, 0.45)\n\treturn end\n'
    banner_fn = '''

func _draw_crotch_banner(ci: CanvasItem, sz: Vector2) -> void:
	if _crotch_age < 0.0 or _crotch_age > _crotch_life:
		return
	var t: float = _crotch_age
	var a := smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(_crotch_life - 0.5, _crotch_life, t))
	if a <= 0.01:
		return
	var pop := 1.0 + 0.16 * exp(-t * 11.0) * sin(t * 32.0)
	var pulse := 1.0 + 0.025 * sin(t * 10.0)
	var big := int(clampf(minf(sz.x * 0.095, 78.0) * pop * pulse, 22.0, 112.0))
	var y := sz.y * 0.235
	var sub_h := float(big) * (1.40 if _crotch_sub != "" else 1.02)
	var w := minf(sz.x * 0.82, 680.0)
	var top := y - float(big) * 0.84
	var r := Rect2(Vector2(round((sz.x - w) * 0.5), top), Vector2(w, sub_h))
	_owner = Rect2()
	var col := _crotch_color
	ci.draw_rect(r, Color(0.10, 0.05, 0.02, 0.62 * a))
	ci.draw_rect(Rect2(r.position, Vector2(r.size.x, 2.5)), Color(col, 0.85 * a))
	ci.draw_rect(Rect2(r.position + Vector2(0.0, r.size.y - 2.5), Vector2(r.size.x, 2.5)), Color(col, 0.85 * a))
	ci.draw_rect(Rect2(r.position, Vector2(5.0, r.size.y)), Color(col, 0.55 * a))
	ci.draw_rect(Rect2(r.position + Vector2(r.size.x - 5.0, 0.0), Vector2(5.0, r.size.y)), Color(col, 0.55 * a))
	_text(ci, Vector2(0.0, y), _crotch_text, big, Color(col.lightened(0.18), a), _heavy, HORIZONTAL_ALIGNMENT_CENTER, sz.x, 0.55)
	if _crotch_sub != "":
		_text(ci, Vector2(0.0, y + float(big) * 0.46), _crotch_sub, maxi(int(float(big) * 0.22), 12), Color(1.0, 0.93, 0.76, a), _caps, HORIZONTAL_ALIGNMENT_CENTER, sz.x, 0.3)
'''
    replace_once(
        p,
        alert_tail,
        '\t\t_text(ci, r.position + Vector2(40, 21), text, size, Color(col, alpha), _heavy, HORIZONTAL_ALIGNMENT_LEFT, w - 52.0, 0.45)\n'
        '\tif not weapon and _crotch_age >= 0.0:\n'
        '\t\t_draw_crotch_banner(ci, sz)\n'
        '\treturn end\n' + banner_fn,
        "hud crotch draw",
    )


def patch_achievements(p: str) -> None:
    replace_once(
        p,
        '\t["FIRST_GRUDGE", "count", "grudge", 1, "FIRST GRUDGE", "Destroy your first grudge target."],\n',
        '\t["FIRST_GRUDGE", "count", "grudge", 1, "FIRST GRUDGE", "Destroy your first grudge target."],\n'
        '\t["CROTCH_SHOT", "count", "crotchshot", 1, "CROTCH SHOT", "Land a lethal crotch shot with the CROTCH SHOT perk."],\n'
        '\t["CROTCH_MASTER", "count", "crotch_master", 1, "CROTCH MASTER", "Chain 3 crotch shots inside one multikill window."],\n'
        '\t["CROTCH_DOMINATION", "count", "crotch_domination", 1, "CROTCH DOMINATION", "Chain 5 crotch shots inside one multikill window."],\n',
        "achievements crotch rows",
    )


def patch_game_over(p: str) -> None:
    replace_once(
        p,
        '\tA += _line(L.n("Pit bulls killed") if Critters.form() == Critters.DOG else Critters.killed(), n.call("dogs_killed"))\n',
        '\tA += _line(L.n("Pit bulls killed") if Critters.form() == Critters.DOG else Critters.killed(), n.call("dogs_killed"))\n'
        '\tA += _line(L.n("Crotch shots"), n.call("crotchshot"))\n',
        "game_over crotch shots line",
    )


def main() -> None:
    if not os.path.isdir(PRISTINE):
        raise SystemExit(f"missing pristine extracted game at {PRISTINE}")
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    shutil.copytree(PRISTINE, BUILD)
    # patch scripts
    patch_upgrades(os.path.join(BUILD, "src", "game", "upgrades.gd"))
    patch_garage(os.path.join(BUILD, "src", "game", "garage.gd"))
    patch_card_code(os.path.join(BUILD, "src", "game", "card_code.gd"))
    patch_icons(os.path.join(BUILD, "src", "game", "upgrade_icons.gd"))
    patch_spikes(os.path.join(BUILD, "src", "game", "spikes.gd"))
    patch_lasers(os.path.join(BUILD, "src", "game", "lasers.gd"))
    patch_arcs(os.path.join(BUILD, "src", "game", "arcs.gd"))
    patch_run_stats(os.path.join(BUILD, "src", "game", "run_stats.gd"))
    patch_audio(os.path.join(BUILD, "src", "audio.gd"))
    patch_hud(os.path.join(BUILD, "src", "game", "hud.gd"))
    patch_achievements(os.path.join(BUILD, "src", "game", "achievements.gd"))
    patch_game_over(os.path.join(BUILD, "src", "game", "game_over.gd"))
    # install new source
    shutil.copy2(os.path.join(MOD, "src", "crotch_shots.gd"), os.path.join(BUILD, "src", "crotch_shots.gd"))
    # install new sounds
    snd_out = os.path.join(BUILD, "assets", "sounds")
    for name in ("crotch_shot.ogg", "crotch_master.ogg", "crotch_domination.ogg"):
        src = os.path.join(MOD, "assets", "sounds", name)
        if not os.path.isfile(src):
            raise SystemExit(f"missing sound asset {src}; restore the three OGG files under mod/assets/sounds/")
        shutil.copy2(src, os.path.join(snd_out, name))
    # update manifest
    manifest_path = os.path.join(snd_out, "sounds.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    for ev in NEW_SOUNDS:
        manifest.setdefault("events", {})[ev] = [ev + ".ogg"]
        manifest.setdefault("loudness", {})[ev] = SOUND_LOUDNESS[ev]
        manifest.setdefault("sources", {})["mod_" + ev] = {
            "title": ev + ".ogg",
            "author": "Killdozer Crotch Shot mod (original announcer takes supplied by mod author)",
            "url": "",
            "license": "CC0 1.0",
        }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(f"Crotch Shot mod applied to {BUILD}")


if __name__ == "__main__":
    main()
