"""Petites retouches des fichiers 0.5.4 (gelés) pour brancher le contenu 0.6. Rejouable sans effet en double."""
import pathlib

MOD = pathlib.Path(__file__).resolve().parents[3] / "mod"

PATCHES = [
    # Règle « l'un ou l'autre » : appliquée juste après l'initialisation des fronts
    ("common/scripted_effects/oumma_effects.txt",
     "\toumma_init_fronts_effect = yes\n",
     "\toumma_init_fronts_effect = yes\n\toumma_v06_struggle_rule_effect = yes # 0.6 : règle l'un ou l'autre\n"),
    # Un front laissé à une lutte vanilla ne se réveille jamais
    ("common/scripted_effects/oumma_effects.txt",
     "\t\t\tNOT = { has_variable = oumma_awake }\n\t\t\tvar:oumma_banner_share >= oumma_front_wake_threshold\n",
     "\t\t\tNOT = { has_variable = oumma_awake }\n\t\t\tNOT = { has_variable = oumma_vanilla_struggle } # 0.6\n"
     "\t\t\tvar:oumma_banner_share >= oumma_front_wake_threshold\n"),
    # Guerre entre musulmans : partisans et détracteurs du calife
    ("common/scripted_effects/oumma_effects.txt",
     "\t\t\t$LOSER$ = { oumma_soc_war_region_effect = { TYPE = muslim_civil_war } }\n",
     "\t\t\t$LOSER$ = { oumma_soc_war_region_effect = { TYPE = muslim_civil_war } }\n"
     "\t\t\toumma_v06_alignment_war_effect = { WINNER = $WINNER$ LOSER = $LOSER$ } # 0.6\n"),
    # L'IA choisit son mouvement selon son alignement sur le calife
    ("common/scripted_effects/oumma_movement_effects.txt",
     "\t\t\tmodifier = { add = 10 has_trait = zealous }\n\t\t\tset_variable = { name = oumma_movement value = flag:legitimists }\n",
     "\t\t\tmodifier = { add = 10 has_trait = zealous }\n\t\t\tmodifier = { add = 40 has_trait = fp3_struggle_supporter } # 0.6\n"
     "\t\t\tset_variable = { name = oumma_movement value = flag:legitimists }\n"),
    ("common/scripted_effects/oumma_movement_effects.txt",
     "\t\t\tmodifier = { add = 10 has_trait = arrogant }\n\t\t\tset_variable = { name = oumma_movement value = flag:emirs }\n",
     "\t\t\tmodifier = { add = 10 has_trait = arrogant }\n\t\t\tmodifier = { add = 40 has_trait = fp3_struggle_detractor } # 0.6\n"
     "\t\t\tset_variable = { name = oumma_movement value = flag:emirs }\n"),
    # Règle « l'un ou l'autre » : textes mis à jour
    ("localization/french/oumma_l_french.yml",
     ' setting_oumma_struggles_kept_desc:0 "Les luttes du jeu restent actives à côté de la situation."\n',
     ' setting_oumma_struggles_kept_desc:0 "Les luttes ibérique et persane du jeu de base fonctionnent comme d\'habitude. Les fronts Ibérie et Iran de l\'Oumma restent endormis."\n'),
    ("localization/french/oumma_l_french.yml",
     ' setting_oumma_struggles_merged_desc:0 "Les deux luttes du jeu sont arrêtées : la situation de l\'Oumma les remplace."\n',
     ' setting_oumma_struggles_merged_desc:0 "Les deux luttes du jeu sont arrêtées : leurs effets, partisans du calife et fins passent sur les fronts de l\'Oumma, selon la phase de chaque front."\n'),
    ("localization/english/oumma_l_english.yml",
     ' setting_oumma_struggles_kept_desc:0 "The game\'s struggles stay active alongside the situation."\n',
     ' setting_oumma_struggles_kept_desc:0 "The base game Iberian and Persian struggles work as usual. The Ummah\'s Iberia and Iran fronts stay dormant."\n'),
    ("localization/english/oumma_l_english.yml",
     ' setting_oumma_struggles_merged_desc:0 "The two game struggles are stopped: the Ummah situation replaces them."\n',
     ' setting_oumma_struggles_merged_desc:0 "Both game struggles are stopped: their effects, caliph supporters and endings move to the Ummah fronts, according to each front\'s phase."\n'),
    # Quartiers (0.6.1) : les niveaux construits poussent la cible de chaque indicateur
    ("common/script_values/oumma_indicator_values.txt",
     "\tif = { limit = { has_variable = oumma_soc_impact_cohesion } add = var:oumma_soc_impact_cohesion }\n",
     "\tif = { limit = { has_variable = oumma_soc_impact_cohesion } add = var:oumma_soc_impact_cohesion }\n\tif = { limit = { has_variable = oumma_dist_cohesion } add = var:oumma_dist_cohesion } # 0.6.1 quartiers\n"),
    ("common/script_values/oumma_indicator_values.txt",
     "\tif = { limit = { has_variable = oumma_soc_impact_authority } add = var:oumma_soc_impact_authority }\n",
     "\tif = { limit = { has_variable = oumma_soc_impact_authority } add = var:oumma_soc_impact_authority }\n\tif = { limit = { has_variable = oumma_dist_authority } add = var:oumma_dist_authority } # 0.6.1 quartiers\n"),
    ("common/script_values/oumma_indicator_values.txt",
     "\tif = { limit = { has_variable = oumma_soc_impact_prosperity } add = var:oumma_soc_impact_prosperity }\n",
     "\tif = { limit = { has_variable = oumma_soc_impact_prosperity } add = var:oumma_soc_impact_prosperity }\n\tif = { limit = { has_variable = oumma_dist_prosperity } add = var:oumma_dist_prosperity } # 0.6.1 quartiers\n"),
    ("common/script_values/oumma_indicator_values.txt",
     "\tif = { limit = { has_variable = oumma_soc_impact_pressure } add = var:oumma_soc_impact_pressure }\n",
     "\tif = { limit = { has_variable = oumma_soc_impact_pressure } add = var:oumma_soc_impact_pressure }\n\tif = { limit = { has_variable = oumma_dist_pressure } subtract = var:oumma_dist_pressure } # 0.6.1 quartiers\n"),
    # Examens (0.6.2) : les diplômés penchent vers les Oulémas ou les Ghazis
    ("common/scripted_effects/oumma_movement_effects.txt",
     "\t\t\tmodifier = { add = 10 has_trait = lifestyle_scholar }\n\t\t\tset_variable = { name = oumma_movement value = flag:ulema }\n",
     "\t\t\tmodifier = { add = 10 has_trait = lifestyle_scholar }\n\t\t\tmodifier = { add = 30 oumma_v06_has_ijaza_trigger = yes } # 0.6.2\n"
     "\t\t\tset_variable = { name = oumma_movement value = flag:ulema }\n"),
    ("common/scripted_effects/oumma_movement_effects.txt",
     "\t\t\tmodifier = { add = 10 has_trait = wrathful }\n\t\t\tset_variable = { name = oumma_movement value = flag:ghazis }\n",
     "\t\t\tmodifier = { add = 10 has_trait = wrathful }\n\t\t\tmodifier = { add = 30 OR = { has_trait = oumma_faris has_trait = oumma_muallim } } # 0.6.2\n"
     "\t\t\tset_variable = { name = oumma_movement value = flag:ghazis }\n"),
    # Mécène de waqf (0.6.3) : au troisième waqf fondé
    ("common/decisions/oumma_decisions.txt",
     "\t\tchange_variable = { name = oumma_waqf_count add = 1 }\n\t\tadd_piety = 75\n",
     "\t\tchange_variable = { name = oumma_waqf_count add = 1 }\n\t\tadd_piety = 75\n"
     "\t\tif = { # 0.6.3\n\t\t\tlimit = { var:oumma_waqf_count >= 3 NOT = { has_trait = oumma_waqf_patron } }\n\t\t\tadd_trait = oumma_waqf_patron\n\t\t}\n"),
    # 0.6.5 : l'ijâza ouvre les charges de cadi et de mufti (aptitude)
    ("common/court_positions/types/oumma_court_positions.txt",
     "\t\tif = {\n\t\t\tlimit = { has_trait = just }\n",
     '\t\tif = {\n\t\t\tlimit = { has_trait = oumma_mujtahid }\n\t\t\tadd = { value = 30 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n\t\telse_if = {\n\t\t\tlimit = { has_trait = oumma_faqih }\n\t\t\tadd = { value = 20 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n\t\telse_if = {\n\t\t\tlimit = { has_trait = oumma_talib }\n\t\t\tadd = { value = 10 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n' + "\t\tif = {\n\t\t\tlimit = { has_trait = just }\n"),
    ("common/court_positions/types/oumma_court_positions.txt",
     "\t\tif = {\n\t\t\tlimit = { has_trait = zealous }\n",
     '\t\tif = {\n\t\t\tlimit = { has_trait = oumma_mujtahid }\n\t\t\tadd = { value = 30 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n\t\telse_if = {\n\t\t\tlimit = { has_trait = oumma_faqih }\n\t\t\tadd = { value = 20 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n\t\telse_if = {\n\t\t\tlimit = { has_trait = oumma_talib }\n\t\t\tadd = { value = 10 desc = oumma_v06_court_ijaza_bonus }\n\t\t}\n' + "\t\tif = {\n\t\t\tlimit = { has_trait = zealous }\n"),
    # 0.7.0 : la fatwa exige 40 d'approbation des oulémas et en coûte 10
    ("common/decisions/oumma_decisions.txt",
     "\t\t\temploys_court_position = oumma_mufti_court_position\n\t\t}\n\t}\n\tcost = { piety = oumma_fatwa_piety_cost }",
     "\t\t\temploys_court_position = oumma_mufti_court_position\n\t\t}\n\t\tcustom_tooltip = {\n\t\t\ttext = oumma_v07_fatwa_needs_ulema_tt\n\t\t\toumma_v07_ulema_approval >= 40\n\t\t}\n\t}\n\tcost = { piety = oumma_fatwa_piety_cost }"),
    ("common/decisions/oumma_decisions.txt",
     "\t\tcustom_tooltip = oumma_request_fatwa_decision_effect_tt\n",
     "\t\tcustom_tooltip = oumma_request_fatwa_decision_effect_tt\n\t\toumma_v07_change_ulema_effect = { VALUE = -10 } # 0.7.0\n"),
    # 0.7.0 : coût du choix d'école juridique lié à la phase du front
    ("common/decisions/oumma_decisions.txt",
     "\tis_valid = { piety >= 50 }\n\tcost = { piety = 50 }\n\teffect = {\n\t\tcustom_tooltip = oumma_choose_madhhab_decision_effect_tt",
     "\tis_valid = { piety >= oumma_v07_madhhab_cost }\n\tcost = { piety = oumma_v07_madhhab_cost }\n\teffect = {\n\t\tcustom_tooltip = oumma_choose_madhhab_decision_effect_tt"),
]

