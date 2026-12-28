"""Chantier A (0.6.0) : les effets de phase des luttes ibérique et perse reviennent dans le cycle de l'Oumma.

Le jeu teste chaque effet de lutte avec `has_struggle_phase_parameter = X` dans un bloc à portée de lutte
(any_character_struggle, any_county_struggle, struggle:persian_struggle...). Ce générateur relit base/game,
et pour chaque objet du jeu qui fait ce test, il écrit une copie du même nom, chargée après le jeu
(fichiers zz_oumma_v06_bridge.txt), où chaque bloc de test devient :

    OR = { <bloc vanilla inchangé> AND = { oumma_sp_<portée>_X = yes } }

Les fichiers du jeu ne sont pas modifiés. Avec la règle « luttes vanilla », oumma_sp_* est toujours faux :
la copie se comporte exactement comme l'objet vanilla.

0.6.4 : les phases de chaque effet viennent du tri par sens de param_sort.py (permanent / partagé / propre),
et le tableau du tri est écrit dans tools/gen/v06/tri_des_effets.md.

Relancer après chaque mise à jour du jeu : python3 tools/gen/v06/gen_struggle_bridge.py
"""
import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import param_sort  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
import os
# Version du jeu à copier : celle que le joueur lance (BRIDGE_GAME=chemin vers un dossier game extrait).
GAME = pathlib.Path(os.environ.get("BRIDGE_GAME", ROOT / "base" / "game"))
MOD = ROOT / "mod"
HEAD = "# FICHIER GÉNÉRÉ par tools/gen/v06/gen_struggle_bridge.py : ne pas modifier à la main.\n"
GRANT_SOURCE = "character_interactions/00_grant_titles_interaction.txt"
DAR_GRANT_INTERACTIONS = {"grant_titles_interaction", "grant_governorship_interaction"}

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


def strip_comments(s, preserve_offsets=False):
    out = []
    for line in s.split("\n"):
        res, q = [], False
        for ch in line:
            if ch == '"':
                q = not q
            if ch == "#" and not q:
                break
            res.append(ch)
        out.append("".join(res).ljust(len(line)) if preserve_offsets else "".join(res))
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
    all_params = set().union(*per_phase.values()) if per_phase else set()
    # 0.6.4 : tri par sens (permanent / partagé / propre) ; repli sur PHASE_MAP pour un effet inconnu
    sorted_pp, unsorted = collections.defaultdict(set), []
    for p in all_params:
        if p in param_sort.SORT:
            sorted_pp[p] = {param_sort.PHASE_KEY[x] for x in param_sort.SORT[p][0]}
        else:
            sorted_pp[p] = out.get(p, set())
            unsorted.append(p)
    vanilla = {p: sorted(ph.replace("struggle_", "").replace("_phase", "") for ph, ps in per_phase.items() if p in ps)
               for p in all_params}
    return sorted_pp, unsorted, vanilla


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


def transform(obj_text, report, where, source=None):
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
    out = obj_text if source is None else source
    for brace in sorted(blocks, reverse=True):
        kind, params = blocks[brace]
        parsed = out if source is None else strip_comments(out, preserve_offsets=True)
        s, e = opener_start(parsed, brace), close_of(parsed, brace)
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
                    report["used"][(kind, mm.group(1))] += 1
                    ss, ee = opener_start(blk, tgt[1]), close_of(blk, tgt[1])
                    blk = blk[:ss] + f"oumma_sp_{kind}_{mm.group(1)} = yes" + blk[ee:]
                # 0.8.4 : scope:character peut manquer (bâtiment sans payeur) -> ?= évite « Failed context switch »
                blk = re.sub(r"scope:character\s*=\s*\{", "scope:character ?= {", blk)
                for w in reversed(wrappers):
                    blk = f"{w} = {{ {blk} }}"
                pieces.append(blk)
            if pieces:
                name = f"oumma_v06_bridge_{key}"
                hooks.append(f"{key} = {{\n\ton_actions = {{ {name} }}\n}}\n")
                bodies.append(f"# Depuis {f.relative_to(GAME).as_posix()}\n{name} = {{\n\teffect = {{\n" +
                              "\n".join(pieces) + "\n\t}\n}\n")
                report["objects"].append(f"on_action : {key} (rejoué)")
    if hooks:
        (MOD / "common/on_action/oumma_v06_bridge_on_actions.txt").write_text(
            "\ufeff" + HEAD + "\n" + "\n".join(hooks) + "\n" + "\n".join(bodies), encoding="utf-8")


