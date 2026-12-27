"""Base commune des récits de frontière (0.16.0) : la steppe, les marches du Taurus, les Francs.

S'appuie sur tools/gen/v12/story_lib.py et y ajoute ce que ces récits partagent : une vraie guerre, menée soit par un
chef sans terre (la horde, le roi venu de la mer), soit par un souverain, et le retour de son issue dans le récit.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v12"))
from story_lib import (Story, artifact, beat, block, can_pay, cycle, decision, ind, later, legit, like, mods_file, opt, pay,  # noqa: E402,F401
                       pool, poor, pulse, stress, write_loc)

GT = "exists = scope:story\nscope:story.story_owner = root\n"


class Frontier(Story):
    """Un récit de frontière. ns : préfixe ; key : type du récit."""

    def __init__(self, ns, script, gauges, key):
        super().__init__(ns, script, gauges)
        self.key = key

    def put(self, rel, body):
        super().put(rel, body)
        p = pathlib.Path(__file__).resolve().parents[3] / "mod" / rel
        p.write_text(p.read_text(encoding="utf-8").replace("tools/gen/v12/", "tools/gen/v13_frontiers/", 1), encoding="utf-8")

    def person(self, role, name, age, faith, rite, culture, edu, trait):
        """Un personnage du récit, créé s'il manque, puis nommé scope:<role>. name vide : prénom tiré de sa culture."""
        named = f"NAME = {name} " if name else ""
        eff = f"{self.ns}_person_effect" if name else f"{self.ns}_stranger_effect"
        return ("hidden_effect = {\n\tscope:story = {\n\t\tif = {\n"
                f"\t\t\tlimit = {{ NOT = {{ var:{role} ?= {{ is_alive = yes }} }} }}\n"
                f"\t\t\t{eff} = {{ ROLE = {role} {named}AGE = {age} FAITH = {faith} RITE = {rite} CULTURE = {culture} EDUCATION = {edu} TRAIT = {trait} }}\n"
                "\t\t}\n\t}\n}\n" + ref(role))

    def people_effects(self):
        """Les deux effets qui créent un personnage, selon que son prénom est connu ou non."""
        out = ""
        for eff, named, where in ((f"{self.ns}_person_effect", "\t\tname = $NAME$\n", "\t\temployer = scope:host\n"),
                                  (f"{self.ns}_stranger_effect", "", "\t\tlocation = scope:host.capital_province\n")):
            out += (f"\n# scope = récit. Un personnage du récit, gardé dans la variable $ROLE$.\n{eff} = {{\n"
                    "\tstory_owner = { save_scope_as = host }\n\tcreate_character = {\n" + where + named +
                    "\t\tgender_female_chance = 0\n\t\tage = $AGE$\n\t\tfaith = $FAITH$\n\t\trite = $RITE$\n\t\tculture = $CULTURE$\n"
                    "\t\tdynasty = none\n\t\ttrait = $EDUCATION$\n\t\ttrait = $TRAIT$\n\t\trandom_traits = yes\n\t\tsave_scope_as = new_person\n\t}\n"
                    f"\tset_variable = {{ name = $ROLE$ value = scope:new_person }}\n\t{self.ns}_figures_effect = yes\n}}\n")
        return out

    def transfer(self, host, on_new, new_seat=""):
        """scope = récit. Il suit le siège (var:seat) ; new_seat : ce qu'on essaie quand le siège ne convient plus."""
        return (f"\n# scope = récit. Le siège a changé de main, ou son titulaire n'est plus sur la frontière.\n{self.ns}_transfer_effect = {{\n"
                "\tsave_scope_as = story\n\tif = {\n"
                f"\t\tlimit = {{ var:seat.holder ?= {{ {host} = yes }} }}\n"
                "\t\tvar:seat.holder = { save_scope_as = new_host }\n\t}\n" + ind(new_seat, 1) +
                "\tif = {\n\t\tlimit = { exists = scope:new_host }\n\t\tmake_story_owner = scope:new_host\n"
                f"\t\t{self.ns}_figures_effect = yes\n\t\tscope:new_host = {{ trigger_event = {{ id = {on_new} days = 12 }} }}\n\t}}\n"
                "\telse = { end_story = yes }\n}\n")

    def heir_hook(self):
        self.hidden(9980, f"scope:story = {{ {self.ns}_transfer_effect = yes }}\n", trigger="exists = scope:story", scope="landed_title")


