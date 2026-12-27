"""Outils communs aux récits de la vie de cour et des confréries (0.16.0), au-dessus de tools/gen/v12/story_lib.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v12"))
import story_lib as lib  # noqa: E402
from story_lib import (MOD, artifact, beat, block, can_pay, cycle, decision, ind, later, legit, like, log, mods_file, opt, pay, pool,  # noqa: E402,F401
                       poor, pulse, stress, write_loc)


class Tale(lib.Story):
    """Un récit de tools/gen/v13. Une jauge dont good vaut 0 s'affiche sans couleur de gain ou de perte."""

    def __init__(self, ns, script, gauges, key=""):
        super().__init__(ns, script, gauges)
        self.key = key
        self.GT = "exists = scope:story\nscope:story.story_owner = root\n" if key else ""

    def put(self, rel, body):
        p = MOD / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"\ufeff# FICHIER GÉNÉRÉ par tools/gen/v13/{self.script} : ne pas modifier à la main.\n" + body, encoding="utf-8")

    def g(self, name, n):
        out = super().g(name, n)
        fr, en, good, _ = self.gauges[name]
        if good == 0:
            sign = f"+{n}" if n > 0 else str(n)
            key = f"{self.ns}_{name}_{'p' if n > 0 else 'm'}{abs(n)}"
            self.L.rows = [(k, f"{fr} : #V {sign}#!", f"{en}: #V {sign}#!") if k == key else (k, a, b) for k, a, b in self.L.rows]
        return out

    def texts(self, *rows):
        for k, fr, en in rows:
            self.text(k, fr, en)

    def modifiers(self, rel, rows):
        """rows : (clé, icône, lignes, FR, EN, desc FR, desc EN)."""
        self.put(rel, "\n" + mods_file(rows))
        for k, _, _, fr, en, dfr, den in rows:
            self.text(k, fr, en)
            self.text(k + "_desc", dfr, den)

    def find(self):
        """scope = personnage. Retrouve son récit."""
        return f"random_owned_story = {{\n\tlimit = {{ story_type = {self.key} }}\n\tsave_scope_as = story\n}}\n"

    def owns(self, inner=""):
        return f"any_owned_story = {{\n\tstory_type = {self.key}\n{ind(inner, 1) if inner else ''}}}\n"

    def need(self, tag, fr, en, inner):
        """Une condition de décision lue dans le récit, avec sa phrase."""
        self.text(f"{self.ns}_{tag}_tt", fr, en)
        return block("custom_tooltip", f"text = {self.ns}_{tag}_tt\n" + self.owns(inner))

    def companions(self):
        """scope = récit. Crée une figure du récit à la cour et la garde dans la variable $ROLE$."""
        return f"""
# scope = récit. Une figure du récit rejoint la cour. $FEMALE$ : chance sur cent d'une femme.
{self.ns}_companion_effect = {{
	story_owner = {{ save_scope_as = host }}
	create_character = {{
		employer = scope:host
		gender_female_chance = $FEMALE$
		age = $AGE$
		faith = $FAITH$
		rite = $RITE$
		culture = scope:host.culture
		dynasty = none
		trait = $EDUCATION$
		random_traits = yes
		save_scope_as = companion
	}}
	set_variable = {{ name = $ROLE$ value = scope:companion }}
	{self.ns}_figures_effect = yes
}}
"""

    def join(self, role, age, education, female=0, faith="scope:host.faith", rite="scope:host.rite"):
        return (f"hidden_effect = {{\n\tscope:story = {{\n\t\t{self.ns}_companion_effect = {{ ROLE = {role} AGE = {age} EDUCATION = {education} "
                f"FEMALE = {female} FAITH = {faith} RITE = {rite} }}\n\t}}\n}}\n") + ref(role)

    def starter(self, limit_years, extra=""):
        """scope = personnage. Commence le récit ; $PATH$ choisit la voie."""
        return f"""
# scope = personnage. $PATH$ : la voie choisie.
{self.ns}_start_effect = {{
	custom_tooltip = {self.ns}_start_tt
	# Le récit n'existe pas encore quand le jeu affiche l'infobulle.
	hidden_effect = {{
		create_story = {{
			type = {self.key}
			save_scope_as = story
		}}
		scope:story ?= {{ set_variable = {{ name = path_$PATH$ value = yes }} }}
		set_global_variable = {{ name = {self.ns}_recent value = yes years = {limit_years} }}
{ind(extra, 2) if extra else ''}		if = {{
			limit = {{ oumma_test_log_on_trigger = yes }}
			error_log = "OUMMA|v=0.16.0|event={self.ns}_start |path= $PATH$ |who=[THIS.Char.GetLogName]"
			oumma_log_date_effect = yes
		}}
	}}
}}
"""


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def has(*vs):
    return "scope:story = {\n" + "".join(f"\thas_variable = {v}\n" for v in vs) + "}\n"


def hasnt(v):
    return f"scope:story = {{ NOT = {{ has_variable = {v} }} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def county(k, y=0):
    tail = f" years = {y}" if y else ""
    return f"capital_county ?= {{ add_county_modifier = {{ modifier = {k}{tail} }} }}\n"


def housemod(k, y):
    return f"house ?= {{ add_house_modifier = {{ modifier = {k} years = {y} }} }}\n"


def phase(n):
    return (f"hidden_effect = {{\n\tscope:story = {{\n\t\tset_variable = {{ name = phase value = {n} }}\n"
            "\t\tset_variable = { name = beats value = 0 }\n\t}\n}\n")


def ulema(n):
    return f"custom_tooltip = oumma_tale_ulema_{'p' if n > 0 else 'm'}{abs(n)}_tt\nhidden_effect = {{ oumma_v07_change_ulema_effect = {{ VALUE = {n} }} }}\n"


def die(who, reason):
    return f"scope:{who} ?= {{ death = {{ death_reason = {reason} }} }}\n"


def prosper(n):
    return f"capital_county ?= {{ change_prosperity_level = {n} }}\n"


ULEMA = (5, 10, 15, -5, -10, -15)


def ulema_texts(S):
    for n in ULEMA:
        k = f"oumma_tale_ulema_{'p' if n > 0 else 'm'}{abs(n)}_tt"
        s = f"+{n}" if n > 0 else str(n)
        c = "P" if n > 0 else "N"
        S.text(k, f"Appui des oulémas : #{c} {s}#!", f"Support of the ulema: #{c} {s}#!")


END = "hidden_effect = { scope:story = { end_story = yes } }\n"
XP = lambda t, n: f"add_{t}_lifestyle_xp = {n}\n"  # noqa: E731
STRESS = lambda size, k="gain": f"add_stress = {size}_stress_{k}\n"  # noqa: E731
