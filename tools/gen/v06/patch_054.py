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


def _members_gui_071(m):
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


def _members_gui(m):
    """0.8.5 : bouton qui ouvre la fenêtre des membres (façon cycle dynastique) ; plus de liste en ligne."""
    old = _members_gui_071(m)
    head = old[:old.index(f'{_T9}vbox = {{\n{_T10}visible = "[GetVariableSystem.Exists(')]
    return head.replace(f"[GetVariableSystem.Toggle( 'oumma_members_{m}' )]", f"[GetVariableSystem.Set( 'oumma_members', '{m}' )]")


def _members_gui_icon(m):
    """0.8.5b : bouton rond à icône de personnages avec le nombre, comme le cycle dynastique."""
    t, u, v = _T9, _T10, _T10 + "\t"
    btn = _members_gui(m)
    i = btn.index(f"{u}button_standard = {{")
    j = btn.index("\n", btn.index(f"{u}text_single = {{ text = \"[GetDataModelSize(", i)) + 1
    lst = f"SituationSubRegion.MakeScope.GetList('oumma_mv_members_{m}')"
    sgui = ("GetScriptedGui('oumma_v07_refresh_members_sgui').Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
            ".AddScope( 'oumma_view', SituationSubRegion.MakeScope ).End )")
    rnd = (f'{u}button_round = {{\n{v}size = {{ 48 48 }}\n{v}tooltip = "OUMMA_V07_MEMBERS_TT"\n'
           f'{v}onclick = "[{sgui}]"\n{v}onclick = "[GetVariableSystem.Set( \'oumma_members\', \'{m}\' )]"\n'
           f'{v}icon_round_button_base = {{}}\n'
           f'{v}icon_flat_standard_gold = {{ size = {{ 46 46 }} position = {{ 1 0 }} parentanchor = center widgetanchor = center alwaystransparent = yes texture = "gfx/interface/icons/flat_icons/three_people.dds" }}\n'
           f'{v}text_single = {{ position = {{ 0 2 }} parentanchor = bottom|hcenter default_format = "#glow_color:{{0.1,0.1,0.1,1.0}}" text = "[GetDataModelSize( {lst} )|V]" background = {{ margin = {{ 6 4 }} margin_top = -2 using = Background_Area_Dark }} }}\n'
           f'{u}}}\n')
    return btn[:i] + rnd + btn[j:]


MIGRATIONS = [("gui/window_oumma.gui", _members_gui_071(_m), _members_gui_icon(_m)) for _m in _MV]
MIGRATIONS += [("gui/window_oumma.gui", _members_gui(_m), _members_gui_icon(_m)) for _m in _MV]



def _orphan_count(m):
    lst = f"SituationSubRegion.MakeScope.GetList('oumma_mv_members_{m}')"
    line = f'{_T10}text_single = {{ text = "[GetDataModelSize( {lst} )]" using = Font_Type_Flavor fontsize = 19 default_format = "#high" }}\n'
    return f"{_T10}}}\n{_T9}}}\n" + line + f"{_T9}}}\n"


MIGRATIONS += [("gui/window_oumma.gui", _orphan_count(_m), f"{_T10}}}\n{_T9}}}\n") for _m in _MV]


