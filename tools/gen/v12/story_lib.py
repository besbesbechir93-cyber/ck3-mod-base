"""Outils communs aux grands récits (0.13.0) : évènements, jauges, tirages, textes FR/EN.

Chaque récit est un story cycle du jeu (common/story_cycles), visible dans la fenêtre du personnage.
Modèles : ep3_story_cycle_admin_eunuch (transmission par le titre), story_cycle_stewardship_duty_mediation
(plusieurs jauges), fp3 Zanj (révolte sans terre avec titre temporaire).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "v06"))
from loc import Loc, write_loc  # noqa: E402

MOD = pathlib.Path(__file__).resolve().parents[3] / "mod"


def ind(text, n):
    return "".join(("\t" * n + ln if ln.strip() else "") + "\n" for ln in text.strip("\n").split("\n"))


def block(name, body):
    return f"{name} = {{\n{ind(body, 1)}}}\n"


def log(event, extra=""):
    """Trace des essais seulement."""
    return (f'if = {{\n\tlimit = {{ oumma_test_log_on_trigger = yes }}\n\terror_log = "OUMMA|v=0.13.0|event={event}{extra}"\n'
            "\toumma_log_date_effect = yes\n}\n")


class Story:
    """Un récit : ses évènements, ses jauges (variables du récit, de 0 à 100) et ses textes."""

    def __init__(self, ns, script, gauges):
        self.ns, self.script, self.gauges = ns, script, gauges
        self.L = Loc()
        self.events, self.keys = [], set()
        self.count = 0

    def put(self, rel, body):
        p = MOD / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        head = f"\ufeff# FICHIER GÉNÉRÉ par tools/gen/v12/{self.script} : ne pas modifier à la main.\n"
        p.write_text(head + body, encoding="utf-8")

    def text(self, key, fr, en):
        if key not in self.keys:
            self.keys.add(key)
            self.L.add(key, fr, en)

    def g(self, name, n):
        """Change une jauge et l'annonce dans l'infobulle. good : +1 si une hausse aide le joueur."""
        fr, en, good, extra = self.gauges[name]
        key = f"{self.ns}_{name}_{'p' if n > 0 else 'm'}{abs(n)}"
        col = "P" if (n > 0) == (good > 0) else "N"
        sign = f"+{n}" if n > 0 else str(n)
        self.text(key, f"{fr} : #{col} {sign}#!", f"{en}: #{col} {sign}#!")
        return (f"custom_tooltip = {key}\nhidden_effect = {{\n{ind(extra.format(n=n) if extra else '', 1) if extra else ''}"
                f"\tscope:story ?= {{\n\t\tchange_variable = {{ name = {name} add = {n} }}\n"
                f"\t\tclamp_variable = {{ name = {name} min = 0 max = 100 }}\n\t}}\n}}\n")

    def tip(self, key, fr, en, effects):
        """Des effets cachés résumés par une phrase."""
        self.text(f"{self.ns}_{key}_tt", fr, en)
        return f"custom_tooltip = {self.ns}_{key}_tt\nhidden_effect = {{\n{ind(effects, 1)}}}\n"

    def _key(self, n, tag):
        return f"{self.ns}.{n:04d}.{tag}"

    def duel(self, n, tag, skill, versus, win, lose, base=50):
        """Épreuve du jeu : 50/50 déplacé par l'écart de compétence. win et lose : (texte FR, texte EN, effets)."""
        tgt = f"target = {versus}" if versus.startswith("scope:") else f"value = {versus}"
        out = f"duel = {{\n\tskill = {skill}\n\t{tgt}\n"
        for part, weight, mult in ((win, base, 3.5), (lose, 100 - base, -3.5)):
            k = self._key(n, tag + ("_win" if part is win else "_lose"))
            self.text(k, part[0], part[1])
            out += (f"\t{weight} = {{\n\t\tdesc = {k}\n\t\tcompare_modifier = {{ value = scope:duel_value multiplier = {mult} min = -{weight - 1} }}\n"
                    f"\t\tsend_interface_toast = {{\n\t\t\ttitle = {k}\n\t\t\tleft_icon = root\n{ind(part[2], 3)}\t\t}}\n\t}}\n")
        return out + "}\n"

    def chances(self, n, tag, *rows):
        """Tirage montré au joueur. rows : (poids, modificateurs, texte FR, texte EN, effets)."""
        out = "random_list = {\n"
        for i, (w, mods, fr, en, eff) in enumerate(rows):
            k = self._key(n, f"{tag}_{i + 1}")
            self.text(k, fr, en)
            out += (f"\t{w} = {{\n\t\tdesc = {k}\n" + (ind(mods, 2) if mods else "")
                    + f"\t\tsend_interface_toast = {{\n\t\t\ttitle = {k}\n\t\t\tleft_icon = root\n{ind(eff, 3)}\t\t}}\n\t}}\n")
        return out + "}\n"

    def hidden(self, n, immediate, trigger=None, scope=None):
        self.events.append(f"{self.ns}.{n:04d} = {{\n" + (f"\tscope = {scope}\n" if scope else "") + "\thidden = yes\n"
                           + (f"\ttrigger = {{\n{ind(trigger, 2)}\t}}\n" if trigger else "")
                           + f"\timmediate = {{\n{ind(immediate, 2)}\t}}\n}}\n")

    def ev(self, n, title, desc, options, left=("root", "thinking"), right=None, low=None, theme="realm", bg="throne_room",
           trigger="", immediate="", once=False, variants=()):
        """options : dicts opt(). variants : (trigger, FR, EN) placés avant le texte commun."""
        k = f"{self.ns}.{n:04d}"
        self.count += 1
        self.text(k + ".t", *title)
        self.text(k + ".desc", *desc)
        d = f"\tdesc = {k}.desc\n"
        if variants:
            d = "\tdesc = {\n\t\tfirst_valid = {\n"
            for i, (trig, fr, en) in enumerate(variants):
                self.text(f"{k}.desc_{i + 1}", fr, en)
                d += f"\t\t\ttriggered_desc = {{\n\t\t\t\ttrigger = {{\n{ind(trig, 5)}\t\t\t\t}}\n\t\t\t\tdesc = {k}.desc_{i + 1}\n\t\t\t}}\n"
            d += f"\t\t\tdesc = {k}.desc\n\t\t}}\n\t}}\n"
        o = f"{k} = {{\n\ttype = character_event\n\ttitle = {k}.t\n{d}\ttheme = {theme}\n\toverride_background = {{ reference = {bg} }}\n"
        for pos, p in (("left_portrait", left), ("right_portrait", right), ("lower_right_portrait", low)):
            if p:
                o += f"\t{pos} = {{\n\t\tcharacter = {p[0]}\n" + (f"\t\tanimation = {p[1]}\n" if p[1] else "") + "\t}\n"
        if once:
            trigger += f"\nscope:story = {{ NOT = {{ has_variable = seen_{n} }} }}"
            immediate = f"scope:story = {{ set_variable = {{ name = seen_{n} value = yes }} }}\n" + immediate
        if trigger.strip():
            o += f"\ttrigger = {{\n{ind(trigger, 2)}\t}}\n"
        if immediate.strip():
            o += f"\timmediate = {{\n{ind(immediate, 2)}\t}}\n"
        for i, op in enumerate(options):
            name = f"{k}.{chr(97 + i)}"
            self.text(name, op["fr"], op["en"])
            o += f"\toption = {{\n\t\tname = {name}\n"
            if op["trig"]:
                o += f"\t\ttrigger = {{\n{ind(op['trig'], 3)}\t\t}}\n"
            if op["eff"].strip():
                o += ind(op["eff"], 2)
            o += f"\t\tai_chance = {{\n\t\t\tbase = {op['ai']}\n" + (ind(op["mods"], 3) if op["mods"] else "") + "\t\t}\n\t}\n"
        self.events.append(o + "}\n")

    def write_events(self, rel):
        self.put(rel, f"namespace = {self.ns}\n\n" + "\n".join(self.events))