def caliph_protection():
    """`caliph_cant_be_dissolutioned` n'est lu par aucun script : le jeu protège le califat par la variable
    struggle_block_dissolution_faction sur d_sunni et e_arabia. Avec le cycle, le mod pose ou retire cette
    variable chaque année selon la phase du front où siège le calife."""
    eff = HEAD + """
oumma_v06_caliph_protection_effect = {
	if = {
		limit = {
			has_game_rule = oumma_struggles_merged
			exists = title:d_sunni.holder
		}
		if = {
			limit = { title:d_sunni.holder = { oumma_sp_char_caliph_cant_be_dissolutioned = yes } }
			title:d_sunni = { set_variable = struggle_block_dissolution_faction }
			title:e_arabia = { set_variable = struggle_block_dissolution_faction }
		}
		else = {
			title:d_sunni = { remove_variable = struggle_block_dissolution_faction }
			title:e_arabia = { remove_variable = struggle_block_dissolution_faction }
		}
	}
}
"""
    (MOD / "common/scripted_effects/oumma_v06_engine_param_effects.txt").write_text("\ufeff" + eff, encoding="utf-8")
    act = HEAD + """
yearly_global_pulse = {
	on_actions = { oumma_v06_caliph_protection }
}

oumma_v06_caliph_protection = {
	effect = {
		oumma_v06_caliph_protection_effect = yes
	}
}
"""
    (MOD / "common/on_action/oumma_v06_engine_param_on_actions.txt").write_text("\ufeff" + act, encoding="utf-8")


def sort_table(pp, unsorted, vanilla, report):
    """Tableau du tri, en français, pour le joueur."""
    fr = {v: param_sort.PHASE_FR[k] for k, v in param_sort.PHASE_KEY.items()}
    order = [param_sort.PHASE_KEY[k] for k in param_sort.ALL]
    used = collections.Counter()
    for (kind, p), n in report["used"].items():
        used[p] += n
    groups = {"permanent": [], "partagé": [], "propre": []}
    for p in pp:
        groups[param_sort.category([x for x in pp[p]]) if len(pp[p]) else "propre"].append(p)
    o = ["# Tri des effets des luttes (0.6.4)\n\n",
         "Chaque effet des luttes ibérique et perse est rangé par son sens : **permanent** (les 6 phases), ",
         "**partagé** (2 à 5 phases) ou **propre** à une phase. Le soutien au calife (traits partisan et opposant, ",
         "chaque année) est permanent lui aussi, hors tableau.\n\n",
         "Colonne « Branché » : nombre de tests du jeu reliés au cycle. 0 veut dire que l'effet n'agit pas encore ",
         "dans le cycle, la raison est écrite après son nom.\n\n"]
    o.append("| Groupe | Nombre |\n|---|---|\n")
    for g, ps in groups.items():
        o.append(f"| {g.capitalize()} | {len(ps)} |\n")
    o.append("\n## Effets par phase\n\n| Phase | Effets actifs |\n|---|---|\n")
    for ph in order:
        o.append(f"| {fr[ph]} | {sum(1 for p in pp if ph in pp[p])} |\n")
    for g, ps in groups.items():
        o.append(f"\n## {g.capitalize()}s ({len(ps)})\n\n| Effet | Phases de l'Oumma | Avant (vanilla) | Branché |\n|---|---|---|---|\n")
        for p in sorted(ps, key=lambda x: (-len(pp[x]), [order.index(y) for y in sorted(pp[x], key=order.index)], x)):
            label = param_sort.SORT.get(p, (None, p))[1]
            if p in param_sort.ENGINE:
                label += f" — {param_sort.ENGINE[p]}"
            elif not used[p]:
                label += " — lu seulement par des événements, le vizirat ou les postures de vassal (pas encore repris)"
            phs = "toutes" if len(pp[p]) == 6 else ", ".join(fr[x] for x in sorted(pp[p], key=order.index))
            n = "mod" if p in param_sort.MOD_HANDLED else used[p]
            o.append(f"| {label} (`{p}`) | {phs} | {', '.join(vanilla[p])} | {n} |\n")
    if unsorted:
        o.append("\n## Nouveaux effets non triés (repli sur l'ancienne correspondance)\n\n")
        o += [f"- `{p}`\n" for p in sorted(unsorted)]
    (ROOT / "tools/gen/v06/tri_des_effets.md").write_text("".join(o), encoding="utf-8")


def fix_border_raid(text):
    """0.8.5 : le raid frontalier vise un voisin ; la cible n'a pas à être elle-même dans un front
    en Sultans/Crise (Byzance n'est dans aucun front). On accepte si l'attaquant l'est."""
    i = text.find("fp2_border_raid = {")
    if i < 0:
        return text
    j = text.find("allowed_against_character", i)
    old = "AND = { oumma_sp_char_unlocks_border_raid_casus_belli = yes }"
    new = "AND = { scope:attacker = { oumma_sp_char_unlocks_border_raid_casus_belli = yes } }"
    k = text.find(old, j)
    if k < 0:
        return text
    return text[:k] + new + text[k + len(old):]


