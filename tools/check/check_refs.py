"""Contrôle des références vers le jeu de base (complète check_mod.py).

    python3 tools/check/check_refs.py

Vérifie que chaque nom cité par le mod existe dans le jeu de base ou dans le mod :
modèles de personnage, modificateurs d'opinion, modificateurs statiques, traits, événements, images,
règles de partie, types d'hommes d'armes, bâtiments, titres, fois, religions, cultures, types de secret,
postes de cour, effets et déclencheurs scriptés appelés avec `= yes`.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOD = os.path.join(ROOT, "mod")
BASE = os.environ.get("CHECK_GAME", os.path.join(ROOT, "base", "game"))


def read(p):
    with open(p, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def strip(t):
    out = []
    for line in t.split("\n"):
        q, res = False, []
        for ch in line:
            if ch == '"':
                q = not q
            if ch == "#" and not q:
                break
            res.append(ch)
        out.append("".join(res))
    return "\n".join(out)


def files(root, sub, ext=".txt"):
    return glob.glob(os.path.join(root, sub, "**", "*" + ext), recursive=True)


def tops(sub, depth_key=0, ext=".txt"):
    names = set()
    for root in (BASE, MOD):
        for p in files(root, sub, ext):
            t = strip(read(p))
            d = 0
            for line in t.split("\n"):
                if d == depth_key:
                    for m in re.finditer(r"^\s*([A-Za-z_0-9.\-:]+)\s*=\s*\{", line):
                        names.add(m.group(1))
                d += line.count("{") - line.count("}")
    return names


def nested(sub, depth):
    """Noms définis à une profondeur donnée (ex. fois dans religions)."""
    names = set()
    for root in (BASE, MOD):
        for p in files(root, sub):
            t = strip(read(p))
            d = 0
            for line in t.split("\n"):
                m = re.match(r"^\s*([A-Za-z_0-9]+)\s*=\s*\{", line)
                if m and d == depth:
                    names.add(m.group(1))
                d += line.count("{") - line.count("}")
    return names


def main():
    defs = {
        "template": tops("common/scripted_character_templates"),
        "opinion": tops("common/opinion_modifiers"),
        "modifier": tops("common/modifiers") | tops("common/event_modifiers"),
        "trait": tops("common/traits") | {g for root in (BASE, MOD) for p in files(root, "common/traits")
                                          for g in re.findall(r"\bgroup\s*=\s*([a-z_0-9]+)", strip(read(p)))},
        "rule": nested("common/game_rules", 1),
        "maa": tops("common/men_at_arms_types"),
        "building": tops("common/buildings"),
        "secret": tops("common/secret_types"),
        "court_position": tops("common/court_positions/types"),
        "religion": tops("common/religion/religion_types"),
        # Florin 1.21 : les fois sont aussi déclarées à part (common/religion/faith_types)
        "faith": nested("common/religion/religion_types", 2) | tops("common/religion/faith_types"),
        "culture": tops("common/culture/cultures"),
        "decision_group": tops("common/decision_group_types"),
        "scripted": tops("common/scripted_triggers") | tops("common/scripted_effects"),
        "title": set(),
        "events": set(),
    }
    eng = set()
    for d in glob.glob("/root/.claude/plugins/synced/*/ck3-vanilla-dev-skills/references/engine-docs-1.21.0"):
        for f in ("effects", "triggers"):
            eng |= {e["name"] for e in json.load(open(os.path.join(d, f + ".json")))}
    defs["scripted"] |= eng
    for root in (BASE, MOD):
        for p in files(root, "common/landed_titles"):
            defs["title"] |= set(re.findall(r"\b([ekdcbh]_[A-Za-z_0-9\-]+)\s*=\s*\{", strip(read(p))))
        for p in files(root, "events"):
            defs["events"] |= set(re.findall(r"^([A-Za-z_0-9]+\.[0-9]+)\s*=\s*\{", strip(read(p)), re.M))
    # Paramètres de jeu : religion:, faith:, culture:, title:
    checks = [
        (r"\btemplate\s*=\s*([a-z_0-9]+)", "template"),
        (r"\b(?:add_opinion|reverse_add_opinion)\s*=\s*\{[^{}]*?\bmodifier\s*=\s*([a-z_0-9]+)", "opinion"),
        (r"\b(?:add_character_modifier|add_county_modifier|add_province_modifier|add_realm_modifier|"
         r"add_dynasty_modifier|add_house_modifier|remove_character_modifier|remove_county_modifier|"
         r"has_character_modifier|has_county_modifier|add_title_modifier)\s*=\s*\{[^{}]*?\bmodifier\s*=\s*([a-z_0-9]+)",
         "modifier"),
        (r"\b(?:add_character_modifier|add_county_modifier|remove_character_modifier|remove_county_modifier|"
         r"has_character_modifier|has_county_modifier|add_province_modifier)\s*=\s*([a-z_0-9]+)\b(?!\s*\{)", "modifier"),
        (r"\b(?:add_trait|has_trait|remove_trait|add_trait_force_tooltip|make_trait_active)\s*=\s*([a-z_0-9]+)", "trait"),
        (r"\bhas_game_rule\s*=\s*([a-z_0-9]+)", "rule"),
        (r"\bis_maa_type\s*=\s*([a-z_0-9]+)", "maa"),
        (r"\b(?:has_building|has_building_or_higher|add_building)\s*=\s*([a-z_0-9]+)", "building"),
        (r"\badd_secret\s*=\s*\{[^{}]*?\btype\s*=\s*([a-z_0-9]+)", "secret"),
        (r"\b(?:has_court_position|employs_court_position)\s*=\s*([a-z_0-9]+)", "court_position"),
        (r"\breligion:([a-z_0-9]+)", "religion"),
        (r"\bfaith:([a-z_0-9]+)", "faith"),
        (r"\bculture:([a-z_0-9]+)", "culture"),
        (r"\btitle:([ekdcbh]_[A-Za-z_0-9\-]+)", "title"),
        (r"\bdecision_group_type\s*=\s*([a-z_0-9]+)", "decision_group"),
        (r"\b(?:trigger_event\s*=\s*\{[^{}]*?\bid\s*=|trigger_event\s*=)\s*([a-z_0-9]+\.[0-9]+)", "events"),
        (r"\bon_expose\s*=\s*\{[^{}]*?trigger_event\s*=\s*([a-z_0-9]+\.[0-9]+)", "events"),
    ]
    errs = []
    # Les copies vanilla du pont (zz_oumma_v06_bridge) reprennent le code du jeu tel quel : non contrôlées ici.
    srcs = [p for p in files(MOD, "common") + files(MOD, "events") if "zz_oumma_v06_bridge" not in p and not p.endswith("game_rules/00_game_rules.txt")]
    for p in srcs:
        t = strip(read(p))
        rel = os.path.relpath(p, ROOT)
        for pat, kind in checks:
            for m in re.finditer(pat, t, re.S):
                name = m.group(1)
                # Nom composé par paramètre (ex. oumma_l04_$D$_chronic_modifier) : au moins une définition doit correspondre
                tail = re.match(r"[\w$]*", t[m.end(1):]).group(0)
                if "$" in name + tail:
                    pat = re.compile("^" + re.sub(r"\\\$\w+\\\$", r"\\w+", re.escape(name + tail)) + "$")
                    if any(pat.match(d) for d in defs[kind]):
                        continue
                    name += tail
                elif name in defs[kind]:
                    continue
                line = t.count("\n", 0, m.start()) + 1
                errs.append(f"{rel}:{line} : {kind} inconnu : {name}")
        # Un fichier d'évènements peut définir ses propres déclencheurs et effets.
        local = set(re.findall(r"^scripted_(?:trigger|effect)\s+(\w+)\s*=", t, re.M))
        for m in re.finditer(r"\b([a-z_0-9]+_(?:trigger|effect))\s*=\s*(?:yes|no|\{)", t):
            name = m.group(1)
            if name in defs["scripted"] or name in local or name == "ai_target_quick_trigger" or name.startswith(("trigger", "effect")):
                continue
            if name in ("custom_tooltip_trigger",):
                continue
            line = t.count("\n", 0, m.start()) + 1
            errs.append(f"{rel}:{line} : effet ou déclencheur scripté inconnu : {name}")
    # Images citées (gfx/...) : le fichier doit exister dans le jeu ou le mod
    for p in srcs + files(MOD, "gui", ".gui"):
        t = strip(read(p))
        for m in re.finditer(r'"(gfx/[^"\[\]]+\.(?:dds|png|tga))"', t):
            path = m.group(1)
            if not (os.path.exists(os.path.join(BASE, path)) or os.path.exists(os.path.join(MOD, path))):
                line = t.count("\n", 0, m.start()) + 1
                errs.append(f"{os.path.relpath(p, ROOT)}:{line} : image absente : {path}")
    # BOM en double (le premier mot du fichier devient illisible pour le jeu)
    for p in glob.glob(os.path.join(MOD, "**", "*"), recursive=True):
        if p.endswith((".txt", ".yml", ".gui")) and open(p, "rb").read(6) == b"\xef\xbb\xbf\xef\xbb\xbf":
            errs.append(f"{os.path.relpath(p, ROOT)} : BOM en double")
    # Icônes de traits : nom de fichier relatif à gfx/interface/icons/traits/
    for p in files(MOD, "common/traits"):
        t = strip(read(p))
        for m in re.finditer(r"^\s*icon\s*=\s*\"?([^\s\"{]+)\"?", t, re.M):
            f = m.group(1)
            rel = "gfx/interface/icons/traits/" + f
            if f.startswith("gfx/") or not (os.path.exists(os.path.join(BASE, rel)) or os.path.exists(os.path.join(MOD, rel))):
                errs.append(f"{os.path.relpath(p, ROOT)} : icône de trait introuvable : {f}")
    errs = sorted(set(errs))
    for e in errs:
        print("ERREUR", e)
    print(f"{len(errs)} erreur(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
