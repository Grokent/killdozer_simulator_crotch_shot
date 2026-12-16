![Crotch Shot banner](docs/images/crotchshot-banner.webp)

# Crotch Shot

A Godot-native sideload mod for **KILLDOZER SIMULATOR** that adds the
**CROTCH SHOT** perk: a selectable weapon upgrade that lets turret hits ignore
75% of NPC body armor and chains lethal crotch shots into Unreal Tournament-style
multikill callouts (`CROTCH MASTER!`, `CROTCH DOMINATION!`).

## ⚠️ Disclaimer

This project is **100% vibe coded** and **100% the product of AI use**. It is an
unofficial fan mod. No ownership is claimed over KILLDOZER SIMULATOR, its code,
assets or names; all rights remain with their respective owners. If you own the
game, you are welcome to use this mod for private play. No game code or game asset
files are redistributed here.

## What it adds

- **Selectable perk:** a one-rank rule card, **CROTCH SHOT** (WEAPON category,
  normal level-up draft pool, weight 1.5). Taking it sets `mods["crotchshot"] = 0.75`.
- **Percentage armor ignore:** crotch hits from the player's turret bullets (rifle,
  LMG, chain gun, spike, repeater, scatter, hellfire, rivet) and main laser beam
  treat the victim's armor multiplier as `lerp(base_multiplier, 1.0, 0.75)`, i.e.
  **75% of the armor penalty is ignored** (40% armor becomes 85% damage; 20% armor
  becomes 80%). Mounts and sentries do not trigger the perk.
- **Crotch hit zone:** a tight pelvis oval measured from the posed hip joints
  (`HIP_L`/`HIP_R`), with a front-hemisphere gate; ragdolls and replay puppets are
  ignored. Non-lethal crotch hits still get the armor-ignore damage bonus.
- **4.0-second multikill window:** only lethal crotch shots advance the chain; a
  qualifying hit within 4000 ms of the previous one extends it, and letting the
  window lapse resets the chain to 1.
