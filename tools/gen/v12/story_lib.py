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

    def shown(self, trig):
        """Le jeu n'a pas de texte pour comparer une variable de récit : ces conditions reçoivent une phrase."""
        parts, depth, cur = [], 0, []
        for ln in trig.strip("\n").split("\n"):
            cur.append(ln)
            depth += ln.count("{") - ln.count("}")
            if depth == 0:
                parts.append("\n".join(cur))
                cur = []
        raw = [p for p in parts if ("var:" in p or "has_variable" in p) and not p.startswith("custom_tooltip")]
        if not raw:
            return trig
        key = f"{self.ns}_past_choice_tt"
        self.text(key, "La situation et vos choix passés le permettent", "The situation and your past choices allow it")
        rest = [p for p in parts if p not in raw]
        return "\n".join([block("custom_tooltip", f"text = {key}\n" + "\n".join(raw)).rstrip("\n")] + rest)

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
                op["trig"] = self.shown(op["trig"])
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


def decision(S, key, name, desc, tip, confirm, shown, effect, valid="", cost="", years=3, ai=20, ai_mods="",
             picture="decision_realm", sort=90):
    """Une décision de récit : ce que le joueur peut faire entre deux évènements. Textes : (FR, EN)."""
    for suffix, pair in (("", name), ("_desc", desc), ("_tooltip", tip), ("_confirm", confirm)):
        S.text(key + suffix, *pair)
    out = (f'picture = {{ reference = "gfx/interface/illustrations/decisions/{picture}.dds" }}\n'
           f"decision_group_type = oumma\nsort_order = {sort}\nai_check_interval = 24\n")
    out += f"cooldown = {{ years = {years} }}\n" if years else ""
    out += block("is_shown", shown)
    out += block("is_valid", valid) if valid else ""
    out += block("is_valid_showing_failures_only", "is_available_adult = yes")
    out += f"cost = {{ {cost} }}\n" if cost else ""
    out += block("effect", effect)
    out += "ai_potential = { always = yes }\n" + block("ai_will_do", f"base = {ai}\n{ai_mods}")
    return block(key, out)


def artifact(S, key, kind, visuals, wealth, name, desc):
    """Un objet que le personnage garde et transmet. Son modificateur porte la clé <key>_modifier."""
    S.text(key, *name)
    S.text(key + "_desc", *desc)
    return ("create_artifact = {\n"
            f"\tname = {key}\n\tdescription = {key}_desc\n\ttype = {kind}\n\tvisuals = {visuals}\n"
            f"\tmodifier = {key}_modifier\n\twealth = {wealth}\n\tquality = {wealth}\n"
            "\tdecaying = no\n\tgenerate_history = no\n\tsave_scope_as = newly_created_artifact\n}\n")


def cycle(S, key, icon, bg, gauges, people, setup, on_death, upkeep, groups):
    """Fichier de récit de la famille des califes. gauges : [(variable, valeur de départ)].
    people : variables du récit montrées dans la fenêtre. groups : effect_group déjà écrits."""
    ns = S.ns
    counters = "".join(
        f"basic_counter = {{\n\tvariable_name = \"{g}\"\n\tmin = 0\n\tmax = 100\n\tlabel = \"{ns}_{g}_label\"\n\ttooltip = \"{ns}_{g}_label_tt\"\n}}\n"
        for g, _ in gauges)
    vis = f'custom_string_key = {ns}_story_info\ncharacter_list = {{ variable_name = "figures" label = "{ns}_figures_label" }}\n' + counters
    init = "".join(f"set_variable = {{ name = {g} value = {v} }}\n" for g, v in gauges)
    init += "set_variable = { name = phase value = 1 }\nset_variable = { name = beats value = 0 }\n" + setup
    body = (f'visible = yes\nicon = {{ reference = "gfx/interface/icons/story_cycles/{icon}.dds" }}\n'
            f'background = {{ reference = "gfx/interface/illustrations/event_scenes/{bg}.dds" }}\n'
            + block("visualization", vis) + block("on_setup", init) + "on_end = {}\n"
            + block("on_owner_death", "save_scope_as = story\n" + on_death)
            + block("effect_group", "months = 1\n" + block("triggered_effect", "trigger = { always = yes }\n" + block("effect", upkeep)))
            + "".join(groups))
    S.put(f"common/story_cycles/{ns}_story.txt", "\n" + block(key, body))
    figures = "clear_variable_list = figures\n" + "".join(
        f"if = {{\n\tlimit = {{ var:{p} ?= {{ is_alive = yes }} }}\n\tadd_to_variable_list = {{ name = figures target = var:{p} }}\n}}\n" for p in people)
    return f"\n# scope = récit. Les visages montrés dans la fenêtre.\n" + block(f"{ns}_figures_effect", figures)


def pulse(days, first_valid, extra=""):
    """Un battement du récit. first_valid : [(condition, effets)], le premier valable s'applique."""
    trig = "story_owner = {\n\tis_alive = yes\n\tis_imprisoned = no\n}\n" + extra
    rows = "".join(block("triggered_effect", block("trigger", t) + block("effect", e)) for t, e in first_valid)
    return block("effect_group", f"days = {{ {days} }}\n" + block("trigger", trig) + block("first_valid", rows))


def beat(target):
    """Compte un battement et lance un évènement (id) ou une liste (on_action)."""
    what = target if "." in target else f"{{ on_action = {target} }}"
    return f"change_variable = {{ name = beats add = 1 }}\nstory_owner = {{ trigger_event = {what} }}\n"


def pool(name, *rows):
    """on_action : (poids, évènement)."""
    return block(name, block("random_events", "".join(f"{w} = {e}\n" for w, e in rows)))
