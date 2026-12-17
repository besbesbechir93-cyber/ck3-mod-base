"""Chantier A (0.6.0) : les effets de phase des luttes ibérique et perse reviennent dans le cycle de l'Oumma.

Le jeu teste chaque effet de lutte avec `has_struggle_phase_parameter = X` dans un bloc à portée de lutte
(any_character_struggle, any_county_struggle, struggle:persian_struggle...). Ce générateur relit base/game,
et pour chaque objet du jeu qui fait ce test, il écrit une copie du même nom, chargée après le jeu
(fichiers zz_oumma_v06_bridge.txt), où chaque bloc de test devient :

    OR = { <bloc vanilla inchangé> AND = { oumma_sp_<portée>_X = yes } }

Les fichiers du jeu ne sont pas modifiés. Avec la règle « luttes vanilla », oumma_sp_* est toujours faux :
la copie se comporte exactement comme l'objet vanilla.

Relancer après chaque mise à jour du jeu : python3 tools/gen/v06/gen_struggle_bridge.py
"""
import collections
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
import os
# Version du jeu à copier : celle que le joueur lance (BRIDGE_GAME=chemin vers un dossier game extrait).
GAME = pathlib.Path(os.environ.get("BRIDGE_GAME", ROOT / "base" / "game"))
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_struggle_bridge.py : ne pas modifier à la main.\n"

# Phase de l'Oumma -> phase de lutte vanilla dont elle hérite les effets
PHASE_MAP = {
    "caliphate": "struggle_persia_phase_stabilisation",
    "coexistence": "struggle_iberia_phase_conciliation",
    "fragmentation": "struggle_persia_phase_unrest",
    "sultans": "struggle_iberia_phase_hostility",
    "crisis": "struggle_iberia_phase_opportunity",
    "renewal": "struggle_iberia_phase_compromise",
}

# Dossiers dont les objets sont rechargés sous le même nom
FOLDERS = ["casus_belli_types", "character_interactions", "decisions", "scripted_triggers", "script_values",
           "scripted_effects", "scripted_modifiers", "important_actions", "council_tasks", "schemes"]
# Dossiers laissés de côté en 0.6.0 (repli documenté dans le plan)
SKIPPED_FOLDERS = ["lifestyle_perks", "diarchies", "vassal_stances", "events"]

STRUGGLE_OPENER = re.compile(r"^(any_character_struggle|any_county_struggle|struggle:[a-z_]+\s*\??)\s*=$")
LOGIC = {"OR", "AND", "trigger_if", "trigger_else_if", "trigger_else", "custom_tooltip", "custom_description",
         "limit"}
NEGATIONS = {"NOT", "NOR", "NAND"}


def strip_comments(s):
    out = []
    for line in s.split("\n"):
        res, q = [], False
        for ch in line:
            if ch == '"':
                q = not q
            if ch == "#" and not q:
                break
            res.append(ch)
        out.append("".join(res))
    return "\n".join(out)


def phase_params():
    """param -> set of oumma phases (via PHASE_MAP)."""
    per_phase = collections.defaultdict(set)
    for f in (GAME / "common/struggle/struggles").glob("*_script.txt"):
        lines = strip_comments(f.read_text(encoding="utf-8-sig")).split("\n")
        depth, phase, kind_depth = 0, None, None
        for c in lines:
            m = re.match(r"\s*(struggle_[a-z_]+_phase_[a-z_]+)\s*=\s*\{", c)
            if m and depth == 2:
                phase = m.group(1)
            if re.search(r"\b[a-z_]*parameters\s*=\s*\{", c):
                kind_depth = depth
            if kind_depth is not None:
                for p in re.findall(r"([a-z_0-9]+)\s*=\s*yes", c):
                    if not p.endswith("parameters"):
                        per_phase[phase].add(p)
            depth += c.count("{") - c.count("}")
            if kind_depth is not None and depth <= kind_depth:
                kind_depth = None
    out = collections.defaultdict(set)
    for oph, vph in PHASE_MAP.items():
        for p in per_phase.get(vph, ()):
            out[p].add(oph)
    return out