# 0.7.1 : membres des mouvements visibles, chef recalculé dès l'adhésion
_MV = ["legitimists", "emirs", "ghazis", "ulema", "protected"]
_T9, _T10 = "\t" * 9, "\t" * 10


def _members_gui(m):
    t, u, v = _T9, _T10, _T10 + "\t"
    member = f"ObjectsEqual( GetPlayer.MakeScope.Var('oumma_movement').GetFlagName, '{m}' )"
    lst = f"SituationSubRegion.MakeScope.GetList('oumma_mv_members_{m}')"
    sgui = ("GetScriptedGui('oumma_v07_refresh_members_sgui').Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
            ".AddScope( 'oumma_view', SituationSubRegion.MakeScope ).End )")
    return (f'{t}hbox = {{ # 0.7.1 membres\n'
            f'{u}layoutpolicy_horizontal = expanding\n{u}spacing = 8\n'
            f'{u}text_single = {{ text = "OUMMA_V07_YOU_ARE_MEMBER" default_format = "#positive" max_width = 300 visible = "[{member}]" }}\n'
            f'{u}text_single = {{ text = "OUMMA_V07_YOU_ARE_NOT_MEMBER" default_format = "#weak" max_width = 300 visible = "[Not( {member} )]" }}\n'
            f'{u}expand = {{}}\n'
            f'{u}button_standard = {{\n{v}size = {{ 150 30 }}\n{v}text = "OUMMA_V07_MEMBERS_BUTTON"\n{v}tooltip = "OUMMA_V07_MEMBERS_TT"\n'
            f'{v}onclick = "[{sgui}]"\n{v}onclick = "[GetVariableSystem.Toggle( \'oumma_members_{m}\' )]"\n{u}}}\n'
            f'{u}text_single = {{ text = "[GetDataModelSize( {lst} )]" using = Font_Type_Flavor fontsize = 19 default_format = "#high" }}\n'
            f'{t}}}\n'
            f'{t}vbox = {{\n{u}visible = "[GetVariableSystem.Exists( \'oumma_members_{m}\' )]"\n'
            f'{u}layoutpolicy_horizontal = expanding\n{u}margin = {{ 8 6 }}\n{u}background = {{ using = Background_Area }}\n'
            f'{u}text_single = {{ text = "OUMMA_V07_NO_MEMBERS" visible = "[IsDataModelEmpty( {lst} )]" }}\n'
            f'{u}fixedgridbox = {{\n{v}layoutpolicy_horizontal = expanding\n{v}addcolumn = 66\n{v}addrow = 70\n'
            f'{v}setitemsizefromcell = yes\n{v}datamodel_wrap = 7\n{v}maxhorizontalslots = 7\n{v}flipdirection = yes\n'
            f'{v}layoutanchor = topleft\n{v}datamodel = "[{lst}]"\n'
            f'{v}item = {{ widget = {{ size = {{ 64 64 }} portrait_head_tiny = {{ parentanchor = center datacontext = "[Scope.Char]" }} }} }}\n'
            f'{u}}}\n{t}}}\n')


