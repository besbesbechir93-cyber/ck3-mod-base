"""Génère tout le code qui dépend de la liste des fronts (table unique : tools/gen/fronts.py).

    python3 tools/gen/gen_fronts.py

Fichiers produits (ne pas les modifier à la main) :
  mod/map_data/geographical_regions/oumma_regions.txt    une région par front (royaumes de jure)
  mod/common/scripted_effects/oumma_front_effects.txt    initialisation, phases historiques, copie des valeurs
  mod/common/script_values/oumma_front_values.txt        valeurs d'affichage et invasions historiques
  mod/events/oumma_front_events.txt                      événements qui citent les fronts (changement de phase,
                                                         aide, protection, tableau de l'Oumma)
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fronts import FRONTS, check  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
HEAD = "\ufeff# FICHIER GÉNÉRÉ par tools/gen/gen_fronts.py depuis tools/gen/fronts.py : ne pas modifier à la main.\n"
PHASES = ["caliphate", "coexistence", "fragmentation", "sultans", "crisis", "renewal"]
PERIODS = [("900.1.1", 0), ("1100.1.1", 1), ("1250.1.1", 2)]


def sr(f):
    return f"situation_sub_region:oumma_front_{f['key']}"


def regions():
    out = [HEAD, "# Une région par front du Destin de l'Oumma. Les régions ne se chevauchent pas.\n\n"]
    for f in FRONTS:
        etat = "front de base" if f["core"] else "front en sommeil"
        out.append(f"# {f['fr']} ({etat})\noumma_region_{f['key']} = {{\n\tkingdoms = {{ {' '.join(f['kingdoms'])} }}\n}}\n\n")
    return "".join(out)


def effects():
    o = [HEAD, "\n"]
    # Initialisation
    o.append("# root = situation. Identité et état de départ de chaque front.\noumma_init_fronts_effect = {\n")
    for f in FRONTS:
        o.append(f"\t{sr(f)} ?= {{\n\t\tset_variable = {{ name = oumma_front value = flag:{f['key']} }}\n")
        if f["core"]:
            o.append("\t\tset_variable = { name = oumma_core value = yes }\n\t\tset_variable = { name = oumma_awake value = yes }\n")
        if f["steppe"]:
            o.append("\t\tset_variable = { name = oumma_steppe value = yes }\n")
        o.append("\t}\n")
    o.append("\toumma_set_front_coa_effect = yes\n}\n\n")
    # Blasons des médaillons (aussi rattrapés à l'ouverture de la fenêtre pour les anciennes sauvegardes)
    o.append("# root = situation. Blason affiché sur le médaillon de chaque front.\noumma_set_front_coa_effect = {\n")
    for f in FRONTS:
        o.append(f"\t{sr(f)} ?= {{\n\t\tif = {{\n\t\t\tlimit = {{ NOT = {{ has_variable = oumma_coa }} exists = title:{f['coa']} }}\n"
                 f"\t\t\tset_variable = {{ name = oumma_coa value = title:{f['coa']} }}\n\t\t}}\n\t}}\n")
    o.append("}\n\n")
    # Phases historiques
    o.append("# root = situation. Phases de départ selon la date pour les fronts dont l'histoire est connue,\n"
             "# sinon selon la stabilité. Les fronts en sommeil gardent leur phase jusqu'au réveil.\n"
             "oumma_set_historical_phases_effect = {\n")
    for i, (date, idx) in enumerate(PERIODS):
        kw = "if" if i == 0 else "else_if"
        o.append(f"\t{kw} = {{\n\t\tlimit = {{ current_date < {date} }}\n")
        for f in FRONTS:
            if f["history"]:
                o.append(f"\t\t{sr(f)} ?= {{ change_phase = oumma_phase_{f['history'][idx]} }}\n")
        o.append("\t\tevery_situation_sub_region = {\n\t\t\tlimit = { has_variable = oumma_awake NOT = { has_variable = oumma_core } }\n"
                 "\t\t\toumma_front_phase_by_stability_effect = yes\n\t\t}\n\t}\n")
    o.append("\telse = {\n\t\tevery_situation_sub_region = {\n\t\t\tlimit = { has_variable = oumma_awake }\n"
             "\t\t\toumma_front_phase_by_stability_effect = yes\n\t\t}\n\t}\n}\n\n")
    # Copie dans des variables globales
    o.append("# Copie de l'état de chaque front dans des variables globales : textes et journal de test.\n"
             "oumma_mirror_globals_effect = {\n\tsituation:oumma_situation ?= {\n")
    for f in FRONTS:
        k = f["key"]
        o.append(f"\t\t{sr(f)} ?= {{\n\t\t\tif = {{\n\t\t\t\tlimit = {{ has_variable = oumma_awake }}\n"
                 f"\t\t\t\tset_global_variable = {{ name = oumma_awake_{k} value = yes }}\n"
                 f"\t\t\t\tset_global_variable = {{ name = oumma_stab_{k} value = oumma_front_stability }}\n"
                 f"\t\t\t\tset_global_variable = {{ name = oumma_phase_{k} value = oumma_front_phase_number }}\n"
                 + "".join(f"\t\t\t\tset_global_variable = {{ name = oumma_{i}_{k} value = oumma_front_{i} }}\n"
                           for i in ("cohesion", "authority", "prosperity", "pressure"))
                 + f"\t\t\t}}\n\t\t\telse_if = {{\n\t\t\t\tlimit = {{ has_global_variable = oumma_awake_{k} }}\n"
                 f"\t\t\t\tremove_global_variable = oumma_awake_{k}\n\t\t\t}}\n\t\t}}\n")
    o.append("\t}\n}\n")
    return "".join(o)


def values():
    o = [HEAD, "\n# Stabilité d'un front pour les textes (EmptyScope.ScriptValue), 0 si le front dort.\n"]
    for f in FRONTS:
        k = f["key"]
        o.append(f"oumma_display_stab_{k} = {{\n\tvalue = 0\n\tif = {{\n\t\tlimit = {{ has_global_variable = oumma_stab_{k} }}\n"
                 f"\t\tvalue = global_var:oumma_stab_{k}\n\t}}\n}}\n")
    o.append("\n# scope = front. Multiplicateur des invasions aux époques historiques.\noumma_front_raid_mult = {\n\tvalue = 1\n")
    for f in FRONTS:
        for (a, b, m) in f["raids"]:
            o.append(f"\tif = {{\n\t\tlimit = {{\n\t\t\tvar:oumma_front ?= flag:{f['key']}\n"
                     f"\t\t\tcurrent_date >= {a}.1.1\n\t\t\tcurrent_date <= {b}.1.1\n\t\t}}\n\t\tmultiply = {m}\n\t}}\n")
    o.append("}\n")
    return "".join(o)


def events():
    o = [HEAD, "namespace = oumma_sit\n\n"]
    # 0001 : changement de phase
    o.append("# Changement de phase dans le front du joueur\noumma_sit.0001 = {\n\ttype = character_event\n"
             "\ttitle = {\n\t\tfirst_valid = {\n")
    for f in FRONTS:
        o.append(f"\t\t\ttriggered_desc = {{ trigger = {{ var:oumma_notify_front ?= flag:{f['key']} }} desc = oumma_sit.0001.t.{f['key']} }}\n")
    o.append("\t\t\tdesc = oumma_sit.0001.t\n\t\t}\n\t}\n\tdesc = {\n\t\tfirst_valid = {\n")
    for p in PHASES:
        o.append(f"\t\t\ttriggered_desc = {{ trigger = {{ var:oumma_notify_phase ?= flag:{p} }} desc = oumma_sit.0001.desc.{p} }}\n")
    o.append("\t\t\tdesc = oumma_sit.0001.desc\n\t\t}\n\t}\n\ttheme = realm\n"
             "\tleft_portrait = { character = root animation = thinking }\n\ttrigger = { has_variable = oumma_notify_phase }\n"
             "\toption = {\n\t\tname = oumma_sit.0001.a\n\t\tcustom_tooltip = oumma_sit.0001.a.tt\n\t}\n}\n\n")
    # 0100 : aide
    o.append("# Aider un autre front : un choix par front éveillé et instable\noumma_sit.0100 = {\n\ttype = character_event\n"
             "\ttitle = oumma_sit.0100.t\n\tdesc = oumma_sit.0100.desc\n\ttheme = diplomacy\n"
             "\tleft_portrait = { character = root animation = personality_honorable }\n")
    for f in FRONTS:
        k = f["key"]
        o.append(f"""	option = {{
		name = oumma_sit.0100.{k}
		trigger = {{
			situation:oumma_situation ?= {{
				{sr(f)} ?= {{
					has_variable = oumma_awake
					oumma_front_stability < 50
				}}
			}}
		}}
		oumma_aid_front_effect = {{ FRONT = flag:{k} }}
		add_prestige = 100
		ai_chance = {{
			base = 10
			modifier = {{ add = 20 capital_province = {{ geographical_region = oumma_region_{k} }} }}
		}}
	}}