def _members_row():
    return '''
						item = {
							widget = {
								size = { 640 94 }
								datacontext = "[Scope.Char]"
								hbox = {
									spacing = 6
									vbox = {
										layoutpolicy_vertical = expanding
										margin_top = 4
										portrait_head_small = {}
										expand = {}
									}
									vbox = {
										layoutpolicy_horizontal = expanding
										layoutpolicy_vertical = expanding
										margin_top = 5
										hbox = {
											layoutpolicy_horizontal = expanding
											margin = { 5 3 }
											background = { using = Background_Area_Dark }
											text_single = {
												using = Font_Size_Medium
												align = nobaseline
												text = "[Character.GetUINameNoTooltip|U]"
												fontsize_min = 14
												max_width = 300
											}
											expand = {}
											text_single = {
												align = nobaseline
												margin_right = 8
												text = "[Character.GetOpinionOf( GetPlayer )|=]"
												tooltip = "[Character.GetOpinionBreakdownText( GetPlayer )]"
												visible = "[Not( Character.IsPlayer )]"
											}
											hbox_skills_grid_character_model = {}
										}
										hbox = {
											layoutpolicy_horizontal = expanding
											layoutpolicy_vertical = expanding
											widget = {
												size = { 45 40 }
												coa_house_small = { datacontext = "[Character.GetHouse]" parentanchor = center scale = 0.7 }
											}
											text_multi = {
												max_width = 260
												autoresize = yes
												default_format = "#weak"
												text = "[Character.GetRelationToString( GetPlayer )]"
												visible = "[Character.HasRelationTo( GetPlayer )]"
											}
											expand = {}
											text_single = {
												align = nobaseline
												margin_right = 10
												text = "OUMMA_V08_MEMBER_POWER"
												tooltip = "[Character.MakeScope.GetScriptValueDesc( 'oumma_v08_mv_power' )]"
											}
											button_round = {
												size = { 36 36 }
												tooltip = "DYNASTIC_CYCLE_WINDOW_PARTICIPANT_INTERACTIONS_BUTTON_TOOLTIP"
												onclick = "[DefaultOnCharacterClick( Character.GetID )]"
												button_icon = { alwaystransparent = yes parentanchor = center size = { 26 26 } texture = "gfx/interface/icons/flat_icons/character_interactions.dds" }
											}
										}
									}
								}
							}
						}'''


def _top_portrait(var, leader):
    lbl = '\n\t\t\t\t\ttext_single = { text = "OUMMA_V08_MOVEMENT_LEADER" parentanchor = bottom|hcenter position = { 0 -34 } default_format = "#high" }' if leader else ""
    return f'''
				widget = {{
					size = {{ 150 150 }}
					visible = "[SituationSubRegion.MakeScope.Var('{var}').IsSet]"
					datacontext = "[SituationSubRegion.MakeScope.Var('{var}').Char]"
					portrait_button = {{
						size = {{ 150 150 }}
						using = portrait_base
						portrait_texture = "[Character.GetPortrait('environment_torso', 'camera_torso', 'idle', PdxGetWidgetScreenSize(PdxGuiWidget.Self))]"
						mask = "gfx/portraits/portrait_mask_torso.dds"
						effectname = "NoHighlight"
					}}{lbl}
					text_single = {{ parentanchor = bottom|hcenter position = {{ 0 -6 }} text = "OUMMA_V08_TOP_POWER" background = {{ using = Background_Area_Dark margin = {{ 6 0 }} }} }}
				}}'''