for _m in _MV:
    _a = (f"""portrait_head_tiny = {{ parentanchor = center datacontext = "[SituationSubRegion.MakeScope.Var('oumma_soc_delegate_{_m}_3').Char]" }} }}\n"""
          + _T9 + "}\n")
    PATCHES.append(("gui/window_oumma.gui", _a, _a + _members_gui(_m)))
    _j = f"set_variable = {{ name = oumma_movement value = flag:{_m} }}\n"
    PATCHES.append(("events/oumma_movement_events.txt", _j, _j + "\t\toumma_v07_mv_refresh_player_effect = yes # 0.7.1\n"))
PATCHES.append(("events/oumma_movement_events.txt", "\t\tremove_variable = oumma_movement\n",
                "\t\tremove_variable = oumma_movement\n\t\toumma_v07_mv_refresh_player_effect = yes # 0.7.1\n"))
PATCHES.append(("common/scripted_effects/oumma_movement_effects.txt",
                "\tset_variable = { name = oumma_mv_total value = oumma_mv_power_total }\n",
                "\tset_variable = { name = oumma_mv_total value = oumma_mv_power_total }\n\toumma_v07_mv_refresh_effect = yes # 0.7.1 : listes des membres\n"))

# 0.7.2 : la valeur du cadi se calcule sur le personnage, pas sur le comté (erreur de portée vue dans error.log)
PATCHES.append(("events/oumma_mechanics_events.txt",
                "\t\t\t\tcapital_county = { change_county_control = oumma_cadi_yearly_authority }\n",
                "\t\t\t\tsave_scope_value_as = { name = oumma_cadi_auth value = oumma_cadi_yearly_authority }\n"
                "\t\t\t\tcapital_county = { change_county_control = scope:oumma_cadi_auth }\n"))

