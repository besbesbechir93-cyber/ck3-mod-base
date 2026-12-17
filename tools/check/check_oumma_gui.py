"""Contrôle autonome de la fenêtre et des langues, sans démarrer le jeu."""
from pathlib import Path
from collections import Counter
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mod"
sys.path.insert(0, str(ROOT / "tools/gen"))
from gen_movements import window, IND, MOVEMENTS
from gen_loc import L, esc


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def main():
    gui = (MOD / "gui/window_oumma.gui").read_text(encoding="utf-8")
    check(gui == window(), "Relancer gen_movements.py")
    check("@@" not in gui and gui.count("{") == gui.count("}"), "Gabarit incomplet")
    names = Counter(re.findall(r'^\s*name\s*=\s*"(oumma_\w+)"', gui, re.M))
    check(all(v == 1 for v in names.values()), "Nom de widget dupliqué")
    for k in IND:
        check(names["oumma_meter_" + k] == 1, k)
    for m in MOVEMENTS:
        check(names["oumma_bloc_" + m["key"]] == 1, m["key"])
    for symbol in ("SituationWindow.SetSelectedSubRegion", "SituationWindow.OnDecisionClick",
                   "SituationWindow.ToggleSelectedFuturePhaseType", "SituationWindow.Close",
                   "oumma_join_movement_sgui", "oumma_refresh_coa_sgui",
                   "window_situation_participant_groups", "SituationPhase.GetFuturePhases"):
        check(symbol in gui, symbol)
    for i, lang in enumerate(("french", "english")):
        loc = (MOD / "localization" / lang / f"oumma_l_{lang}.yml").read_text(encoding="utf-8")
        expected = "\ufeffl_" + lang + ":\n" + "".join(
            f' {k}:0 "{esc(v[i])}"\n' for k, v in sorted(L.items()))
        check(loc == expected, "Relancer gen_loc.py " + lang)
        for key in set(re.findall(r'"(OUMMA_\w+)"', gui)):
            check(key in L, key)
            for dep in re.findall(r'\$([Oo][Uu][Mm][Mm][Aa]_\w+)\$', L[key][i]):
                check(dep in L, dep)
    if len(sys.argv) > 1:
        game = Path(sys.argv[1])
        for asset in set(re.findall(r'"(gfx/[^"]+\.dds)"', gui)):
            check(any((p / asset).is_file() for p in (MOD, game)), asset)
        source = (game / "gui/window_situation.gui").read_text(encoding="utf-8-sig")
        for fn in ("ToggleSelectedFuturePhaseType", "GetSelectedOrLeadingFuturePhaseType",
                   "GetSelectedFuturePhaseType.IsValid", "GetRelativeProgressPercent"):
            check(fn in source, fn)
    print(f"OK: {len(IND)} indicateurs, {len(MOVEMENTS)} mouvements, {len(L)} clés par langue.")


if __name__ == "__main__":
    main()
