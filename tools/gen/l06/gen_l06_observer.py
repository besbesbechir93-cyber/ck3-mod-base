"""L06 — journal d'observation des couches L01 à L05 (campagne observateur).

Écrit mod/events/oumma_l06_observer_events.txt et mod/common/on_action/oumma_l06_on_actions.txt.
Actif seulement si la règle « Journal de test » est active.
Le moteur n'écrit que des chaînes littérales dans debug.log : les valeurs sont donc rangées par
paliers (comme le journal 0.8.8 de oumma_test.0002). Lecture : tools/test/analyze_observer_log.py.

Lignes produites chaque année (après « event=L06_YEAR » et la date) :
  OUMMA|v=…|l06|dar=yes|no               Dar politique fondé (titre tenu et drapeau L02)
  OUMMA|v=…|l06|dar_members=0|1+|3+|5+|10+
  OUMMA|v=…|l06|signers=0|1+|3+|5+|10+|20+   titres du registre L01 (accords vivants ou suspendus)
  OUMMA|v=…|l06|kind=<recognition|protection|support|dar_member>|titles=0|1+|3+|5+|10+  (accords vivants)
  OUMMA|v=…|l06|front=cycle|order=<caliphal|sultanal|emiral|mixed|none>
  OUMMA|v=…|l06|front=<cycle ou région>|civ=<expansion|apogee|decline|crisis|reconstruction|none>
  OUMMA|v=…|l06|front=<clé>|links=0|1+|3+|6+|10+   (liens L05 comptés)
Événements ponctuels (écrits par les effets L02) : event=dar_founded, event=dar_dissolved.
Relancer après tout ajout de front : python3 tools/gen/l06/gen_l06_observer.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "gen"))
from fronts import FRONTS  # noqa: E402

VERSION = "0.10.0"
P = f"OUMMA|v={VERSION}|l06"
EVENTS = ROOT / "mod" / "events" / "oumma_l06_observer_events.txt"
ON_ACTIONS = ROOT / "mod" / "common" / "on_action" / "oumma_l06_on_actions.txt"

ORDERS = ["caliphal", "sultanal", "emiral", "mixed"]
CIV = ["expansion", "apogee", "decline", "crisis", "reconstruction"]


def buckets(lhs, steps, label, indent):
    """Chaîne if/else_if décroissante : « lhs >= 10 → 10+ », …, sinon 0."""
    t = "\t" * indent
    out = []
    for n, s in enumerate(sorted(steps, reverse=True)):
        kw = "if" if n == 0 else "else_if"
        out.append(f'{t}{kw} = {{ limit = {{ {lhs(s)} }} error_log = "{label}={s}+" }}')
    out.append(f'{t}else = {{ error_log = "{label}=0" }}')
    return "\n".join(out)


def front_block(key):
    """Une région, ou le cycle commun (clé « cycle »), seul à porter l'ordre politique."""
    lab = f"{P}|front={key}"
    region = "oumma_cycle" if key == "cycle" else f"oumma_front_{key}"
    lines = [f"\t\tsituation:oumma_situation.situation_sub_region:{region} ?= {{"]
    if key == "cycle":
        lines += ["\t\t\tif = {", "\t\t\t\tlimit = { has_variable = oumma_l03_order }"]
        for n, o in enumerate(ORDERS):
            kw = "if" if n == 0 else "else_if"
            lines.append(f'\t\t\t\t{kw} = {{ limit = {{ var:oumma_l03_order = flag:{o} }} error_log = "{lab}|order={o}" }}')
        lines.append(f'\t\t\t\telse = {{ error_log = "{lab}|order=FAIL_UNKNOWN" }}')
        lines.append("\t\t\t}")
    lines.append("\t\t\tif = {")
    lines.append("\t\t\t\tlimit = { has_variable = oumma_l04_state }")
    for n, c in enumerate(CIV):
        kw = "if" if n == 0 else "else_if"
        lines.append(f'\t\t\t\t{kw} = {{ limit = {{ var:oumma_l04_state = flag:{c} }} error_log = "{lab}|civ={c}" }}')
    lines.append(f'\t\t\t\telse = {{ error_log = "{lab}|civ=FAIL_UNKNOWN" }}')
    lines.append("\t\t\t}")
    lines.append("\t\t\tif = {")
    lines.append("\t\t\t\tlimit = { has_variable = oumma_l05_links }")
    lines.append(buckets(lambda s: f"var:oumma_l05_links >= {s}", [1, 3, 6, 10], f"{lab}|links", 4))
    lines.append("\t\t\t}")
    lines.append("\t\t}")
    return "\n".join(lines)


def main():
    keys = [f["key"] for f in FRONTS]
    assert len(keys) == len(set(keys))
    e = ["\ufeff# FICHIER GÉNÉRÉ par tools/gen/l06/gen_l06_observer.py : ne pas modifier à la main.",
         "# L06 — journal annuel des couches L01–L05 pour la campagne observateur.",
         "namespace = oumma_l06",
         "",
         "oumma_l06.0001 = {",
         "\thidden = yes",
         "\tscope = none",
         "\ttrigger = {",
         "\t\toumma_test_log_on_trigger = yes",
         "\t\texists = situation:oumma_situation",
         "\t}",
         "\timmediate = {",
         f'\t\terror_log = "OUMMA|v={VERSION}|event=L06_YEAR"',
         "\t\toumma_log_date_effect = yes",
         "\t\tif = {",
         "\t\t\tlimit = { oumma_l02_political_dar_trigger = yes }",
         f'\t\t\terror_log = "{P}|dar=yes"',
         "\t\t\ttitle:h_dar_al_islam.holder = {",
         buckets(lambda s: f"oumma_l02_member_count >= {s}", [1, 3, 5, 10], f"{P}|dar_members", 4),
         "\t\t\t}",
         "\t\t}",
         f'\t\telse = {{ error_log = "{P}|dar=no" }}',
         buckets(lambda s: f"any_in_global_list = {{ variable = oumma_l01_titles count >= {s} }}",
                 [1, 3, 5, 10, 20], f"{P}|signers", 2)]
    # Accords vivants par nature, lus sur les titres du registre (variables canon, voir oumma_l01_agreement_effects).
    active = {"recognition": "oumma_l01_recognition_active_trigger", "protection": "oumma_l01_protection_active_trigger",
              "support": "oumma_l01_support_active_trigger", "dar_member": "oumma_l02_member_active_trigger"}
    for kind, trig in active.items():
        e.append(buckets(lambda s, t=trig: f"any_in_global_list = {{ variable = oumma_l01_titles count >= {s} {t} = yes }}",
                         [1, 3, 5, 10], f"{P}|kind={kind}|titles", 2))
    for k in ["cycle"] + keys:
        e.append(front_block(k))
    e += ["\t}", "}", ""]
    EVENTS.write_text("\n".join(e), encoding="utf-8")

    ON_ACTIONS.write_text("\n".join([
        "\ufeff# FICHIER GÉNÉRÉ par tools/gen/l06/gen_l06_observer.py : ne pas modifier à la main.",
        "# L06 — journal annuel des couches L01–L05 (règle « Journal de test »).",
        "yearly_global_pulse = { on_actions = { oumma_l06_observer } }",
        "",
        "oumma_l06_observer = {",
        "\tevents = { oumma_l06.0001 }",
        "}",
        ""]), encoding="utf-8")
    print(f"{EVENTS.relative_to(ROOT)} : {len(keys)} fronts ; {ON_ACTIONS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