# 0.8.0 : l'arbitrage et la caravane du hajj deviennent des activités (tools/gen/v08/gen_v08.py)
for _so, _act in (("87", "Conseil de réconciliation"), ("50", "Caravane du hajj")):
    PATCHES.append(("common/decisions/oumma_decisions.txt",
                    "\tsort_order = %s\n\tai_check_interval = 60\n\tcooldown = { years = 5 }\n\n\tis_shown = {\n" % _so,
                    "\tsort_order = %s\n\tai_check_interval = 60\n\tcooldown = { years = 5 }\n\n\tis_shown = {\n"
                    "\t\talways = no # 0.8.0 : remplacée par l'activité %s\n" % (_so, _act)))


def main():
    for rel, old, new in PATCHES:
        p = MOD / rel
        raw = p.read_bytes().decode("utf-8-sig")
        crlf = "\r\n" in raw
        s = raw.replace("\r\n", "\n")
        if new in s:
            continue
        assert s.count(old) == 1, f"{rel} : motif introuvable ou multiple : {old[:60]!r}"
        s = s.replace(old, new)
        if crlf:  # garder les fins de ligne du fichier
            s = s.replace("\n", "\r\n")
        p.write_bytes(("\ufeff" + s).encode("utf-8"))
        print("retouché :", rel)


if __name__ == "__main__":
    main()
