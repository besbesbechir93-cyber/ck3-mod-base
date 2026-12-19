"""L05 — génère les aiguillages par clé de front (réseaux interrégionaux).

Les noms de variables CK3 sont littéraux : pour écrire « le lien du front A vers
le front B » il faut connaître la clé de B au moment de l'analyse du script.
Ce générateur écrit, depuis la table unique tools/gen/fronts.py :
  - oumma_l05_put_by_flag_effect : écrit un flux sur le front courant vers la clé $FLAG$ ;
  - oumma_l05_front_by_flag_effect : retrouve la sous-région d'une clé ;
  - oumma_l05_front_links_effect : met à jour chaque lien existant du front courant.
Relancer après tout ajout de front : python3 tools/gen/l05/gen_l05.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "gen"))
from fronts import FRONTS  # noqa: E402

OUT = ROOT / "mod" / "common" / "scripted_effects" / "oumma_l05_generated_effects.txt"


def chain(param_expr, body_fn):
    lines = []
    for n, f in enumerate(FRONTS):
        kw = "if" if n == 0 else "else_if"
        lines.append(f"\t{kw} = {{\n\t\tlimit = {{ {param_expr} = flag:{f['key']} }}\n{body_fn(f['key'])}\t}}")
    return "\n".join(lines)


def main():
    keys = [f["key"] for f in FRONTS]
    assert len(keys) == len(set(keys))
    out = ["\ufeff# FICHIER GÉNÉRÉ par tools/gen/l05/gen_l05.py depuis tools/gen/fronts.py : ne pas modifier à la main.",
           "# L05 — aiguillages par clé de front (une branche par front, aucun parcours de comtés).",
           "",
           "# Front scope. FLAG : flag du front partenaire ; V : préfixe (otr, itr, ohj, ihj, osc, isc, ac, cut).",
           "# Valeur ajoutée : scope:oumma_l05_v (sauvegardée par l'appelant).",
           "oumma_l05_put_by_flag_effect = {",
           chain("$FLAG$", lambda k: f"\t\toumma_l05_put_effect = {{ K = {k} V = $V$ }}\n"),
           "}",
           "",
           "# Retrouve la sous-région d'un flag de front et la sauvegarde sous $SAVE$ (portée temporaire).",
           "oumma_l05_front_by_flag_effect = {",
           chain("$FLAG$", lambda k: f"\t\tsituation:oumma_situation.situation_sub_region:oumma_front_{k} ?= {{ save_temporary_scope_as = $SAVE$ }}\n"),
           "}",
           "",
           "# Front scope : met à jour chaque lien existant (45 tests de variable, pas de parcours).",
           "oumma_l05_front_links_effect = {"]
    for k in keys:
        out.append(f"\tif = {{ limit = {{ has_variable = oumma_l05_last_{k} }} oumma_l05_link_update_effect = {{ K = {k} }} }}")
    out.append("}")
    out.append("")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} : {len(keys)} fronts")


if __name__ == "__main__":
    main()
