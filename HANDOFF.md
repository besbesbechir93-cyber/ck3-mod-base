# Handoff: where the mod stands (27 December 2026)

Read this first, then `AGENTS.md`. It replaces the status lines in `DEV_STATE.md` wherever they differ: many of them still say "nothing seen in game" about things that have since been played.

- **Version:** 0.16.0, on `master`, plus the story fixes of pull request 23 merged afterwards. Pull requests 13 to 23 are all merged.
- **Static checks, run 27 December after merging PR 23:** `check_mod` 0 errors (498 warnings), `check_refs` 0, `check_tooltips` 0, `check_regen` 0 differences on 42 generators.
- **Installed on Malek's PC:** 0.16.0 **with** PR 23 (`mod/` of `41f62377d`), installed 27 December at 22:42 UTC. It has never been started there. It needs a **new game**.
- **Last game played:** 0.15.0 (`e23b3786f`), automatic, 867 to 950.

"Seen" below means seen in a running game. "Ready" means written and clean in the static checks, but never seen.

## 1. Works, seen in game

Seen on versions up to 0.15.0. Do not rewrite these without a reason.

| Part | What was seen |
|---|---|
| Dar al-Islam | The AI founds it around 883-898 in normal games. It survives successions and child rulers, and still stands in 950 |
| Reforms | Localities voted 902, offices opened 917, justice voted 938. Proclamation not reached in a normal game |
| Single cycle | Phases change; the golden age wears out after 40 to 83 years |
| Localities | 18 baronies converted with buildings, districts and holders kept; window and icons correct |
| Rival caliphs | Córdoba proclaimed in 929; Tunis; Idrisids in some games |
| Great emir, realm policies, iqta | Three great emirs in one game; AI rulers choose different policies |
| Exams, first two degrees | Fill normally; a full majlis was played by hand as host |
| Guards, Mahdi | Guards 874-878; Mahdi wins Tunis in 910, Fatimid house and heir correct; the revolt of the man on the donkey is beaten in 931 |
| Speed | About 45 seconds a year up to 950, on 0.15.0 |

## 2. Ready, waiting for a test

Full tables: `tests/campagne-lots-0.9.1.md`. Known risks: `KNOWN_ERRORS.md`, by number. All of this is in `master` and installed. Section 3 is also installed and waiting for a test.

| Order | What to test | Table | Risks |
|---|---|---|---|
| 1 | Loading 0.16.0, then speed over 867-925. Stop if a year stays well above 45 seconds | 15 | |
| 2 | Fixes from the last game: grand exam and third degree, ministers accepted by the council, no forced white peace | 8 | E-136, E-137 |
| 3 | Counts and dukes: five purposes, province life, fall of the Tahirids | 12 | E-130 |
| 4 | Frontiers: steppe khan with a real army, Taurus, answer to the Franks | 14 | E-125 |
| 5 | Sufis, secret preacher, House of Books, robes of honor, three court posts | 13 | E-135 |
| 6 | No pile-up of stories: one free story per AI ruler, two per player | 15 | |
| 7 | Longer Mahdi and guards chapters: Kairouan's war, Egypt and Cairo, palace plot, Takin, the cage | 11 | E-119 |
| 8 | Dream of the caliphate, Córdoba and Almohads beyond their first events | 10 | E-118, E-120 |
| 9 | By hand: exam as a candidate, a furusiyya, building a Locality from nothing, level 5 | 5, 8 | E-114, E-116 |
| 10 | By hand: missions, promotion, dismissal, house schemes, war for the Dar's crown | 3, 4 | E-081 to E-083 |
| 11 | Icons and reread texts | 6 | E-110 |

Turn on the game rule "Le Destin de l'Oumma : journal de test" (and "Test observateur des interactions" for an automatic game). Traces go to `error.log` as `OUMMA|v=...|event=...`. To see whether the frontier armies are balanced, note the size of the khan's army, the contingents and the king from the sea.

## 3. Installed, waiting for a test: the story fixes of pull request 23

