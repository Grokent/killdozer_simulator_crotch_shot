extends RefCounted
"""Crotch Shot perk logic for KILLDOZER SIMULATOR.

Homage to the original Unreal Tournament CrotchShot v1.00 mutator by endgame00
and nubneck:
https://unrealarchive.org/unreal-tournament/mutators/C/crotchshot-v100_0e542b26.html

All state is static so patched weapon scripts can call into this class without
having to own an extra node.  Every damaging bullet, laser or arc hit has a flat
chance to count as a crotch shot.  The chain tracker is a sliding time window:
each lethal crotch shot within WINDOW seconds of the previous one extends the
streak; every kill also refreshes the window to its full length, and letting the
window lapse starts a fresh chain at 1.

Tiers follow the extracted Unreal Tournament CrotchShot v1.00 mutator rules:
  * any other count    -> CROTCH SHOT  (sound: crotch_shot)
  * 3 in the window    -> CROTCH MASTER (sound: crotch_master)
  * 5 in the window    -> CROTCH DOMINATION (sound: crotch_domination)
"""
const RunStats := preload("res://src/game/run_stats.gd")
const Audio := preload("res://src/audio.gd")

const WINDOW := 4.0
const MASTER_COUNT := 3
const DOMINATION_COUNT := 5

const XP_SHOT := 25.0
const XP_MASTER := 150.0
const XP_DOMINATION := 350.0

# Armor-ignore percentage used by the perk card value (0.75 = 75% of the armor
# penalty is removed, i.e. the hit multiplier is lerped 75% of the way to 1.0).
const ARMOR_IGNORE := 0.75

# Flat probability that a damaging hit on a live person counts as a crotch shot.
const CROTCH_CHANCE := 0.20

const COLOR_SHOT := Color(1.0, 0.78, 0.16)
const COLOR_MASTER := Color(1.0, 0.55, 0.14)
const COLOR_DOMINATION := Color(1.0, 0.22, 0.15)

static var count := 0
static var last_msec := -1
static var last_at := Vector2.INF


static func reset() -> void:
	count = 0
	last_msec = -1
	last_at = Vector2.INF


static func window_ms() -> int:
	return int(round(WINDOW * 1000.0))


static func is_active(now_ms := -1) -> bool:
	if count <= 0 or last_msec < 0:
		return false
	var now := Time.get_ticks_msec() if now_ms < 0 else now_ms
	var dt := now - last_msec
	return dt >= 0 and dt <= window_ms()


static func chain_left_ms(now_ms := -1) -> int:
	if count <= 0 or last_msec < 0:
		return 0
	var now := Time.get_ticks_msec() if now_ms < 0 else now_ms
	return maxi(0, window_ms() - (now - last_msec))


static func armor_multiplier(base_mult: float, ignore: float) -> float:
	"""Return the armor damage multiplier after ignoring `ignore` (0..1) of armor."""
	return lerpf(base_mult, 1.0, clampf(ignore, 0.0, 1.0))


static func roll_hit(p = null, chance := CROTCH_CHANCE) -> bool:
	"""Return true when this hit is randomly counted as a crotch shot."""
	if p != null:
		if p.get("rag") != null:
			return false
		var pup = p.get("puppet")
		if pup != null and int(pup) != 0:
			return false
	return randf() < clampf(chance, 0.0, 1.0)


static func on_kill(now_ms := -1) -> void:
	"""Refresh an active crotch-shot chain to the full window after any kill."""
	if count <= 0 or last_msec < 0:
		return
	var now := Time.get_ticks_msec() if now_ms < 0 else now_ms
	if is_active(now):
		last_msec = now


static func is_multikill(chain_count: int) -> bool:
	return chain_count >= 2


static func is_milestone(chain_count: int) -> bool:
	return chain_count == MASTER_COUNT or chain_count == DOMINATION_COUNT


static func tier_title(chain_count: int) -> String:
	if chain_count == MASTER_COUNT:
		return "CROTCH MASTER!"
	if chain_count == DOMINATION_COUNT:
		return "CROTCH DOMINATION!"
	if chain_count > 1:
		return "CROTCH SHOT \u00d7%d!" % chain_count
	return "CROTCH SHOT!"


static func tier_sound(chain_count: int) -> String:
	if chain_count == MASTER_COUNT:
		return "crotch_master"
	if chain_count == DOMINATION_COUNT:
		return "crotch_domination"
	return "crotch_shot"


static func tier_color(chain_count: int) -> Color:
	if chain_count == DOMINATION_COUNT:
		return COLOR_DOMINATION
	if chain_count >= MASTER_COUNT:
		return COLOR_MASTER
	return COLOR_SHOT