def _members_window():
    parts = []
    for m in _MV:
        lst = f"SituationSubRegion.MakeScope.GetList('oumma_mv_members_{m}')"
        tops = _top_portrait(f"oumma_leader_{m}", True) + _top_portrait(f"oumma_top2_{m}", False) + _top_portrait(f"oumma_top3_{m}", False)
        parts.append(f'''
		vbox = {{
			visible = "[GetVariableSystem.HasValue( 'oumma_members', '{m}' )]"
			layoutpolicy_horizontal = expanding
			layoutpolicy_vertical = expanding
			header_pattern = {{
				layoutpolicy_horizontal = expanding
				blockoverride "header_text" {{ text = "OUMMA_UI_NAME_{m}" }}
				blockoverride "button_close" {{ onclick = "[GetVariableSystem.Clear( 'oumma_members' )]" }}
			}}
			hbox = {{
				layoutpolicy_horizontal = expanding
				spacing = 20{tops}
			}}
			hbox = {{
				layoutpolicy_horizontal = expanding
				margin = {{ 15 5 }}
				text_single = {{ text = "OUMMA_V08_MEMBERS_SORT" }}
				expand = {{}}
			}}
			scrollbox = {{
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding
				blockoverride "scrollbox_content" {{
					text_single = {{ text = "OUMMA_V07_NO_MEMBERS" visible = "[IsDataModelEmpty( {lst} )]" }}
					fixedgridbox = {{
						addcolumn = 640
						addrow = 94
						datamodel_reuse_widgets = yes
						datamodel = "[{lst}]"''' + _members_row() + f'''
					}}
				}}
			}}
			hbox = {{
				layoutpolicy_horizontal = expanding
				margin = {{ 15 8 }}
				expand = {{}}
				text_single = {{ raw_text = "[GetDataModelSize( {lst} )] [Localize('OUMMA_V08_MEMBERS_CHARS')]" default_format = "#weak" }}
			}}
		}}''')
    return '''	# 0.8.5 : fenêtre des membres d'un mouvement, façon « Mouvements politiques » du cycle dynastique
	# Même cadre que dynastic_cycle_participant_groups (base/game/gui/window_tgp_dynastic_cycle.gui)
	window = {
		name = "oumma_members_window"
		datacontext = "[SituationWindow.GetSelectedSubRegion]"
		visible = "[GetVariableSystem.Exists( 'oumma_members' )]"
		widgetanchor = right
		position = { 30 100 }
		size = { 740 82% }
		layer = middle
		movable = yes
		using = Window_Background
		using = Window_Decoration_Spike
		using = Window_Size_CharacterList
		state = {
			name = _show
			using = Animation_FadeIn_Quick
		}
		state = {
			name = _hide
			using = Animation_FadeOut_Quick
		}
		vbox = {
			using = Window_Margins''' + "".join(parts) + '''
		}
	}
'''


for _m in _MV:
    _a = (f"""portrait_head_tiny = {{ parentanchor = center datacontext = "[SituationSubRegion.MakeScope.Var('oumma_soc_delegate_{_m}_3').Char]" }} }}\n"""
          + _T9 + "}\n")
    PATCHES.append(("gui/window_oumma.gui", _a, _a + _members_gui_icon(_m)))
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

# 0.8.6 : le cycle démarre avant le lobby (tools/gen/v08/gen_rules.py) ; ici on applique les règles
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""	if = {
		limit = { has_game_rule = oumma_situation_on }
		start_situation = {
			type = oumma_situation
			start_phase = oumma_phase_fragmentation
		}
""",
"""	# 0.8.6 : le cycle existe déjà (on_game_start, oumma_v08_start_on_actions) ; on l'arrête si la règle le désactive
	if = {
		limit = { has_game_rule = oumma_situation_off }
		situation:oumma_situation ?= { end_situation = yes }
	}
	if = {
		limit = { has_game_rule = oumma_situation_on }
		if = {
			limit = { NOT = { exists = situation:oumma_situation } }
			start_situation = {
				type = oumma_situation
				start_phase = oumma_phase_fragmentation
			}
		}
		# 0.8.6 : luttes vanilla gardées par la règle : on les lance ici (elles ne démarrent plus dans l'histoire)
		if = {
			limit = { has_game_rule = oumma_struggles_kept }
			situation:oumma_situation = { oumma_v06_struggle_rule_effect = yes }
			if = {
				limit = {
					has_game_rule = struggle_iberia_toggle_on
					has_dlc_feature = the_fate_of_iberia
					current_year >= 718
					NOT = { exists = struggle:iberian_struggle }
				}
				start_struggle = { struggle_type = iberian_struggle start_phase = struggle_iberia_phase_opportunity }
			}
			if = {
				limit = {
					has_game_rule = struggle_persia_toggle_on
					has_fp3_dlc_trigger = yes
					current_year >= 865
					current_year < 970
					NOT = { exists = struggle:persian_struggle }
				}
				start_struggle = { struggle_type = persian_struggle start_phase = struggle_persia_phase_unrest }
			}
		}
"""))

# 0.8.6 : pas d'annonce « Nouvelle ère » si la phase ne change pas vraiment (doublon au démarrage)
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""		set_variable = { name = oumma_last_phase value = $PHASE$ }
""",
"""		if = {
			limit = { has_variable = oumma_last_phase NOT = { var:oumma_last_phase = $PHASE$ } }
			set_variable = { name = oumma_phase_really_changed value = yes days = 1 }
		}
		set_variable = { name = oumma_last_phase value = $PHASE$ }
"""))
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""				has_global_variable = oumma_setup_done
				scope:oumma_changed_front = { has_variable = oumma_awake }
				is_ai = no