def guard_ended_struggles(text):
    """Les deux luttes sont closes avec la règle « Fusionnées » : ?= évite « Failed context switch » (E-041)."""
    return re.sub(r"(struggle:(?:persian|iberian)_struggle)(\s*)=(\s*\{)", r"\1\2?=\3", text)


def dar_vassalization_limit(text):
    """L'hégémon du Dar ne vassalise à l'amiable que des musulmans ou des détenteurs du socle,
    comme le jeu limite l'hégémon chinois (h_china) dans la même interaction."""
    i = text.find("offer_vassalization_interaction = {")
    if i < 0:
        return text
    old = "is_valid_showing_failures_only = {\n"
    k = text.find(old, i)
    assert k > 0, "offer_vassalization_interaction : bloc de validité introuvable"
    k += len(old)
    new = ("\t\tcustom_tooltip = {\n\t\t\ttext = oumma_req_dar_vassal_tt\n"
           "\t\t\toumma_dar_vassalization_target_trigger = yes\n\t\t}\n")
    return text[:k] + new + text[k:]


def main():
    pp, unsorted, vanilla = phase_params()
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
                report["folders_skipped"][rel.as_posix()] += text.count("has_struggle_phase_parameter")
            continue
        defines = file_defines(text)
        for key, s, e in top_objects(text):
            body = text[s:e]
            if "has_struggle_phase_parameter" not in body and "is_struggle_parameter_active_" not in body:
                continue
            # Les déclencheurs génériques à $PARAMETER$ sont traités à leurs appels (PARAMETER = x) ;
            # les déclencheurs nommés (mariages entre fois, conversion culturelle) sont rechargés (0.6.4).
            if folder == "scripted_triggers" and key.startswith("is_struggle_parameter_active_") and "$PARAMETER$" in body:
                continue
            new = transform(body, report, f"{rel.as_posix()}:{key}")
            if new is None:
                continue
            report["objects"].append(f"{rel.parent.as_posix()} : {key} ({rel.name})")
            # gen_grant_titles emits these definitions with the Dar office picker guard.
            # Still collect their parameters above so the bridge emits their scripted triggers.
            if rel.as_posix() == GRANT_SOURCE and key in DAR_GRANT_INTERACTIONS:
                continue
            used_defs = [f"{d} = {defines[d]}" for d in defines if re.search(re.escape(d) + r"\b", new)]
            per_folder[rel.parent.as_posix()].append((rel, key, new, used_defs))
    for e in (GAME / "events").rglob("*.txt"):
        t = e.read_text(encoding="utf-8-sig", errors="ignore")
        if "has_struggle_phase_parameter" in t:
            report["folders_skipped"][e.relative_to(GAME).as_posix()] += t.count("has_struggle_phase_parameter")

    onaction_bridge(report)
    caliph_protection()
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
            out.append(f"# Depuis {rel.as_posix()}\n{new}\n\n")
        path = MOD / "common" / folder / "zz_oumma_v06_bridge.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\ufeff" + guard_ended_struggles(dar_vassalization_limit(fix_border_raid("".join(out)))), encoding="utf-8")
    (MOD / "common/scripted_triggers/oumma_v06_struggle_param_triggers.txt").write_text(
        "\ufeff" + triggers(pp, set(report["used"])), encoding="utf-8")

    rep = ["# Rapport du pont des luttes (0.6.0)\n",
           f"\n## Objets rechargés : {len(report['objects'])}\n"] + [f"- {x}\n" for x in report["objects"]]
    rep += [f"\n## Tests laissés de côté : {len(report['skipped'])}\n"] + [f"- {x}\n" for x in report["skipped"]]
    rep += ["\n## Fichiers non repris en 0.6.0 (événements, on_actions, compétences, vizirat, postures)\n"]
    rep += [f"- {k} : {v} test(s)\n" for k, v in sorted(report["folders_skipped"].items())]
    rep += ["\n## Correspondance des effets : voir tri_des_effets.md\n"]
    (ROOT / "tools/gen/v06/bridge_report.md").write_text("".join(rep), encoding="utf-8")
    sort_table(pp, unsorted, vanilla, report)
    print(len(report["objects"]), "objets,", len(report["skipped"]), "tests laissés,",
          sum(report["folders_skipped"].values()), "tests dans des dossiers non repris")


if __name__ == "__main__":
    main()