def opt(fr, en, eff="", ai=50, mods="", trig=""):
    return {"fr": fr, "en": en, "eff": eff, "ai": ai, "mods": mods, "trig": trig}


def pay(size):
    return f"remove_short_term_gold = {size}_gold_value\n"


def can_pay(size):
    return f"short_term_gold >= {size}_gold_value"


def poor(size):
    """L'IA garde de quoi vivre."""
    up = {"minor": "medium", "medium": "major", "major": "major"}[size]
    return f"modifier = {{ factor = 0.2 short_term_gold < {up}_gold_value }}"


def stress(**traits):
    """stress(brave='medium', craven='-minor') : + inquiète, - soulage."""
    rows = "".join(f"\t{t} = {v.lstrip('-')}_stress_impact_{'loss' if v.startswith('-') else 'gain'}\n" for t, v in traits.items())
    return "stress_and_fulfillment_impact = {\n" + rows + "}\n"


def like(who, mod, n, target="root"):
    return f"scope:{who} ?= {{ add_opinion = {{ target = {target} modifier = {mod}_opinion opinion = {n} }} }}\n"


def legit(size):
    return f"if = {{\n\tlimit = {{ has_legitimacy = yes }}\n\tadd_legitimacy = {size}\n}}\n"


def later(n, ns, days):
    return f"trigger_event = {{ id = {ns}.{n:04d} days = {days} }}\n"


def mods_file(rows):
    """rows : (clé, icône, lignes, FR, EN, desc FR, desc EN)."""
    return "\n".join(block(k, f"icon = {icon}\n{lines}") for k, icon, lines, *_ in rows)
