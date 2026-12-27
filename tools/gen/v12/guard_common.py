"""Définitions partagées par les modules du récit des gardes : jauges, conditions, issues."""
from story_lib import Story, later

NS = "oumma_guard"
S = Story(NS, "gen_guard_story.py", {
    "wrath": ("Colère des gardes", "Anger of the Guards", -1, ""),
    "palace": ("Emprise du calife", "Grip of the Caliph", 1, ""),
    "plot": ("Force du complot", "Strength of the Plot", 1, ""),
    "fight": ("Issue du combat", "Tide of the Fight", 1, ""),
})
W = lambda n: S.g("wrath", n)   # noqa: E731
P = lambda n: S.g("palace", n)  # noqa: E731
C = lambda n: S.g("plot", n)    # noqa: E731
B = lambda n: S.g("fight", n)   # noqa: E731

GT = "exists = scope:story\nscope:story.story_owner = root\n"
CHIEF = "scope:story.var:chief ?= { is_alive = yes is_imprisoned = no }\n"
RIVAL = "scope:story.var:rival ?= { is_alive = yes is_imprisoned = no }\n"
PRINCE = "scope:story.var:prince ?= { is_alive = yes is_imprisoned = no }\n"
SC = "scope:story.var:chief ?= { save_scope_as = chief }\n"
SR = "scope:story.var:rival ?= { save_scope_as = rival }\n"
SP = "scope:story.var:prince ?= { save_scope_as = prince }\n"


def next_(n, days):
    return later(n, NS, days)


def flag(name):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {name} value = yes }} }} }}\n"


DEPOSE = "oumma_guard_depose_effect = yes\n"
END = {k: f"oumma_guard_end_{k}_effect = yes\n" for k in ("broken", "tamed", "cage")}
REVOLT = "oumma_guard_revolt_effect = yes\n"


def flagged(name):
    return f"scope:story = {{ has_variable = {name} }}\n"


def not_yet(name):
    return f"scope:story = {{ NOT = {{ has_variable = {name} }} }}\n"
