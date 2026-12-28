"""Contrôles statiques du mod (sans le jeu).

    python3 tools/check/check_mod.py [--engine-docs DOSSIER]

1. Accolades équilibrées, BOM UTF-8 sur les .txt et .yml.
2. Chaque clé de script inconnue (ni moteur, ni jeu de base, ni définie par le mod) est signalée.
3. Événements, effets, conditions, valeurs et modificateurs appelés : tous définis.
4. Textes : chaque clé attendue existe en français et en anglais.
Sortie non nulle si une erreur est trouvée.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOD = os.path.join(ROOT, "mod")
BASE = os.environ.get("CHECK_GAME", os.path.join(ROOT, "base", "game"))

errors, warnings = [], []


def read(p):
    with open(p, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def strip_comments(t):
    out = []
    for line in t.split("\n"):
        q = False
        res = ""
        for ch in line:
            if ch == '"':
                q = not q
            if ch == "#" and not q:
                break
            res += ch
        out.append(res)
    return "\n".join(out)


def engine_names(doc_dir):
    names = set()
    if not doc_dir:
        return names
    for f in ["effects", "triggers", "event_targets", "modifiers", "on_actions"]:
        p = os.path.join(doc_dir, f + ".json")
        if os.path.exists(p):
            for e in json.load(open(p)):
                names.add(e["name"])
    return names


def toplevel_names(files):
    names = set()
    for p in files:
        t = strip_comments(read(p))
        depth = 0
        for m in re.finditer(r"[{}]|^\s*([@\w\.:-]+)\s*=", t, re.M):
            s = m.group(0)
            if s == "{":
                depth += 1
            elif s == "}":
                depth -= 1
            elif depth == 0 and m.group(1) and not m.group(1).startswith("@"):
                names.add(m.group(1))
    return names


def main():
    doc = None
    if "--engine-docs" in sys.argv:
        doc = sys.argv[sys.argv.index("--engine-docs") + 1]
    else:
        c = glob.glob(os.path.expanduser("~/.claude/plugins/synced/*/ck3-vanilla-dev-skills/references/engine-docs-1.21.0"))
        doc = c[0] if c else None
    eng = engine_names(doc)
    if not eng:
        warnings.append("documentation du moteur absente : contrôle des clés limité")

    txt = sorted(glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True))
    yml = sorted(glob.glob(os.path.join(MOD, "localization", "**", "*.yml"), recursive=True))

    # 1. accolades et BOM
    for p in txt + yml:
        raw = open(p, "rb").read()
        if not raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"BOM manquant : {os.path.relpath(p, ROOT)}")
    # Les textures vanilla du dépôt sont des fiches JSON : une copie ne donne pas d'image (E-110).
    for p in glob.glob(os.path.join(MOD, "gfx", "**", "*.dds"), recursive=True):
        with open(p, "rb") as fh:
            if fh.read(4) != b"DDS ":
                errors.append(f"texture sans image : {os.path.relpath(p, ROOT)}")
    for p in txt:
        t = strip_comments(read(p))
        d = 0
        for i, ch in enumerate(t):
            if ch == "{":
                d += 1
            elif ch == "}":
                d -= 1
                if d < 0:
                    errors.append(f"accolade fermante en trop : {os.path.relpath(p, ROOT)} ligne {t[:i].count(chr(10)) + 1}")
                    break
        if d > 0:
            errors.append(f"accolade non fermée : {os.path.relpath(p, ROOT)} ({d})")
        # Erreurs vues en jeu (error.log du 2026-12-16)
        for ln, line in enumerate(t.split("\n"), 1):
            mm = re.search(r"= \{\s*([A-Z][A-Z_0-9]*) = \{", line)
            if mm and mm.group(1) not in ("AND", "OR", "NOT", "NOR", "NAND"):
                errors.append(f"argument de macro avec accolades (illisible par le moteur) : {os.path.relpath(p, ROOT)} ligne {ln}")
            if re.match(r"\s*location = ", line) and re.match(r"\s*employer = ", t.split("\n")[ln] if ln < len(t.split("\n")) else ""):
                errors.append(f"create_character : location et employer ensemble sont refusés : {os.path.relpath(p, ROOT)} ligne {ln}")
            m = re.search(r"buy_cost = \{ gold = ([A-Za-z_]\w*)", line)
            consts = set(re.findall(r"^(\w+) = -?[\d.]+\s*$", read(os.path.join(MOD, "common", "script_values", "oumma_values.txt")), re.M))
            if m and "men_at_arms_types" in p and m.group(1) not in consts:
                errors.append(f"buy_cost doit être une constante, vérifier {m.group(1)} : {os.path.relpath(p, ROOT)} ligne {ln}")

    # 2. définitions
    def files(folder, root=MOD):
        return glob.glob(os.path.join(root, folder, "**", "*.txt"), recursive=True)

    vanilla_defs = set()
    for folder in ["common/scripted_triggers", "common/scripted_effects", "common/script_values", "common/modifiers",
                   "common/opinion_modifiers", "common/traits", "common/court_positions/types",
                   "common/scripted_modifiers", "common/buildings", "common/districts"]:
        vanilla_defs |= toplevel_names(files(folder, BASE))
    government_files = files("common/governments")
    vanilla_government_files = files("common/governments", BASE)
    government_defs = toplevel_names(government_files)
    vanilla_government_defs = toplevel_names(vanilla_government_files)
    vanilla_defs |= vanilla_government_defs
    law_files = files("common/laws")
    appointment_files = files("common/succession_appointment")
    law_defs = toplevel_names(law_files)
    vanilla_law_defs = toplevel_names(files("common/laws", BASE))
    mod_defs = government_defs | law_defs | toplevel_names(appointment_files)
    for folder in ["common/house_aspirations", "common/scripted_modifiers", "common/diarchies", "common/nicknames", "common/scripted_character_templates", "common/character_memory_types", "common/scripted_triggers", "common/scripted_effects", "common/script_values", "common/modifiers",
                   "common/decisions", "common/situation", "common/game_rules", "common/court_positions",
                   "common/men_at_arms_types", "common/on_action", "common/coat_of_arms", "common/title_types", "common/flavorization", "common/council_positions", "common/council_tasks", "common/decision_group_types", "map_data", "common/scripted_guis",
                   "common/buildings", "common/districts", "common/traits",
                   "common/lifestyles", "common/focuses", "common/lifestyle_perks", "common/secret_types",
                   "common/opinion_modifiers", "common/casus_belli_types", "common/schemes",
                   "common/character_interactions", "common/scripted_relations", "common/great_projects/types"]:
        mod_defs |= toplevel_names(files(folder))
    for p in files("common/lifestyle_perks"):
        mod_defs |= set(re.findall(r"tree = (\w+)", read(p)))
    # 0.8.0 : activités (types, intentions, règles d'invitation, actions ; phases et options imbriquées)
    mod_defs |= toplevel_names(files("common/activities"))
    for p in files("common/activities/activity_types"):
        mod_defs |= set(re.findall(r"^\t+(oumma_\w+) = \{", strip_comments(read(p)), re.M))
    # drapeaux de personnage posés par le mod
    for p in files("common") + files("events"):
        mod_defs |= set(re.findall(r"add_character_flag = (?:\{ flag = )?(\w+)", read(p)))

    # Les options d'envoi introduisent des scopes booléens et des clés affichées.
    interaction_option_loc = set()
    for p in files("common/character_interactions"):
        content = strip_comments(read(p))
        mod_defs |= set(re.findall(r"^\t\tflag\s*=\s*(oumma_\w+)", content, re.M))
        interaction_option_loc |= set(re.findall(r"^\t\tlocalization\s*=\s*(oumma_\w+)", content, re.M))
    mod_defs |= interaction_option_loc

    # événements définis
    ev_defs = set()
    for p in glob.glob(os.path.join(MOD, "events", "*.txt")) + glob.glob(os.path.join(BASE, "events", "**", "*.txt"), recursive=True):
        ev_defs |= set(re.findall(r"^([\w]+\.\d+)\s*=", strip_comments(read(p)), re.M))

    structural = set("""
        if else else_if limit trigger effect immediate after option name desc title value add subtract multiply divide min max
        round floor ceiling modifier factor base ai_chance ai_will_do ai_potential is_shown is_valid is_valid_showing_failures_only
        cost cooldown picture reference decision_group_type sort_order ai_check_interval ai_check_interval_by_tier barony county duchy
        kingdom empire hegemony type theme left_portrait right_portrait character animation hidden scope namespace AND OR NOT NOR NAND
        trigger_if trigger_else trigger_else_if custom_tooltip custom_description text show_as_tooltip hidden_effect first_valid
        triggered_desc random_valid years days months weeks count percent list id on_action events on_actions random_events delay
        chance chance_to_happen chance_of_no_event weight_multiplier icon categories default gui_tags window gui_window_name illustration
        situation_group_type religion map_mode is_unique keep_full_history start_phase sub_regions map_color geographical_regions
        participant_groups is_character_valid auto_add_rulers auto_add_landless_rulers require_realm_in_sub_region on_start on_end
        on_yearly on_monthly phases parameters max_duration max_duration_next_phase future_phases takeover_type takeover_points
        catalysts modifier_sets character_modifier county_modifier all situation_decisions duchies regions location employer age
        gender_female_chance faith culture learning random_traits_list save_scope_as target opinion modifier operation key phase ai_accept ai_frequency ai_maybe ai_recipients ai_targets auto_accept common_interaction greeting localization multiplier notification_text object on_accept on_decline opinion_modifier opinion_target saved_scopes send_option send_options_exclusive subject who add_claim_on_loss allow_hostages allowed_against_character allowed_for_character attacker_allies_inherit attacker_wargoal_percentage cb_name change defender_allies_inherit group ignore_effect interface_priority monthly_learning_lifestyle_xp_gain_mult on_declaration on_defeat on_defeat_desc on_invalidated_desc on_primary_attacker_death on_primary_defender_death on_victory on_victory_desc on_white_peace on_white_peace_desc random_traits region should_invalidate spread_to_descendants take_baronies target_titles transfer_behavior valid_to_start war_name war_name_base
        sort_order max_available_positions minimum_rank skill court_position_asset background aptitude_level_breakpoints aptitude
        valid_position is_shown_character valid_character revoke_cost prestige gold piety salary received_salary base_employer_modifier
        scaling_employer_modifiers terrible poor average good excellent on_court_position_received on_court_position_revoked
        on_court_position_invalidated on_court_position_vacated ai_position_score ai_candidate_score damage toughness pursuit screen
        control_value terrain_bonus counters winter_bonus can_recruit should_show_when_unavailable buy_cost low_maintenance_cost
        high_maintenance_cost provision_cost stack ai_quality normal_winter harsh_winter archers skirmishers selection_tooltip
        order_by position check_range_bounds save_temporary_scope_as limit_to kingdoms left_icon
        primary_building district_track can_be_replaced buildings can_construct_potential can_construct
        can_construct_showing_failures_only show_disabled unlocked_by construction_time cost_gold type_icon next_building
        district_level_requirement province_modifier ai_value LEVEL minimum_age shown_in_ruler_designer variable
        integer_range lifestyle tree parent is_highlighted xp_per_level base_xp_gain auto_selection_weight
        character_modifier_desc adj government_base
        ai_province_filter ai_will_select_province ambience auto_complete camera can_be_activity_guest
        can_start_showing_failures_only defaults entries environment guest guest_intents guest_invite_rules guest_join_chance
        header_background host_intents intents is_location_valid is_predefined map_entity max_guest_arrival_delay_time
        max_guests max_province_icons on_complete on_host_death on_invalidated on_phase_active options province_description
        province_filter province_filter_target pulse_actions rules scripted_animation tags texture travel_host
        ui_predicted_cost wait_time_before_start weight window_characters decaying
    """.split())
    # Noms engendrés par le moteur pour les définitions du mod (comme add_wanderer_lifestyle_perk_points, has_relation_friend)
    generated = set()
    for ls in toplevel_names(files("common/lifestyles")):
        generated |= {f"add_{ls}_perk_points", f"add_{ls}_xp"}
    for rel in toplevel_names(files("common/scripted_relations")):
        generated |= {f"has_relation_{rel}", f"set_relation_{rel}", f"remove_relation_{rel}"}
    known = eng | vanilla_defs | mod_defs | structural | generated
    # Paramètres de macros, phases, groupes, catalyseurs, terrains, rangs, déclarés localement
    ignore_re = re.compile(r"^([A-Z][A-Z0-9_]*$|oumma_|tier_|flag:|scope:|var:|global_var:|title:|religion:|faith:|culture:|character:|situation:|situation_sub_region:|struggle:|\$|\d)")
    assignment = re.compile(r"([\w\.:\$@-]+)\s*(\?=|<=|>=|=|<|>)")
    government_fields = {
        m.group(1) for p in vanilla_government_files
        for m in assignment.finditer(strip_comments(read(p)))
    }
    define_groups = toplevel_names(files("common/defines", BASE))
    schema_fields = {os.path.normcase(p): government_fields for p in government_files}
    schema_fields.update({os.path.normcase(p): define_groups for p in files("common/defines")})
    for folder, mod_files in [
        ("common/laws", law_files),
        ("common/succession_appointment", appointment_files),
        ("common/great_projects/types", files("common/great_projects/types")),
    ]:
        fields = {
            m.group(1) for p in files(folder, BASE)
            for m in assignment.finditer(strip_comments(read(p)))
        }
        schema_fields.update({os.path.normcase(p): fields for p in mod_files})
    unknown = {}
    for p in txt:
        if os.path.relpath(p, MOD).split(os.sep)[0] in {"data_binding", "gui"}:
            continue  # déclarations Jomini de l'interface, hors des clés de gameplay
        if "/localization/" in p or "zz_oumma_v06_bridge" in p or p.endswith(("game_rules/00_game_rules.txt", "00_grant_titles_interaction.txt", "00_council_positions.txt")) or "oumma_v06_bridge_on_actions" in p:
            continue  # copies d'objets vanilla : leurs clés sont celles du jeu
        t = re.sub(r'"[^"\n]*"', '""', strip_comments(read(p)))
        file_fields = schema_fields.get(os.path.normcase(p), ())
        for m in assignment.finditer(t):
            k = m.group(1)
            if ignore_re.match(k) or k in known or k in file_fields:
                continue
            head = k.split(".")[0]
            if head in known or ignore_re.match(head):
                continue
            unknown.setdefault(k, set()).add(os.path.relpath(p, ROOT))
    terrain = set("plains desert drylands hills mountains desert_mountains wetlands steppe CATALYST COUNTY COURT_POSITION_TYPE FRONT IND LOSER WINNER PHASE SUB_REGION VALUE".split())
    for k, ps in sorted(unknown.items()):
        if k in terrain:
            continue
        warnings.append(f"clé inconnue à vérifier : {k} ({', '.join(sorted(ps))})")

    # Les liaisons GUI peuvent référencer un texte par nom dynamique.
    loc = {}
    for lang in ["english", "french"]:
        keys = set()
        for p in glob.glob(os.path.join(MOD, "localization", lang, "**", "*.yml"), recursive=True):
            t = read(p)
            if not t.lstrip().startswith(f"l_{lang}:"):
                errors.append(f"en-tête de langue incorrect : {os.path.relpath(p, ROOT)}")
            keys |= set(re.findall(r"^\s+([\w\.\-]+):\d*\s", t, re.M))
        loc[lang] = keys
    localized_names = loc["english"] & loc["french"]

    # 3. références
    all_mod = "\n".join(strip_comments(read(p)) for p in txt)
    gui_sources = "\n".join(read(p) for p in glob.glob(os.path.join(MOD, "gui", "**", "*.gui"), recursive=True))
    mod_defs |= set(re.findall(r'^\s*(?:name|widgetid)\s*=\s*"(oumma_\w+)"', gui_sources, re.M))
    mod_defs |= set(re.findall(r"\b(?:GetVariableSystem|VariableSystem)\.(?:Set|SetOrToggle|Toggle)\(\s*'(oumma_\w+)'", gui_sources))
    mod_defs |= set(re.findall(r"save_(?:temporary_)?scope_as\s*=\s*(\w+)", all_mod))
    mod_defs |= set(re.findall(r"add_to_(?:temporary_)?list\s*=\s*(\w+)", all_mod))
    # L06 : options de toutes les règles du mod, listes de variables, portées sauvegardées par paramètre de macro
    # (SAVE = …) ou par scripted_gui (saved_scopes = { … })
    rule_files = [f for f in files("common/game_rules") if not f.endswith("00_game_rules.txt")]
    for f in rule_files:
        mod_defs |= set(re.findall(r"^\t(oumma_\w+) = \{", read(f), re.M))
    mod_defs |= set(re.findall(r"\b(?:SAVE|LIST)\s*=\s*(oumma_\w+)", all_mod))
    mod_defs |= set(re.findall(r"^namespace\s*=\s*(\w+)", all_mod, re.M))
    # Alias des concepts de jeu (alias = { … }) : définis là où ils sont listés
    for grp in re.findall(r"^\talias\s*=\s*\{([^}]*)\}", all_mod, re.M):
        mod_defs |= set(grp.split())
    for grp in re.findall(r"saved_scopes\s*=\s*\{([^}]*)\}", all_mod):
        mod_defs |= set(grp.split())
    # Variables dont le nom passe par KEY, entier ou composé (KEY = oumma_l01_$KIND$_revision)
    for key in set(re.findall(r"\bKEY\s*=\s*(oumma_[\w$]+)", all_mod)):
        pat = re.sub(r"\\\$\w+\\\$", r"\\w+", re.escape(key))
        mod_defs |= set(re.findall(r"\b" + pat + r"\b", all_mod))
    # Textes passés par paramètre (TITLE = clé de toast) : définis par la localisation, contrôlés en 4.
    title_params = set(re.findall(r"\bTITLE\s*=\s*(oumma_\w+)", all_mod))
    mod_defs |= title_params
    for ev in set(re.findall(r"trigger_event\s*=\s*(?:\{\s*id\s*=\s*)?([\w]+\.\d+)", all_mod)) | set(re.findall(r"^\s+(oumma_\w+\.\d+)\s*(?:#.*)?$", all_mod, re.M)):
        if ev not in ev_defs:
            errors.append(f"événement appelé mais non défini : {ev}")
    # Noms composés par paramètre (oumma_l03_mv_service_$CATALYST$_effect) : au moins une définition doit correspondre
    # (les variables composées, oumma_l05_otr_$K$, n'ont pas de définition et ne sont pas contrôlées ici)
    for comp in set(re.findall(r"\b(oumma_\w*?\$[\w$]+_(?:effect|trigger|modifier|value))\b", all_mod)):
        pat = re.compile("^" + re.sub(r"\\\$\w+\\\$", r"\\w+", re.escape(comp)) + "$")
        if not any(pat.match(d) for d in mod_defs):
            errors.append(f"nom composé sans définition correspondante : {comp}")
    for ref in set(re.findall(r"\b(oumma_[a-z0-9_]+)\b(?!\$)", all_mod)):
        if ref in mod_defs or ref in localized_names or ref.startswith(("oumma_phase_", "oumma_front_", "oumma_group_", "oumma_set_", "oumma_param_",
                                              "oumma_region_", "oumma_catalyst_", "oumma_rule_", "oumma_chronicle_")):
            continue
        # variables et listes
        if re.search(r"(name\s*=\s*|variable\s*=\s*|has_variable_list\s*=\s*|var:|global_var:|has_variable\s*=\s*|has_global_variable\s*=\s*|remove_variable\s*=\s*|remove_global_variable\s*=\s*)" + ref + r"\b", all_mod):
            continue
        if ref in ("oumma_situation", "oumma_debug"):
            continue
        if re.search(r"(text|tooltip|custom_tooltip|key|desc|name|title)\s*=\s*" + ref, all_mod):
            continue
        errors.append(f"identifiant oumma_ utilisé mais non défini : {ref}")

    # 4. textes
    needed = set(interaction_option_loc)
    # Les copies d'objets vanilla (pont des luttes, zz_oumma_v06_bridge) gardent les textes du jeu
    defs_by_folder = lambda folder: toplevel_names([f for f in files(folder) if "zz_oumma_v06_bridge" not in f and not f.endswith("00_game_rules.txt")])
    decisions = defs_by_folder("common/decisions")
    overrides = decisions & toplevel_names(files("common/decisions", BASE))
    for d in decisions - overrides:
        needed |= {d, d + "_desc", d + "_tooltip", d + "_confirm"}
    # Une décision surchargée peut conserver ses textes Vanilla, dont son infobulle explicite.
    inherited = {d + suffix for d in overrides for suffix in ("", "_desc", "_confirm")}
    for p in files("common/decisions"):
        if "zz_oumma_v06_bridge" not in p and toplevel_names([p]) & overrides:
            inherited |= set(re.findall(r"^\s*selection_tooltip\s*=\s*([\w.\-]+)[ \t]*$",
                                        strip_comments(read(p)), re.M))
    for g in government_defs - vanilla_government_defs:
        needed |= {g, g + "_desc"}
    for law in law_defs - vanilla_law_defs:
        needed |= {law, law + "_desc"}
    for m in defs_by_folder("common/modifiers"):
        needed |= {m}
    for c in defs_by_folder("common/situation/catalysts"):
        needed |= {c, c + "_desc"}
    for r in defs_by_folder("common/game_rules"):
        needed.add("rule_" + r)
    for f in rule_files:
        for s in re.findall(r"^\t(oumma_\w+) = \{", read(f), re.M):
            needed |= {"setting_" + s, "setting_" + s + "_desc"}
    for ci in defs_by_folder("common/character_interactions") - toplevel_names(files("common/character_interactions", BASE)):
        needed |= {ci}
    needed |= title_params
    for cp in defs_by_folder("common/court_positions/types"):
        needed |= {cp, cp + "_desc"}
    for maa in defs_by_folder("common/men_at_arms_types"):
        needed |= {maa, maa + "_flavor"}
    for g in defs_by_folder("common/decision_group_types"):
        needed.add("decision_group_type_" + g)
    sit = read(os.path.join(MOD, "common/situation/situations/oumma_situation.txt"))
    needed |= {"situation_type_oumma_situation", "situation_type_oumma_situation_desc", "situation_oumma_situation", "situation_oumma_situation_desc"}
    for s in re.findall(r"^\t\t(oumma_front_\w+) = \{", sit, re.M):
        needed |= {"oumma_situation_sub_region_" + s, "oumma_situation_sub_region_" + s + "_desc"}
    groups = re.findall(r"^\t\t(oumma_group_\w+) = \{", sit, re.M)
    for g in groups:
        needed |= {"oumma_situation_participant_group_" + g, "oumma_situation_participant_group_" + g + "_desc", "oumma_situation_" + g}
    for ph in re.findall(r"^\t\t(oumma_phase_\w+) = \{", sit, re.M):
        needed |= {ph, ph + "_desc", "oumma_situation_" + ph + "_situation_phase", "situation_parameter_oumma_param_" + ph.replace("oumma_phase_", "")}
    for st in set(re.findall(r"^\t\t\t\t(oumma_set_\w+) = \{", sit, re.M)):
        needed |= {st}
    for k in set(re.findall(r"key = (oumma_chronicle_\w+)", all_mod)):
        needed |= {k}
    for k in set(re.findall(r"(?:text|custom_tooltip) = (oumma_[\w\.]+)", all_mod)):
        needed.add(k)
    for p in glob.glob(os.path.join(MOD, "events", "*.txt")):
        t = strip_comments(read(p))
        needed |= set(re.findall(r"(?:title|desc|name) = (oumma_\w+\.[\w\.]+)", t))
    needed = {n for n in needed if not n.startswith("oumma_mamluk_market") or n in needed}
    for lang in ["english", "french"]:
        native_missing = inherited - loc[lang]
        if native_missing:
            for p in glob.iglob(os.path.join(BASE, "localization", lang, "**", "*.yml"), recursive=True):
                native_missing -= set(re.findall(r"^\s+([\w\.\-]+):\d*\s", read(p), re.M))
                if not native_missing:
                    break
        miss = sorted((needed - loc[lang]) | native_missing)
        for n in miss:
            errors.append(f"texte manquant ({lang}) : {n}")
    extra = loc["english"] ^ loc["french"]
    for n in sorted(extra):
        warnings.append(f"clé présente dans une seule langue : {n}")

    for w in warnings:
        print("AVERTISSEMENT", w)
    for e in errors:
        print("ERREUR", e)
    print(f"\n{len(errors)} erreur(s), {len(warnings)} avertissement(s)")
    with open(os.path.join(ROOT, "tools", "check", "needed_loc_keys.txt"), "w") as f:
        f.write("\n".join(sorted(needed)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