""")
    o.append("""	option = {
		name = oumma_sit.0100.none
		trigger = {
			situation:oumma_situation ?= {
				NOT = {
					any_situation_sub_region = {
						has_variable = oumma_awake
						oumma_front_stability < 50
					}
				}
			}
		}
		oumma_change_rayonnement_effect = { VALUE = oumma_aid_cost }
		ai_chance = { base = 1 }
	}
}

""")
    # 0110 : protection
    o.append("# Devenir Protecteur d'un front : un choix par front éveillé hors du sien\noumma_sit.0110 = {\n"
             "\ttype = character_event\n\ttitle = oumma_sit.0110.t\n\tdesc = oumma_sit.0110.desc\n\ttheme = diplomacy\n"
             "\tleft_portrait = { character = root animation = personality_bold }\n")
    for f in FRONTS:
        k = f["key"]
        o.append(f"""	option = {{
		name = oumma_sit.0110.{k}
		trigger = {{
			NOT = {{ capital_province = {{ geographical_region = oumma_region_{k} }} }}
			situation:oumma_situation ?= {{ {sr(f)} ?= {{ has_variable = oumma_awake }} }}
		}}
		oumma_become_patron_effect = {{ FRONT = flag:{k} }}
		ai_chance = {{
			base = 10
			modifier = {{
				add = 30
				situation:oumma_situation ?= {{ {sr(f)} ?= {{ oumma_front_stability < 40 }} }}
			}}
		}}
	}}