def top_objects(text):
    """[(key, start, end)] des objets de premier niveau `key = { ... }` (texte sans commentaires)."""
    objs, i, n = [], 0, len(text)
    pat = re.compile(r"^([A-Za-z_0-9:.\-]+)\s*=\s*\{", re.M)
    while True:
        m = pat.search(text, i)
        if not m:
            break
        # vérifier qu'on est au niveau 0
        depth = text.count("{", 0, m.start()) - text.count("}", 0, m.start())
        if depth != 0:
            i = m.end()
            continue
        d, j = 1, m.end()
        while j < n and d:
            if text[j] == "{":
                d += 1
            elif text[j] == "}":
                d -= 1
            j += 1
        objs.append((m.group(1), m.start(), j))
        i = j
    return objs


def ancestors(text, pos):
    """Liste des (opener, open_brace_index) du plus proche au plus lointain."""
    res, d, i = [], 0, pos
    while i > 0:
        i -= 1
        ch = text[i]
        if ch == "}":
            d += 1
        elif ch == "{":
            if d == 0:
                ls = max(text.rfind("\n", 0, i), text.rfind("{", 0, i), text.rfind("}", 0, i)) + 1
                res.append((re.sub(r"\s+", " ", text[ls:i]).strip(), i))
            else:
                d -= 1
    return res


def opener_start(text, brace):
    ls = max(text.rfind("\n", 0, brace), text.rfind("{", 0, brace), text.rfind("}", 0, brace)) + 1
    while text[ls] in " \t":
        ls += 1
    return ls


def close_of(text, brace):
    d, j = 0, brace
    while True:
        if text[j] == "{":
            d += 1
        elif text[j] == "}":
            d -= 1
            if d == 0:
                return j + 1
        j += 1


def transform(obj_text, report, where):
    """Renvoie le texte transformé, ou None si rien à faire."""
    blocks = {}  # brace index -> (kind, set(params))
    hits = [(m.start(), m.group(1)) for m in
            re.finditer(r"has_struggle_phase_parameter\s*=\s*(\$?[A-Za-z_0-9]+\$?)", obj_text)]
    # Appels aux déclencheurs génériques du jeu : is_struggle_parameter_active_..._trigger = { PARAMETER = x ... }
    hits += [(m.start(), m.group(1)) for m in
             re.finditer(r"is_struggle_parameter_active_[a-z_]+_trigger\s*=\s*\{[^{}]*?PARAMETER\s*=\s*([a-z_0-9]+)",
                         obj_text)]
    for pos, param in hits:
        m = type("M", (), {"start": lambda self, p=pos: p})()
        chain = ancestors(obj_text, m.start())
        target, ok = None, True
        for opener, brace in chain:
            key = opener.rstrip("=").strip()
            if STRUGGLE_OPENER.match(opener):
                target = (opener, brace)
                break
            if key in NEGATIONS:
                ok = False
                break
            if key not in LOGIC:
                ok = False
                break
        if not ok or not target:
            report["skipped"].append(f"{where} : {param} (test sous NOT ou hors d'un bloc de lutte)")
            continue
        opener, brace = target
        kind = "county" if opener.startswith("any_county_struggle") else (
            "any" if opener.startswith("struggle:") else "char")
        blocks.setdefault(brace, [kind, set()])[1].add(param)
    if not blocks:
        return None
    out = obj_text
    for brace in sorted(blocks, reverse=True):
        kind, params = blocks[brace]
        s, e = opener_start(out, brace), close_of(out, brace)
        ours = " ".join(f"oumma_sp_{kind}_{p} = yes" for p in sorted(params))
        out = out[:s] + "OR = { " + out[s:e] + " AND = { " + ours + " } }" + out[e:]
        for p in params:
            report["used"][(kind, p)] += 1
    return out


def file_defines(text):
    return dict(re.findall(r"^(@[A-Za-z_0-9]+)\s*=\s*([^\n]+)$", text, re.M))