def lg(event, extra=""):
    return (f'if = {{\n\tlimit = {{ oumma_test_log_on_trigger = yes }}\n\terror_log = "OUMMA|v=0.16.0|event={event}{extra}"\n'
            "\toumma_log_date_effect = yes\n}\n")


def ref(var, name=None):
    return f"scope:story.var:{var} ?= {{ save_scope_as = {name or var} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def setv(name, value="yes", extra=""):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {name} value = {value}{extra} }} }} }}\n"


def has(v):
    return f"scope:story = {{ has_variable = {v} }}\n"


def hasnt(v):
    return f"scope:story = {{ NOT = {{ has_variable = {v} }} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


END = "hidden_effect = { scope:story ?= { end_story = yes } }\n"


def army(name, levies, kinds, where, war="", commander=""):
    """kinds : [(type, compagnies)]."""
    rows = "".join(f"\tmen_at_arms = {{ type = {k} stacks = {n} }}\n" for k, n in kinds)
    return (f"spawn_army = {{\n\tname = {name}\n\tlevies = {levies}\n{rows}\tlocation = {where}\n\tuses_supply = no\n\tinheritable = yes\n"
            + (f"\twar = {war}\n" if war else "") + (f"\tsave_scope_as = {commander}_army\n" if commander else "") + "}\n"
            + (f"if = {{\n\tlimit = {{ exists = scope:{commander}_army }}\n\tscope:{commander}_army = {{ assign_commander = scope:{commander} }}\n}}\n" if commander else ""))


def war_end(cb, who, side):
    """scope = un belligérant. Met fin à la guerre du récit ; side : attacker, defender ou white_peace."""
    return f"random_character_war = {{\n\tlimit = {{\n\t\tusing_cb = {cb}\n\t\tprimary_{who} = prev\n\t}}\n\tend_war = {side}\n}}\n"


def horde_start(ns, chief, cb, target, title, where, armies, coa=""):
    """scope quelconque. Un chef sans terre reçoit un titre temporaire, déclare la guerre et lève son armée.
    Modèle : fp3_zanj_rebellion_war, déjà repris par la garde turque et l'Homme à l'âne."""
    return f"""{chief} = {{
	if = {{
		limit = {{ is_imprisoned = yes }}
		release_from_prison = yes
	}}
}}
create_dynamic_title = {{
	tier = duchy
	name = {ns}_horde_title
	adj = {ns}_horde_title_adj
}}
create_title_and_vassal_change = {{
	type = created
	save_scope_as = change
	add_claim_on_loss = no
}}
scope:new_title = {{
	set_capital_county = {where}
	set_landless_title = yes
	set_destroy_on_gain_same_tier = yes
	set_no_automatic_claims = yes
	set_can_be_named_after_dynasty = no
	change_title_holder = {{ holder = {chief} change = scope:change }}
}}
resolve_title_and_vassal_change = scope:change
scope:new_title = {{
	generate_coa = yes
	set_variable = {{ name = temporary_title value = yes }}
}}
{chief} = {{
	start_war = {{
		cb = {cb}
		target = {target}
		target_title = {title}
	}}
{ind(armies, 1)}}}
"""