""")
    o.append("}\n\n")
    # 0200 : tableau
    o.append("# Tableau de l'état de l'Oumma (une ligne par front éveillé)\noumma_sit.0200 = {\n\ttype = character_event\n"
             "\ttitle = oumma_sit.0200.t\n\tdesc = {\n\t\tdesc = oumma_sit.0200.desc\n")
    for f in FRONTS:
        o.append(f"\t\ttriggered_desc = {{ trigger = {{ has_global_variable = oumma_awake_{f['key']} }} desc = oumma_front_line_{f['key']} }}\n")
    o.append("\t}\n\ttheme = realm\n\tleft_portrait = { character = root animation = personality_rational }\n"
             "\timmediate = {\n\t\tsituation:oumma_situation ?= { oumma_mirror_globals_effect = yes }\n\t}\n"
             "\toption = { name = oumma_sit.0200.a }\n}\n")
    return "".join(o)


def main():
    n = check()
    files = {
        "mod/map_data/geographical_regions/oumma_regions.txt": regions(),
        "mod/common/scripted_effects/oumma_front_effects.txt": effects(),
        "mod/common/script_values/oumma_front_values.txt": values(),
        "mod/events/oumma_front_events.txt": events(),
    }
    for p, txt in files.items():
        (ROOT / p).write_text(txt, encoding="utf-8")
    print(n, "fronts ->", ", ".join(files))


if __name__ == "__main__":
    main()