[PR 23](https://github.com/besbesbechir93-cyber/ck3-mod-base/pull/23) is in `master` and installed on Malek's PC. It passes the static checks and has never been seen in game. It answers three faults of the 0.15.0 game:

| Fault seen | Change in PR 23 |
|---|---|
| Eleven banners for the dream of the caliphate, none won, the same family trying every six years | Followers scale with the opponent; a defeat costs renown and ten years; the third one ends the dream |
| Córdoba's story appears in 948 instead of 929 | The story follows the reigning Umayyad, not one title. This is the most likely cause, not a proven one |
| The Fatimids never march on Egypt | AI rulers prepare the road slowly and have until 975 |

Do not redo this work. Test table: 16. Known risks: E-138. It needs a new game, when Malek asks for one.

## 4. Needs fixing or checking

| Priority | Problem | What is known |
|---|---|---|
| Medium | The Mahdi may win too often | Won 2 games of 2 on recent versions. Left unchanged on purpose: history agrees and two games prove little. Watch it |
| Medium | The Dar may become too strong | On an older version its army went from 4,435 (913) to 18,562 (947), the largest in the world. Reforms now really start, so measure again |
| Medium | Service refused to some dukes (Fars, Yazd, Kufa) | E-136, open |
| Medium | One council seat, the spymaster, was refused for an unidentified reason | E-137. A fix is in, the cause is not proven |
| Low | "Casus_belli" scope error, five times in 94 years | E-095, no visible effect |
| Low | One Locality (Basra) did not receive its level 2 building directly | E-122; its levels are rebuilt another way |
| Low | Some story anecdotes were not checked against a source | Listed in `docs/dev/RECITS_CONCEPTION.md` and `SEIGNEURS_CONCEPTION.md` |
| Low | Old labels | `mod/descriptor.mod` says 0.10.0, the launcher says 0.9.0. `README.md` stops at 0.9.0 and describes a rule "Accords négociés" that no longer exists: it is now the normal game |

## 5. Could be sharpened

These work on paper but are thin. The scores come from a reading of the code before the 0.13 to 0.16 stories, where 7 is a good DLC.

- **Movements (3/10):** close to a single menu event. The weakest part that the new stories did not touch.
- **Waqf and caravans (3), protected communities (4):** 0.16.0 adds some events; judge them again after the test.
- **Scholars and the Dîn lifestyle (4):** few choices that matter.
- **Guidance and atmosphere:** one game concept in the encyclopedia, no bookmark, no music, no custom artifact type.
- **Balance with and without the Dar:** needs long games, after section 2.

## 6. Rules to keep

Malek's decisions:

1. Do not start or propose a test game unless Malek asks. Close the game before installing.
2. Reuse the vanilla mechanic, window and event type whenever one exists.
3. Do not ask Malek to choose between designs: decide and do it. The result must be deep, not simplistic.
4. Stories must be historical or plausible, and legends told as legends.
5. Only a caliph can found the Dar. Localities are the mod's own holding type with five levels, counting as castle, city and temple.
6. Write short, plain updates: what works, what is left, what Malek must do.

Technical traps:

1. Start from `master`. Older branches and the `oumma-0.9.0-correctifs` folder on the PC are out of date.
2. Most `oumma_*` files are generated by `tools/gen/`. Change the generator, run it, then run `check_regen`. Never run those listed as retired in `tools/gen/FROZEN.md`.
3. Run the four scripts in `tools/check/` before each commit.
4. A new story that arrives by itself must use `oumma_story_room_trigger`.
5. The game font has no `ʿ` sign: do not use it in texts.
6. After a game update, rerun the generators that copy vanilla files: `v07/gen_holdings.py`, `v07/gen_governments.py`, `v10/gen_locality_holding.py`, `v10/gen_empire_rules.py`, `v06/gen_struggle_bridge.py`.
7. Test saves and logs are not on GitHub. The save `oumma_0.15_test_950` is on Malek's PC.

## 7. Message to start with

> Work on my CK3 mod in the GitHub repository `besbesbechir93-cyber/ck3-mod-base`. Read `HANDOFF.md`, then `AGENTS.md`, on `master`. Check for open pull requests before you start. Take section 4 in order of priority, then section 5. Work on a new branch, change the generators rather than the generated files, run the four checks, and open a pull request. Do not ask me for a test game. Tell me in plain words what changed and update `HANDOFF.md`.