static func xp_for(chain_count: int) -> float:
	if chain_count <= 0:
		return 0.0
	if chain_count == 1:
		return XP_SHOT
	if chain_count == 2:
		return XP_SHOT * 2.0
	if chain_count == MASTER_COUNT:
		return XP_MASTER
	if chain_count == 4:
		return XP_MASTER + XP_SHOT
	if chain_count == DOMINATION_COUNT:
		return XP_DOMINATION
	return XP_DOMINATION + XP_SHOT * float(chain_count - DOMINATION_COUNT)


static func _alert_text(chain_count: int, title: String, xp: float) -> String:
	if chain_count == MASTER_COUNT:
		return "%s  \u00d73  +%d XP" % [title, int(round(xp))]
	if chain_count == DOMINATION_COUNT:
		return "%s  \u00d75  +%d XP" % [title, int(round(xp))]
	if chain_count >= 2:
		return "%s  MULTIKILL  +%d XP" % [title, int(round(xp))]
	return "%s  +%d XP" % [title, int(round(xp))]


static func _banner_sub(chain_count: int, xp: float) -> String:
	if chain_count == MASTER_COUNT:
		return "3 CROTCH SHOTS  +%d XP" % int(round(xp))
	if chain_count == DOMINATION_COUNT:
		return "5 CROTCH SHOTS  +%d XP" % int(round(xp))
	return "MULTIKILL BONUS  +%d XP" % int(round(xp))


static func _find_game():
	var loop := Engine.get_main_loop()
	if loop is SceneTree:
		var tree := loop as SceneTree
		var g = tree.get_first_node_in_group("game")
		if g != null:
			return g
	return null


static func register_hit(p, at: Vector2, killed: bool, game = null, now_ms := -1) -> Dictionary:
	"""Record a lethal crotch shot, advance the window chain and award bonuses.

	Non-lethal crotch hits still benefit from the armor-ignore damage multiplier
	(computed by the weapon script) but do not start/extend a multikill chain.
	Returns a small result dictionary describing the event (useful for tests).
	"""
	if not killed:
		return {}
	var now := Time.get_ticks_msec() if now_ms < 0 else now_ms
	var wms := window_ms()
	var dt := now - last_msec if last_msec >= 0 else -1
	if count > 0 and last_msec >= 0 and dt >= 0 and dt <= wms:
		count += 1
	else:
		count = 1
	last_msec = now
	last_at = at

	var xp := xp_for(count)
	var title := tier_title(count)
	var sound := tier_sound(count)
	var color := tier_color(count)
	var milestone := is_milestone(count)
	var multi := is_multikill(count)

	# Stats: every crotch shot counts toward the total and pays bonus XP; the
	# Crotch Master / Crotch Domination milestones also bump their own counters.
	RunStats.event("crotchshot", at, 1.0, xp)
	if count == MASTER_COUNT:
		RunStats.add("crotch_master", 1.0, at)
	elif count == DOMINATION_COUNT:
		RunStats.add("crotch_domination", 1.0, at)

	# Flat, non-positional announcer voice (the UT announcer is not directional).
	Audio.play(sound, Vector2.INF, 1.0)

	var g = game
	if g == null or not is_instance_valid(g):
		g = _find_game()
	var hud = null
	if g != null and is_instance_valid(g):
		var h = g.get("hud")
		if h != null and is_instance_valid(h):
			hud = h
	if hud != null:
		var kind := "good"
		var seconds := 2.4
		var popup_size := 17
		var banner_seconds := 1.8
		if count == MASTER_COUNT:
			kind = "warn"
			seconds = 3.4
			popup_size = 28
			banner_seconds = 3.2
		elif count == DOMINATION_COUNT:
			kind = "crit"
			seconds = 4.2
			popup_size = 36
			banner_seconds = 4.0
		elif multi:
			popup_size = 22
		if hud.has_method("alert"):
			hud.call("alert", "crotchshot", _alert_text(count, title, xp), kind, seconds)
		if hud.has_method("popup"):
			hud.call("popup", at, title, color, popup_size)
		if multi and hud.has_method("crotch_banner"):
			hud.call("crotch_banner", title, _banner_sub(count, xp), color, banner_seconds)

	# Small console trace mirrors the other mod's telemetry style.
	print("[crotch_shots] %s chain=%d +%d XP" % [title, count, int(round(xp))])

	return {
		"count": count,
		"title": title,
		"xp": xp,
		"sound": sound,
		"color": color,
		"milestone": milestone,
		"multikill": multi,
		"xp_total": RunStats.xp_total,
	}