def war_cb(key, tier, name, icon, landless, seat, win, lose, win_tt, invalid, settle="", peace="", white=True, months=18):
    """Une guerre de conquête pour un titre de droit. win et lose : effets cachés, scopes du casus belli.
    seat : comté qui revient à l'attaquant même si le siège ne l'a pas pris (titre ou scope).
    settle : effets dans la portée du chef sans terre devenu souverain."""
    clean = "scope:attacker = { oumma_guard_clean_title_effect = yes }\n" if landless else ""
    out = f"""icon = {icon}
group = event
ai = no
{"allow_hostages = no" if landless else ""}
combine_into_one = yes
target_titles = all
target_title_tier = {tier}
target_de_jure_regions_above = yes
ignore_effect = change_title_holder
use_de_jure_wargoal_only = yes

allowed_for_character = {{ always = yes }}
allowed_against_character = {{ always = yes }}
valid_to_start = {{ always = no }}

max_attacker_score_from_battles = 75
max_defender_score_from_battles = {100 if landless else 75}
max_attacker_score_from_occupation = 150
max_defender_score_from_occupation = {50 if landless else 150}
"""
    if landless:
        out += "landless_attacker_needs_armies = yes\nattacker_capital_gives_war_score = no\nfull_occupation_by_defender_gives_victory = no\n"
    out += f"defender_ticking_warscore_delay = {{ months = {months} }}\n"
    if not white:
        out += "white_peace_possible = no\n"
    out += "\n" + block("should_invalidate", invalid) + f"on_invalidated_desc = {key}_invalidated\n"
    if clean:
        out += block("on_invalidated", clean)
    out += "\non_declaration = { on_declared_war = yes }\n\n" + f"on_victory_desc = {key}_victory_desc\n"
    transfer = f"""create_title_and_vassal_change = {{
	type = conquest
	save_scope_as = change
	add_claim_on_loss = yes
}}
setup_invasion_cb = {{
	titles = target_titles
	attacker = scope:attacker
	defender = scope:defender
	change = scope:change
	take_occupied = no
}}
resolve_title_and_vassal_change = scope:change
"""
    if seat:
        cond = "scope:attacker = { is_landed = no }\n" if landless else f"NOT = {{ {seat}.holder.top_liege ?= scope:attacker }}\n"
        transfer += f"""if = {{
	limit = {{
		{cond.strip()}
		{seat}.holder ?= {{ target_is_same_character_or_above = scope:defender }}
	}}
	create_title_and_vassal_change = {{
		type = conquest
		save_scope_as = spoils
		add_claim_on_loss = yes
	}}
	{seat} = {{
		change_title_holder = {{ holder = scope:attacker change = scope:spoils take_baronies = yes }}
	}}
	resolve_title_and_vassal_change = scope:spoils
}}
"""
    if landless:
        transfer += "scope:attacker = {\n\tif = {\n\t\tlimit = { is_landed = yes }\n\t\toumma_guard_clean_title_effect = yes\n" + ind(settle, 2) + "\t}\n}\n"
    out += block("on_victory", f"on_victory_effect = yes\ncustom_tooltip = {win_tt}\n" + block("hidden_effect", transfer + win))
    out += f"\non_white_peace_desc = {key}_white_peace_desc\n"
    if white:
        out += block("on_white_peace", clean + block("hidden_effect", peace or "scope:attacker = { add_prestige = 0 }"))
    out += f"\non_defeat_desc = {key}_defeat_desc\n"
    out += block("on_defeat", "on_defeat_effect = yes\n" + clean + "scope:attacker = { add_prestige = major_prestige_loss }\nscope:defender = { add_prestige = major_prestige_gain }\n"
                 + block("hidden_effect", lose))
    out += f"""
transfer_behavior = transfer
on_primary_attacker_death = inherit
on_primary_defender_death = inherit
attacker_allies_inherit = yes
defender_allies_inherit = yes

war_name = "{name}"
war_name_base = "{name}"
cb_name = "{name}"
interface_priority = 80
attacker_wargoal_percentage = 0.8
"""
    return "\n" + block(key, out)


def war_texts(S, key, name, title, victory, peace, defeat, ended):
    """Textes d'une guerre. Chaque argument : (FR, EN)."""
    S.text(key, *title)
    S.text(name, f"${key}$", f"${key}$")
    for suffix, pair in (("victory_desc", victory), ("white_peace_desc", peace), ("defeat_desc", defeat), ("invalidated", ended)):
        S.text(f"{key}_{suffix}", *pair)


def modifiers(S, rows):
    """rows : (clé, icône, lignes, FR, EN, description FR, description EN)."""
    S.put(f"common/modifiers/{S.ns}_modifiers.txt", "\n" + mods_file(rows))
    for k, _, _, fr, en, dfr, den in rows:
        S.text(k, fr, en)
        S.text(k + "_desc", dfr, den)