def triggers(pp, needed):
    o = [HEAD, "\n# Pont vers le cycle de l'Oumma : actif seulement avec la règle « Cycle de l'Oumma ».\n",
         "oumma_bridge_on_trigger = {\n\thas_game_rule = oumma_struggles_merged\n"
         "\texists = situation:oumma_situation\n}\n\n"]
    params = sorted({p for _, p in needed} | set(pp))
    for p in params:
        phases = sorted(pp.get(p, ()))
        o.append(f"# {p} : phases {', '.join(phases) if phases else 'aucune'}\n")
        for kind in ("char", "county", "any"):
            if not phases:
                o.append(f"oumma_sp_{kind}_{p} = {{ always = no }}\n")
                continue
            if kind == "char":
                ors = " ".join(f"oumma_character_front_in_phase_trigger = {{ PHASE = oumma_phase_{ph} }}" for ph in phases)
            elif kind == "county":
                ors = " ".join(f"oumma_county_front_in_phase_trigger = {{ PHASE = oumma_phase_{ph} }}" for ph in phases)
            else:
                subs = " ".join(f"sub_region_current_phase = oumma_phase_{ph}" for ph in phases)
                ors = ("situation:oumma_situation = { any_situation_sub_region = { has_variable = oumma_awake "
                       f"OR = {{ {subs} }} }} }}")
            o.append(f"oumma_sp_{kind}_{p} = {{\n\toumma_bridge_on_trigger = yes\n\tOR = {{ {ors} }}\n}}\n")
        o.append("\n")
    return "".join(o)


def onaction_bridge(report):
    """Gains écrits dans les on_actions vanilla : notre propre on_action rejoue le même `if`,
    avec seulement le test de l'Oumma (le cas vanilla reste traité par le jeu, sans double gain)."""
    hooks, bodies = [], []
    for f in sorted((GAME / "common/on_action").rglob("*.txt")):
        t = strip_comments(f.read_text(encoding="utf-8-sig", errors="ignore"))
        if "has_struggle_phase_parameter" not in t:
            continue
        for key, s0, e0 in top_objects(t):
            b = t[s0:e0]
            done, pieces = set(), []
            for m in re.finditer(r"has_struggle_phase_parameter\s*=\s*([a-z_0-9]+)", b):
                chain = ancestors(b, m.start())
                names = [o.rstrip("=").strip() for o, _ in chain]
                if "effect" not in names:
                    continue
                ie = names.index("effect")
                ifs = [i for i in range(ie) if names[i] == "if"]
                if not ifs:
                    continue
                top_if = max(ifs)
                if chain[top_if][1] in done:
                    continue
                done.add(chain[top_if][1])
                wrappers = names[top_if + 1:ie][::-1]
                if any(w not in ("hidden_effect", "root") and not w.startswith("scope:") for w in wrappers):
                    report["skipped"].append(f"on_action/{f.name}:{key} : {m.group(1)} (portée non reprise)")
                    continue
                brace = chain[top_if][1]
                blk = b[opener_start(b, brace):close_of(b, brace)]
                # remplacer chaque bloc de lutte par notre seul test
                for mm in sorted(re.finditer(r"has_struggle_phase_parameter\s*=\s*([a-z_0-9]+)", blk),
                                 key=lambda x: -x.start()):
                    anc = ancestors(blk, mm.start())
                    tgt = next(((o, br) for o, br in anc if STRUGGLE_OPENER.match(o)), None)
                    if not tgt:
                        continue
                    kind = "county" if tgt[0].startswith("any_county") else "char"
                    ss, ee = opener_start(blk, tgt[1]), close_of(blk, tgt[1])
                    blk = blk[:ss] + f"oumma_sp_{kind}_{mm.group(1)} = yes" + blk[ee:]
                for w in reversed(wrappers):
                    blk = f"{w} = {{ {blk} }}"
                pieces.append(blk)
            if pieces:
                name = f"oumma_v06_bridge_{key}"
                hooks.append(f"{key} = {{\n\ton_actions = {{ {name} }}\n}}\n")
                bodies.append(f"# Depuis {f.relative_to(GAME)}\n{name} = {{\n\teffect = {{\n" +
                              "\n".join(pieces) + "\n\t}\n}\n")
                report["objects"].append(f"on_action : {key} (rejoué)")
    if hooks:
        (MOD / "common/on_action/oumma_v06_bridge_on_actions.txt").write_text(
            "\ufeff" + HEAD + "\n" + "\n".join(hooks) + "\n" + "\n".join(bodies), encoding="utf-8")


