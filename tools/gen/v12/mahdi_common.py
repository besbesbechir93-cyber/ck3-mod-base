"""Définitions partagées par les trois modules du récit du Mahdi : jauges, conditions, raccourcis."""
from story_lib import Story

A = Story("oumma_dawa", "gen_mahdi_story.py", {
    "dawa": ("Prédication chez les Kutama", "Preaching Among the Kutama", -1,
             "change_global_variable = {{ name = oumma_dawa add = {n} }}\nclamp_global_variable = {{ name = oumma_dawa min = 0 max = 100 }}"),
    "will": ("Fermeté de Kairouan", "Resolve of Kairouan", 1, ""),
})
M = Story("oumma_mahdi", "gen_mahdi_story.py", {
    "fervor": ("Foi des Kutama", "Faith of the Kutama", 1, ""),
    "order": ("Paix de l'Ifriqiya", "Peace of Ifriqiya", 1, ""),
    "nile": ("Route de l'Égypte", "Road to Egypt", 1, ""),
})
D = lambda n: A.g("dawa", n)    # noqa: E731
F = lambda n: M.g("fervor", n)  # noqa: E731
O = lambda n: M.g("order", n)   # noqa: E731
V = lambda n: A.g("will", n)    # noqa: E731
N = lambda n: M.g("nile", n)    # noqa: E731

GT = "exists = scope:story\nscope:story.story_owner = root\n"
ALIVE = "{ is_alive = yes is_imprisoned = no }\n"


def ref(var, name=None):
    return f"scope:story.var:{var} ?= {{ save_scope_as = {name or var} }}\n"


def has(var):
    return f"scope:story.var:{var} ?= {ALIVE}"


def setv(name, value="yes"):
    return f"hidden_effect = {{ scope:story = {{ set_variable = {{ name = {name} value = {value} }} }} }}\n"


def flagged(name):
    return f"scope:story = {{ has_variable = {name} }}\n"


def cmod(key, years):
    return f"add_character_modifier = {{ modifier = {key} years = {years} }}\n"


PRE = ref("preacher")
MIS = ref("missionary")
YAZ = ref("donkey_man")
DESERT = "scope:donkey_man ?= {\n\tadd_character_modifier = { modifier = oumma_mahdi_desertion_modifier years = 5 }\n}\n"




def once(key):
    """Condition et marque d'un choix offert une seule fois par récit."""
    return f"scope:story = {{ NOT = {{ has_variable = {key} }} }}\n", setv(key)


def army(name, levies, kind, stacks, where="root.capital_province"):
    """Une armée qui rejoint le personnage du scope."""
    return (f"spawn_army = {{\n\tname = {name}\n\tlevies = {levies}\n\tmen_at_arms = {{ type = {kind} stacks = {stacks} }}\n"
            f"\tlocation = {where}\n\tuses_supply = no\n\tinheritable = yes\n}}\n")
