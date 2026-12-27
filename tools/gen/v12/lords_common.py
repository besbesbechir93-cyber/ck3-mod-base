"""Raccourcis du récit « Le dessein » (gen_lords_goals.py, lords_goal_events.py)."""
from story_lib import Story

NS, KEY = "oumma_goal", "oumma_story_goal"
S = Story(NS, "gen_lords_goals.py", {
    "work": ("Avancement", "Progress", 1, ""),
    "envy": ("Ombrage", "Suspicion", -1, ""),
})
# Dessein : premier numéro de ses évènements.
GOALS = {"governor": 100, "city": 200, "justice": 300, "house": 400, "road": 500}
GT = "exists = scope:story\nscope:story.story_owner = root\n"
W = lambda n: S.g("work", n)  # noqa: E731
V = lambda n: S.g("envy", n)  # noqa: E731


def AT(trig):
    body = "\n".join("\t" + ln for ln in trig.strip().split("\n"))
    return f"any_owned_story = {{\n\tstory_type = {KEY}\n{body}\n}}\n"


def ref(v):
    return f"scope:story.var:{v} ?= {{ save_scope_as = {v} }}\n"


def alive(v):
    return f"scope:story.var:{v} ?= {{ is_alive = yes }}\n"


def flag(v):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {v} value = yes }} }} }}\n"


def has(v):
    return f"scope:story = {{ has_variable = {v} }}\n"


def hasnt(v):
    return f"scope:story = {{ NOT = {{ has_variable = {v} }} }}\n"


def cmod(k, y):
    return f"add_character_modifier = {{ modifier = {k} years = {y} }}\n"


def county(k, y):
    return "capital_county = { add_county_modifier = { modifier = " + k + (f" years = {y}" if y else "") + " } }\n"


def cap(eff):
    """Effet sur le comté de la capitale."""
    return f"capital_county = {{ {eff} }}\n"


LOVE = lambda n: cap(f"add_popular_opinion = {n}")                       # noqa: E731
GROW = lambda n: cap(f"change_prosperity_progress_with_overflow = {n}")  # noqa: E731
HOLD = lambda n: cap(f"change_county_control = {n}")                     # noqa: E731


def liege(mod, n):
    return f"liege ?= {{ add_opinion = {{ target = root modifier = {mod}_opinion opinion = {n} }} }}\n"


def step(target_add=2):
    """Passe à l'étape suivante."""
    return ("hidden_effect = {\n\tscope:story = {\n\t\tchange_variable = { name = phase add = 1 }\n"
            f"\t\tif = {{\n\t\t\tlimit = {{ has_variable = goal_city }}\n\t\t\tset_variable = {{ name = target_level value = story_owner.capital_county.prosperity_level }}\n"
            f"\t\t\tchange_variable = {{ name = target_level add = {target_add} }}\n\t\t}}\n\t}}\n}}\n")


def end(how):
    return f"oumma_goal_end_effect = {{ HOW = {how} }}\n"