""",
"""				has_global_variable = oumma_setup_done
				scope:oumma_changed_front = { has_variable = oumma_awake has_variable = oumma_phase_really_changed }
				is_ai = no
"""))

PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""			trigger_event = oumma_sit.0001
		}
	}
""",
"""			trigger_event = oumma_sit.0001
		}
		if = { limit = { has_variable = oumma_phase_really_changed } remove_variable = oumma_phase_really_changed }
	}
"""))

# 0.8.6 : la fenêtre s'ouvre sur le front de la capitale du joueur (les autres restent cliquables)
PATCHES.append(("gui/window_oumma.gui",
"""		on_start = "[GetScriptedGui( 'oumma_refresh_coa_sgui' ).Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"
""",
"""		on_start = "[GetScriptedGui( 'oumma_refresh_coa_sgui' ).Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"
		on_start = "[GetScriptedGui( 'oumma_v08_my_front_sgui' ).Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )]"
		on_start = "[SituationWindow.SetSelectedSubRegion( GetPlayer.MakeScope.Var('oumma_my_front').SituationSubRegion )]"
"""))

# 0.8.6b (Codex) : luttes vanilla lancées si « garder » OU cycle désactivé, sans dépendre des règles vanilla
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""		# 0.8.6 : luttes vanilla gardées par la règle : on les lance ici (elles ne démarrent plus dans l'histoire)
		if = {
			limit = { has_game_rule = oumma_struggles_kept }
			situation:oumma_situation = { oumma_v06_struggle_rule_effect = yes }
			if = {
				limit = {
					has_game_rule = struggle_iberia_toggle_on
					has_dlc_feature = the_fate_of_iberia""",
"""		# 0.8.6 : luttes vanilla gardées par la règle : on les lance ici (elles ne démarrent plus dans l'histoire)
		if = {
			limit = { has_game_rule = oumma_struggles_kept }
			situation:oumma_situation = { oumma_v06_struggle_rule_effect = yes }
		}
	}
	if = {
		limit = {
			OR = {
				has_game_rule = oumma_struggles_kept
				has_game_rule = oumma_situation_off
			}
		}
		if = {
			limit = { always = yes }
			if = {
				limit = {
					has_dlc_feature = the_fate_of_iberia"""))
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""				limit = {
					has_game_rule = struggle_persia_toggle_on
					has_fp3_dlc_trigger = yes""",
"""				limit = {
					has_fp3_dlc_trigger = yes"""))


PATCHES.append(("common/scripted_effects/oumma_effects.txt", '\t\t}\n\t}\n\tif = {\n\t\tlimit = {\n\t\t\tOR = {\n\t\t\t\thas_game_rule = oumma_struggles_kept\n\t\t\t\thas_game_rule = oumma_situation_off\n\t\t\t}\n\t\t}\n\t\tif = {\n\t\t\tlimit = { always = yes }\n\t\t\tif = {\n\t\t\t\tlimit = {\n\t\t\t\t\thas_dlc_feature = the_fate_of_iberia\n\t\t\t\t\tcurrent_year >= 718\n\t\t\t\t\tNOT = { exists = struggle:iberian_struggle }\n\t\t\t\t}\n\t\t\t\tstart_struggle = { struggle_type = iberian_struggle start_phase = struggle_iberia_phase_opportunity }\n\t\t\t}\n\t\t\tif = {\n\t\t\t\tlimit = {\n\t\t\t\t\thas_fp3_dlc_trigger = yes\n\t\t\t\t\tcurrent_year >= 865\n\t\t\t\t\tcurrent_year < 970\n\t\t\t\t\tNOT = { exists = struggle:persian_struggle }\n\t\t\t\t}\n\t\t\t\tstart_struggle = { struggle_type = persian_struggle start_phase = struggle_persia_phase_unrest }\n\t\t\t}\n\t\t}\n\t\t# Fusion des luttes ibérique et perse dans la situation (SIT-06)\n\t\tif = {\n\t\t\tlimit = { has_game_rule = oumma_struggles_merged }\n\t\t\tstruggle:iberian_struggle ?= { end_struggle = yes }\n\t\t\tstruggle:persian_struggle ?= { end_struggle = yes }\n\t\t\tset_global_variable = { name = oumma_struggles_merged value = yes }\n\t\t}\n\t}\n\telse = {\n\t\t# Situation désactivée : les mécaniques indépendantes (calife vivant, waqfs, mamelouks, dhimmis) tournent quand même.\n\t\tset_global_variable = { name = oumma_caliph_legitimacy value = 50 }\n\t\tset_global_variable = { name = oumma_waqfs_total value = 0 }\n\t\tset_global_variable = { name = oumma_mamluk_revolts value = 0 }\n\t\tset_global_variable = { name = oumma_dhimmi_unrests value = 0 }\n\t\tset_global_variable = { name = oumma_invasions_count value = 0 }\n\t}\n', "\t\t}\n\t\t# Fusion des luttes ibérique et perse dans la situation (SIT-06)\n\t\tif = {\n\t\t\tlimit = { has_game_rule = oumma_struggles_merged }\n\t\t\tstruggle:iberian_struggle ?= { end_struggle = yes }\n\t\t\tstruggle:persian_struggle ?= { end_struggle = yes }\n\t\t\tset_global_variable = { name = oumma_struggles_merged value = yes }\n\t\t}\n\t}\n\telse = {\n\t\t# Situation désactivée : les mécaniques indépendantes (calife vivant, waqfs, mamelouks, dhimmis) tournent quand même.\n\t\tset_global_variable = { name = oumma_caliph_legitimacy value = 50 }\n\t\tset_global_variable = { name = oumma_waqfs_total value = 0 }\n\t\tset_global_variable = { name = oumma_mamluk_revolts value = 0 }\n\t\tset_global_variable = { name = oumma_dhimmi_unrests value = 0 }\n\t\tset_global_variable = { name = oumma_invasions_count value = 0 }\n\t}\n\t# 0.8.6b : les luttes vanilla ne démarrent plus dans l'histoire ; on les lance si on les garde ou si le cycle est désactivé,\n\t# selon leurs règles vanilla (par défaut activées)\n\tif = {\n\t\tlimit = {\n\t\t\tOR = {\n\t\t\t\thas_game_rule = oumma_struggles_kept\n\t\t\t\thas_game_rule = oumma_situation_off\n\t\t\t}\n\t\t}\n\t\tif = {\n\t\t\tlimit = {\n\t\t\t\thas_game_rule = struggle_iberia_toggle_on\n\t\t\t\thas_dlc_feature = the_fate_of_iberia\n\t\t\t\tcurrent_year >= 718\n\t\t\t\tNOT = { exists = struggle:iberian_struggle }\n\t\t\t}\n\t\t\tstart_struggle = { struggle_type = iberian_struggle start_phase = struggle_iberia_phase_opportunity }\n\t\t}\n\t\tif = {\n\t\t\tlimit = {\n\t\t\t\thas_game_rule = struggle_persia_toggle_on\n\t\t\t\thas_fp3_dlc_trigger = yes\n\t\t\t\tcurrent_year >= 865\n\t\t\t\tcurrent_year < 970\n\t\t\t\tNOT = { exists = struggle:persian_struggle }\n\t\t\t}\n\t\t\tstart_struggle = { struggle_type = persian_struggle start_phase = struggle_persia_phase_unrest }\n\t\t}\n\t}\n"))
# 0.8.6c (Codex) : rejouer l'initialisation vanilla des luttes lancées après le lobby (game_start.txt)
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""			start_struggle = { struggle_type = iberian_struggle start_phase = struggle_iberia_phase_opportunity }
""",
"""			start_struggle = { struggle_type = iberian_struggle start_phase = struggle_iberia_phase_opportunity }
			struggle:iberian_struggle ?= {
				set_culture_as_uninvolved = culture:aragonese
				set_faith_as_involved = rite:mozarabic_church.faith
				set_faith_as_uninvolved = faith:catholic
			}
"""))
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""			start_struggle = { struggle_type = persian_struggle start_phase = struggle_persia_phase_unrest }
""",
"""			start_struggle = { struggle_type = persian_struggle start_phase = struggle_persia_phase_unrest }
			struggle:persian_struggle ?= {
				fp3_remove_vassal_contract_cooldown_for_tension_effect = yes
				title:e_arabia = { set_variable = struggle_block_dissolution_faction }
				title:d_sunni = { set_variable = struggle_block_dissolution_faction }
			}
"""))

# 0.8.6d : le cycle démarre dans l'histoire (1.1.1) ; après le lobby on recalcule les fronts avec les vrais souverains
PATCHES.append(("common/scripted_effects/oumma_effects.txt",
"""				start_phase = oumma_phase_fragmentation
			}
		}
		# 0.8.6 : luttes vanilla gardées""",
"""				start_phase = oumma_phase_fragmentation
			}
		}
		else = {
			remove_global_variable = oumma_setup_done # pas d'annonce de phase pendant le recalcul
			situation:oumma_situation = { oumma_on_situation_start_effect = yes }
		}
		# 0.8.6 : luttes vanilla gardées"""))


def _migrate():
    for rel, old, new in MIGRATIONS:
        p = MOD / rel
        raw = p.read_bytes().decode("utf-8-sig")
        crlf = "\r\n" in raw
        t = raw.replace("\r\n", "\n")
        if old in t:
            t = t.replace(old, new)
        if rel == "gui/window_oumma.gui" and "oumma_members_window" in t and "Window_Size_CharacterList" not in t[t.index("oumma_members_window"):]:
            i = t.index("\t# 0.8.5 : fenêtre des membres")
            k = t.rstrip().rfind("}")
            t = t[:i] + t[k:]
        if rel == "gui/window_oumma.gui" and "oumma_members_window" not in t:
            k = t.rstrip().rfind("}")
            t = t[:k] + _members_window() + t[k:]
        if crlf:
            t = t.replace("\n", "\r\n")
        p.write_bytes(("\ufeff" + t).encode("utf-8"))


def main():
    _migrate()
    for rel, old, new in PATCHES:
        p = MOD / rel
        raw = p.read_bytes().decode("utf-8-sig")
        crlf = "\r\n" in raw
        s = raw.replace("\r\n", "\n")
        if new in s:
            continue
        if s.count(old) == 0:  # déjà remplacé puis retouché par un correctif plus récent (chaîne de retouches)
            continue
        assert s.count(old) == 1, f"{rel} : motif multiple : {old[:60]!r}"
        s = s.replace(old, new)
        if crlf:  # garder les fins de ligne du fichier
            s = s.replace("\n", "\r\n")
        p.write_bytes(("\ufeff" + s).encode("utf-8"))
        print("retouché :", rel)


if __name__ == "__main__":
    main()