- **Tiers** (an homage to the original Unreal Tournament **CrotchShot v1.00**
  mutator; see [License and credits](#license-and-credits)):

| Chain count | Title | Announcer clip | Bonus XP |
| --- | --- | --- | --- |
| 1 | `CROTCH SHOT!` | `crotch_shot` | 25 |
| 2 | `CROTCH SHOT ×2!` (multikill) | `crotch_shot` | 50 |
| 3 | `CROTCH MASTER!` | `crotch_master` | 150 |
| 4 | `CROTCH SHOT ×4!` (multikill) | `crotch_shot` | 175 |
| 5 | `CROTCH DOMINATION!` | `crotch_domination` | 350 |
| 6+ | `CROTCH SHOT ×N!` (multikill) | `crotch_shot` | `350 + 25 × (N − 5)` |

- **HUD & audio:** a HUD screen alert, world popup, and from 2 hits onward a
  tier-coloured **multikill banner** with the chain title and bonus subtitle; three
  loud, high-priority original announcer clips (`crotch_shot.ogg`,
  `crotch_master.ogg`, `crotch_domination.ogg`).
- **Progression:** `crotchshot`, `crotch_master` and `crotch_domination` run-stat
  counters; achievements **CROTCH SHOT**, **CROTCH MASTER**, **CROTCH DOMINATION**;
  a **Crotch shots** line in the Casualties breakdown of the incident report.

## How it works

The installed game's PCK is **not modified**. `tools/build_crotchshot.py` builds a
small encrypted delta overlay, `dist/crotchshot.kdp`, from the user's pristine
`killdozer_simulator.pck` and a patched build tree. Install the overlay into the
generic multi-mod loader,
[killdozer_simulator_modloader](https://github.com/Grokent/killdozer_simulator_modloader).
Its `LD_PRELOAD` shim combines the overlay with the user's own original PCK in the
cache at launch time, verifies the original PCK size and CRC32, and falls back to
an unmodified launch if the game build does not match.

The overlay contains only the 10 modified files (patched scripts and
`assets/sounds/sounds.json`) and 4 new mod files (`src/crotch_shots.gd` and the
three announcer OGG clips); it does not contain the full game PCK or unmodified
game assets.

### Requirements and limitations

- Linux x86_64.
- The generic [Killdozer modloader](https://github.com/Grokent/killdozer_simulator_modloader)
  for installing and launching the `.kdp` overlay.
- Built for KILLDOZER SIMULATOR v1.0.54 (original `killdozer_simulator.pck`:
  117,550,768 bytes, MD5 `78ff335314dc93cb00323ec8cfc25a25`). If the game updates,
  the loader detects the changed PCK and launches the game unmodified; rebuild the
  overlay against the new PCK to update the mod.
- Python 3 with the `cryptography` package to build the overlay from source.
- Not compatible with Steam Workshop: the game's Workshop integration only shares
  sandbox towns and buildings (`map.json`/`building.json`) and has no code or mod
  loader.

## Install / run

Build the overlay from source, install it into the modloader's `mods/` directory,
and launch the game through the modloader:

```bash
python3 tools/build_crotchshot.py
python3 /path/to/killdozer_simulator_modloader/kdmod.py \
  --root /path/to/killdozer_simulator_modloader install dist/crotchshot.kdp
/path/to/killdozer_simulator_modloader/run.sh
```

For Steam, add the modloader's launcher to the launch options so the Steam overlay
and playtime still work. In Steam, open **KILLDOZER SIMULATOR → Properties →
General → Launch Options** and enter the absolute path to the modloader's `run.sh`
followed by `%command%`:

```text
"/path/to/killdozer_simulator_modloader/run.sh" %command%
```

The modloader composes enabled mods and builds a merged PCK (~118 MB) in
`~/.cache/killdozer-mods/` on first launch; later launches reuse the cache. Other
`.kdp` mods placed in the modloader's `mods/` directory can be loaded at the same
time. See the
[modloader README](https://github.com/Grokent/killdozer_simulator_modloader)
for mod selection, ordering, and environment variables.

## Building from source

Requires Python 3 with `cryptography` and a local copy of KILLDOZER SIMULATOR
v1.0.54. The build assumes the Steam install path by default; set
`KILLDOZER_GAME_DIR` or pass `--orig` if the game lives elsewhere. If
`backup/killdozer_simulator.pck.orig` exists, it is used as the pristine PCK.

```bash
python3 tools/build_crotchshot.py
```

The builder extracts the pristine game to `extracted_game/` if needed, applies the
Crotch Shot patches to create `build_game_crotchshot/`, and writes
`dist/crotchshot.kdp`. Intermediate directories are gitignored. Optional flags:

```bash
python3 tools/build_crotchshot.py --out dist/crotchshot.kdp
python3 tools/build_crotchshot.py --orig /path/to/killdozer_simulator.pck
python3 tools/build_crotchshot.py --skip-extract --skip-apply
```

The individual steps are also available for development:

```bash
python3 tools/extract_pck.py       # creates extracted_game/ from the installed PCK
python3 tools/apply_crotchshot.py  # creates patched build_game_crotchshot/
python3 tools/build_overlay.py /path/to/out.kdp /path/to/orig.pck \
  build_game_crotchshot          # builds and verifies an overlay from a build tree
```

## Layout

- `mod/src/crotch_shots.gd` — Crotch Shot hit zone, armor-ignore helper, 4 s chain
  tracker, tiers, stats, HUD and audio dispatch.
- `mod/assets/sounds/crotch_shot.ogg`, `crotch_master.ogg`,
  `crotch_domination.ogg` — original announcer clips.
- `tools/build_crotchshot.py` — one-command extract/patch/build entrypoint that
  validates the expected overlay delta.
- `tools/apply_crotchshot.py` — patches the pristine game scripts and installs the
  mod script, sounds, and sound manifest entries.
- `tools/build_overlay.py` — builds the encrypted `.kdp` overlay and verifies every
  merged entry.
- `tools/extract_pck.py` — pristine PCK extractor.
- `tools/pck_crypto.py` — AES-256-CFB/FAE PCK helpers.
- `docs/images/crotchshot-banner.webp`, `docs/images/crotchshot-cover.png`,
  `thunderstore/icon.png` — banner, cover, and icon artwork.
- `LICENSE` — MIT license.

## License and credits

The mod's own code is MIT licensed (see `LICENSE`). The three announcer OGG clips
are original works released under CC0 1.0. KILLDOZER SIMULATOR and all related
content belong to their respective owners. This is an unofficial, fan-made,
AI-generated mod with no affiliation with or endorsement from the game's
developers.

This mod is a fan homage to the original **CrotchShot v1.00** mutator for **Unreal
Tournament**, created by **endgame00** and **nubneck** (announcer: nubneck). The
original source is no longer available, but an archived copy of the mod and its
details can be found on Unreal Archive:

<https://unrealarchive.org/unreal-tournament/mutators/C/crotchshot-v100_0e542b26.html>

No code, audio samples or other assets from the original CrotchShot mod are
included in this project; the Killdozer Simulator Crotch Shot code and announcer
audio are original works.

Repository: <https://github.com/Grokent/killdozer_simulator_crotch_shot>