def main():
    pp = phase_params()
    report = {"skipped": [], "used": collections.Counter(), "objects": [], "folders_skipped": collections.Counter()}
    per_folder = collections.defaultdict(list)
    # Paramètres passés par nom aux déclencheurs génériques (PARAMETER = x)
    passed = set()
    for f in sorted((GAME / "common").rglob("*.txt")):
        rel = f.relative_to(GAME / "common")
        folder = rel.parts[0]
        raw = f.read_text(encoding="utf-8-sig", errors="ignore")
        if "has_struggle_phase_parameter" not in raw and "PARAMETER" not in raw:
            continue
        text = strip_comments(raw)
        passed |= set(re.findall(r"\bPARAMETER\s*=\s*([a-z_0-9]+)", text))
        if "has_struggle_phase_parameter" not in text and "is_struggle_parameter_active_" not in text:
            continue
        if folder == "on_action":
            continue
        if folder not in FOLDERS:
            if "has_struggle_phase_parameter" in text:
                report["folders_skipped"][str(rel)] += text.count("has_struggle_phase_parameter")
            continue
        defines = file_defines(text)
        for key, s, e in top_objects(text):
            body = text[s:e]
            if "has_struggle_phase_parameter" not in body and "is_struggle_parameter_active_" not in body:
                continue
            if folder == "scripted_triggers" and key.startswith("is_struggle_parameter_active_"):
                continue
            new = transform(body, report, f"{rel}:{key}")
            if new is None:
                continue
            used_defs = [f"{d} = {defines[d]}" for d in defines if re.search(re.escape(d) + r"\b", new)]
            per_folder[str(rel.parent)].append((rel, key, new, used_defs))
            report["objects"].append(f"{rel.parent} : {key} ({rel.name})")
    for e in (GAME / "events").rglob("*.txt"):
        t = e.read_text(encoding="utf-8-sig", errors="ignore")
        if "has_struggle_phase_parameter" in t:
            report["folders_skipped"][str(e.relative_to(GAME))] += t.count("has_struggle_phase_parameter")

    onaction_bridge(report)
    # Écriture
    for folder, items in per_folder.items():
        out = [HEAD, "# Copies des objets vanilla qui testent un effet de lutte, avec le pont vers le cycle de l'Oumma.\n\n"]
        seen_defs = set()
        for rel, key, new, defs in items:
            for d in defs:
                if d not in seen_defs:
                    out.append(d + "\n")
                    seen_defs.add(d)
        out.append("\n")
        for rel, key, new, defs in items:
            out.append(f"# Depuis {rel}\n{new}\n\n")
        path = MOD / "common" / folder / "zz_oumma_v06_bridge.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\ufeff" + "".join(out), encoding="utf-8")
    (MOD / "common/scripted_triggers/oumma_v06_struggle_param_triggers.txt").write_text(
        "\ufeff" + triggers(pp, set(report["used"])), encoding="utf-8")

    rep = ["# Rapport du pont des luttes (0.6.0)\n",
           f"\n## Objets rechargés : {len(report['objects'])}\n"] + [f"- {x}\n" for x in report["objects"]]
    rep += [f"\n## Tests laissés de côté : {len(report['skipped'])}\n"] + [f"- {x}\n" for x in report["skipped"]]
    rep += ["\n## Fichiers non repris en 0.6.0 (événements, on_actions, compétences, vizirat, postures)\n"]
    rep += [f"- {k} : {v} test(s)\n" for k, v in sorted(report["folders_skipped"].items())]
    rep += ["\n## Correspondance des effets\n"]
    for p, ph in sorted(pp.items()):
        rep.append(f"- {p} : {', '.join(sorted(ph))}\n")
    (ROOT / "tools/gen/v06/bridge_report.md").write_text("".join(rep), encoding="utf-8")
    print(len(report["objects"]), "objets,", len(report["skipped"]), "tests laissés,",
          sum(report["folders_skipped"].values()), "tests dans des dossiers non repris")


if __name__ == "__main__":
    main()
