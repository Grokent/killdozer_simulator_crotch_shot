![Crotch Shot banner](docs/images/crotchshot-banner.webp)

# Crotch Shot (v1.4.0)

A Godot-native sideload mod for **KILLDOZER SIMULATOR**.

## What it does

- Adds a **CROTCH SHOT** weapon upgrade to the normal level-up draft and the
  garage armory. Buy it once, then select it as one of your 6 starting perks.
- Every bullet, laser or arc hit has a 20% chance to count as a crotch shot.
  Bullet and laser crotch hits ignore 75% of NPC body armor; non-lethal crotch
  hits still get the bonus.
- Lethal crotch shots chain for bonus XP, announcer callouts, and multikill
  banners. The chain timer is 4 seconds and every kill refreshes it to full.
- Tracks three achievements and a **Crotch shots** casualty count on the incident
  report.

| Chain | Callout | Bonus XP |
| --- | --- | --- |
| 1 | CROTCH SHOT! | 25 |
| 2 | CROTCH SHOT ×2! | 50 |
| 3 | CROTCH MASTER! | 150 |
| 4 | CROTCH SHOT ×4! | 175 |
| 5 | CROTCH DOMINATION! | 350 |
| 6+ | CROTCH SHOT ×N! | 350 + 25 × (N − 5) |

## Requirements

- Linux x86_64.
- [Killdozer Simulator Modloader](https://github.com/Grokent/killdozer_simulator_modloader)
  — required runtime dependency.
- KILLDOZER SIMULATOR v1.0.54 (`killdozer_simulator.pck`: 117,550,768 bytes,
  MD5 `78ff335314dc93cb00323ec8cfc25a25`).
- Python 3 with `cryptography` to build from source.
- Steam Workshop is not supported.

## Install

```bash
python3 tools/build_crotchshot.py
python3 /path/to/killdozer_simulator_modloader/kdmod.py \
  --root /path/to/killdozer_simulator_modloader install dist/crotchshot.kdp
/path/to/killdozer_simulator_modloader/run.sh
```

Steam launch option:

```text
"/path/to/killdozer_simulator_modloader/run.sh" %command%
```

The original game PCK is never modified. The builder uses the Steam install path or
`backup/killdozer_simulator.pck.orig` by default and writes
`dist/crotchshot.kdp`. Pass `--orig /path/to/killdozer_simulator.pck` for another
install. See the
[modloader README](https://github.com/Grokent/killdozer_simulator_modloader)
for mod ordering and options.

## Disclaimer

This project is **100% vibe coded** and **100% the product of AI use**. It is an
unofficial fan mod. No ownership is claimed over KILLDOZER SIMULATOR, its code,
assets or names. No game files are redistributed here; use it with your own copy
of the game.

## License and credits

Mod code is MIT licensed (see [LICENSE](LICENSE)). The three announcer clips are
original CC0 1.0 works. KILLDOZER SIMULATOR belongs to its respective owners.

Fan homage to the original **CrotchShot v1.00** mutator for **Unreal Tournament**,
created by **endgame00** and **nubneck** (announcer: nubneck). The original source
is no longer available; an archived copy is at
<https://unrealarchive.org/unreal-tournament/mutators/C/crotchshot-v100_0e542b26.html>.
No code or audio from the original CrotchShot mod is included.

Repository: <https://github.com/Grokent/killdozer_simulator_crotch_shot>
