"""Mode de carte du Dar, greffé sur les modes de carte vanilla.

    python3 tools/gen/v09/gen_dar_map_mode.py

Copie base/game/gui/shared/mapmodes.gui et base/game/gui/window_title.gui dans mod/ et y ajoute les
accroches des types de mod/gui/oumma_dar_atlas.gui. Écrit aussi mod/gui/oumma_dar_charges.gui, où le
commandement et la justice partagent le même modèle. À relancer à chaque mise à jour du jeu : le script
s'arrête si un point d'accroche a bougé.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MARK = "# Le Destin de l'Oumma"
# Choisir un mode de carte vanilla quitte celui du Dar, qui utilise les mêmes cartes de droit.
LEAVE = "onclick = \"[GetVariableSystem.Clear('oumma_dar_atlas')]\""


def read(path):
    with open(os.path.join(ROOT, "base", "game", path), encoding="utf-8-sig", newline="") as f:
        return f.read().replace("\r\n", "\n")


def write(path, text):
    out = os.path.join(ROOT, "mod", path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


def put(text, anchor, new, count=1):
    if text.count(anchor) != count:
        raise SystemExit(f"Point d'accroche trouvé {text.count(anchor)} fois au lieu de {count} :\n{anchor}")
    return text.replace(anchor, new)


def mapmodes():
    t = read("gui/shared/mapmodes.gui")
    for tier in ("counties", "duchies", "kingdoms", "empires", "hegemonies"):
        for line in t.split("\n"):
            if line.strip() == f'shortcut = "map_mode_dejure_{tier}"' and "\t\t\t" in line:
                indent = line[: len(line) - len(line.lstrip())]
                t = t.replace("\n" + line + "\n", f"\n{indent}{LEAVE}\n{line} \n", 1)
        header = "HEGEMONY_HEADER" if tier == "hegemonies" else f"DE_JURE_{tier.upper()}_HEADER"
        t = put(
            t,
            f"visible = \"[IsMapMode('dejure_{tier}')]\"\n\t\t\t\ttext = \"{header}\"",
            f"visible = \"[And(IsMapMode('dejure_{tier}'), Not(OummaMapAtlasOpen))]\"\n\t\t\t\ttext = \"{header}\"",
        )
    t = t.replace('" \n', '"\n')
    # Bouton du Dar, à la suite de Duchés / Royaumes / Empires.
    empires = "\t\t\t\ticon_button_mapmode_dejure_empires = {\n\t\t\t\t\tsize = { 38 38 }\n"
    # Quatre icônes de 32 au lieu de trois de 38, sinon la rangée recouvre l'écu des royaumes.
    row = t.index("\t\t\t## De Jure\n")
    start = t.index(empires)
    end = t.index("\n\t\t\t\t}\n", start) + len("\n\t\t\t\t}\n")
    t = t[:end] + f"\n\t\t\t\t{MARK}\n\t\t\t\toumma_dar_map_mode_button = {{}}\n" + t[end:]
    t = t[:row] + put(t[row:end], "size = { 38 38 }", "size = { 32 32 }", 3) + t[end:]
    # Nom de la filière et de l'échelon dans le bandeau.
    t = put(
        t,
        '\t\t\tblock "faith_mapmodes_text" {\n',
        f"\t\t\t{MARK}\n\t\t\toumma_dar_map_mode_header = {{}}\n\n\t\t\tblock \"faith_mapmodes_text\" {{\n",
    )
    # La croix du bandeau quitte aussi le mode du Dar.
    t = put(
        t,
        "\t\t\tname = \"back_to_realms\"\n\t\t\tparentanchor = vcenter\n\n",
        f"\t\t\tname = \"back_to_realms\"\n\t\t\tparentanchor = vcenter\n\n\t\t\t{MARK}\n\t\t\tusing = OummaCloseDarAtlas\n",
    )
    # Rangées d'icônes, aux positions des rangées de la carte des fois.
    t = put(
        t,
        "\t\tflowcontainer_map_mode_header = {\n\t\t\tvisible = \"[Not( IsMapModeOverlayOverride )]\"\n",
        f"\t\t{MARK}\n"
        "\t\toumma_dar_map_mode_tiers = {\n\t\t\tparentanchor = top|hcenter\n\t\t\tposition = { 0 -72 }\n\t\t}\n"
        "\t\toumma_dar_map_mode_tracks = {\n\t\t\tparentanchor = top|hcenter\n\t\t\tposition = { 0 -27 }\n\t\t}\n\n"
        "\t\tflowcontainer_map_mode_header = {\n\t\t\tvisible = \"[Not( IsMapModeOverlayOverride )]\"\n",
    )
    write("gui/shared/mapmodes.gui", t)


def window_title():
    t = read("gui/window_title.gui")
    # Les charges du Dar suivent le titulaire actuel et la succession.
    anchor = (
        "\t\t\t\tvbox_title_associated_characters = {\n"
        "\t\t\t\t\tvisible = \"[TitleViewWindow.GetTitle.HasHolder]\"\n"
        "\t\t\t\t\tlayoutpolicy_horizontal = expanding\n"
        "\t\t\t\t}\n"
    )
    t = put(t, anchor, anchor + f"\n\t\t\t\t{MARK}\n\t\t\t\toumma_dar_charges = {{}}\n")
    # La liste des fiefs de droit cède la place des charges quand la fenêtre est pleine.
    t = put(t, "minimumsize = { 0 250 }", "minimumsize = { 0 200 }")
    write("gui/window_title.gui", t)


CHARGES = """# Généré par tools/gen/v09/gen_dar_map_mode.py. Ne pas modifier à la main.
# Charges du Dar dans la fenêtre du titre, sous le titulaire actuel et avec la même présentation.
types OummaDarCharges
{
	type oumma_dar_charges = vbox {
		visible = "[Title.HasHolder]"
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes

		vbox = {
			visible = "[OummaMapCivilArea(Title)]"
			layoutpolicy_horizontal = expanding
			ignoreinvisible = yes
			margin = { 10 0 }
			spacing = 4

			hbox = {
				visible = "[Not(OummaChargePanelOpen(Title))]"
				layoutpolicy_horizontal = expanding
				ignoreinvisible = yes
				spacing = 10

				oumma_dar_charge_command = {}
				oumma_dar_charge_justice = {}
				expand = {}
			}

			oumma_dar_charge_command_panel = {}
			oumma_dar_charge_justice_panel = {}
			oumma_map_history = {}

			# Un comté n'a pas de charge propre, donc pas d'icône d'historique au-dessus.
			button_standard = {
				size = { 215 30 }
				visible = "[Or(OummaMapHistoryOpen(Title), Not(OummaChargeGui('command', '_jurisdiction').IsShown(OummaMapRead(Title))))]"
				text = "oumma_history_open"
				down = "[OummaMapHistoryOpen(Title)]"
				onclick = "[GetVariableSystem.Set('oumma_dar_history_branch', 'civil')]"
				onclick = "[GetVariableSystem.Set('oumma_dar_history_area', Select_CString(OummaMapHistoryOpen(Title), '', Title.GetKey))]"
				using = OummaCloseChargePanels
			}
		}
	}

	# Fond des portraits de la fenêtre vanilla (vbox_title_current_holder).
	type oumma_dar_charge_column = vbox {
		layoutpolicy_vertical = expanding
		ignoreinvisible = yes
		minimumsize = { 285 -1 }
		spacing = 4

		background = {
			texture = "gfx/interface/component_masks/patterns/mask_pattern_06.dds"
			using = Color_Blue
			spriteType = Corneredtiled
			alpha = 0.3

			modify_texture = {
				texture = "gfx/interface/component_masks/mask_fade_corner.dds"
				blend_mode = alphamultiply
				mirror = horizontal|vertical
			}

			modify_texture = {
				texture = "gfx/interface/component_masks/mask_rough_edges.dds"
				spriteType = Corneredtiled
				spriteborder = { 20 20 }
				texture_density = 2
				blend_mode = alphamultiply
			}
		}
	}

	# Même cadrage que le titulaire actuel.
	type oumma_dar_charge_portrait = vbox {
		widget = {
			size = { 165 150 }
			allow_outside = no

			portrait_torso = {
				blockoverride "portrait_button_size" {
					size = { 300 280 }
				}

				blockoverride "portrait_mask" {
					mask = "gfx/portraits/portrait_mask_body.dds"
				}

				blockoverride "portrait_texture" {
					portrait_texture = "[Character.GetPortrait('environment_torso', 'camera_character_view_main', 'idle', PdxGetWidgetScreenSize(PdxGuiWidget.Self))]"
				}

				blockoverride "portrait_status_icons" {
					portrait_status_icons = {
						parentanchor = bottom|right
						position = { -15 -5 }
						scale = 0.85

						background = {
							using = Background_Area_Dark
							margin = { 2 3 }
							alpha = 0.8
						}
					}
				}
			}
		}

		# Le nom complet répète le titre de la charge.
		text_single = {
			text = "[Character.GetFirstNameNoTooltip]"
			max_width = 165
		}
	}

	type oumma_dar_charge_action = button_round {
		size = { 40 40 }

		button_icon = {
			parentanchor = center
			size = { 25 25 }
			alwaystransparent = yes

			block "charge_icon" {}
		}
	}

@BRANCHES@}
"""

BRANCH = """	type oumma_dar_charge_@B@ = oumma_dar_charge_column {
		visible = "[OummaChargeGui('@B@', '_jurisdiction').IsShown(OummaMapRead(Title))]"

		text_label_center = {
			layoutpolicy_horizontal = expanding
			text = "oumma_map_@B@"
			max_width = 250
		}

		hbox = {
			ignoreinvisible = yes
			spacing = 8

			widget = {
				size = { 165 175 }
				visible = "[OummaChargeHeld(Title, '@B@')]"
				datacontext = "[OummaMapOfficeScope(Title, 'oumma_caliphal_@B@_title')]"

				widget = {
					size = { 100% 100% }
					datacontext = "[Scope.Title]"

					oumma_dar_charge_portrait = {
						datacontext = "[Title.GetHolder]"
					}
				}
			}

			widget = {
				size = { 165 175 }
				visible = "[Not(OummaChargeHeld(Title, '@B@'))]"

				text_single = {
					parentanchor = center
					text = "[SelectLocalization(OummaChargeOpen(Title, '@B@'), 'oumma_map_vacant_short', 'oumma_map_closed_short')]"
					default_format = "#weak"
				}
			}

			vbox = {
				ignoreinvisible = yes
				spacing = 6

				oumma_dar_charge_action = {
					visible = "[And3(Not(IsObserver), GetPlayer.IsValid, Not(OummaChargeOpen(Title, '@B@')))]"
					enabled = "[OummaChargeGui('@B@', '_open').IsValid(OummaMapPlayer(Title))]"
					tooltip = "[SelectLocalization(OummaChargeManaged(Title, '@B@'), 'oumma_map_open', 'oumma_map_no_authority')]"
					onclick = "[OummaChargeGui('@B@', '_open').Execute(OummaMapPlayer(Title))]"
					blockoverride "charge_icon" { texture = "gfx/interface/icons/flat_icons/plus.dds" }
				}
				oumma_dar_charge_action = {
					visible = "[And3(Not(IsObserver), GetPlayer.IsValid, OummaChargeOpen(Title, '@B@'))]"
					enabled = "[OummaChargeGui('@B@', '_candidates').IsValid(OummaMapPlayer(Title))]"
					tooltip = "[SelectLocalization(OummaChargeManaged(Title, '@B@'), Select_CString(OummaChargeHeld(Title, '@B@'), 'oumma_map_replace', 'oumma_map_nominate'), 'oumma_map_no_authority')]"
					onclick = "[OummaChargeGui('@B@', '_candidates').Execute(OummaMapPlayer(Title))]"
					using = OummaCloseChargePanels
					onclick = "[GetVariableSystem.Set('oumma_dar_candidates_@B@', Title.GetKey)]"
					blockoverride "charge_icon" { texture = "gfx/interface/icons/flat_icons/add_character.dds" }
				}
				oumma_dar_charge_action = {
					visible = "[And3(Not(IsObserver), GetPlayer.IsValid, OummaChargeOpen(Title, '@B@'))]"
					enabled = "[OummaChargeGui('@B@', '_close').IsValid(OummaMapPlayer(Title))]"
					tooltip = "[SelectLocalization(OummaChargeManaged(Title, '@B@'), 'oumma_map_close_seat', 'oumma_map_no_authority')]"
					using = OummaCloseChargePanels
					onclick = "[GetVariableSystem.Set('oumma_dar_close_@B@', Title.GetKey)]"
					blockoverride "charge_icon" { texture = "gfx/interface/icons/flat_icons/cancel.dds" }
				}
					oumma_dar_charge_action = {
					tooltip = "oumma_history_open"
					onclick = "[GetVariableSystem.Set('oumma_dar_history_branch', '@B@')]"
					onclick = "[GetVariableSystem.Set('oumma_dar_history_area', Title.GetKey)]"
					using = OummaCloseChargePanels
					blockoverride "charge_icon" { texture = "gfx/interface/icons/flat_icons/history.dds" }
				}
			}
		}
	}

	# Candidats ou confirmation de fermeture, à la place des portraits.
	type oumma_dar_charge_@B@_panel = vbox {
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes
		visible = "[Or(GetVariableSystem.HasValue('oumma_dar_candidates_@B@', Title.GetKey), GetVariableSystem.HasValue('oumma_dar_close_@B@', Title.GetKey))]"
		spacing = 5

		text_label_center = {
			layoutpolicy_horizontal = expanding
			text = "oumma_map_@B@"
			max_width = 250
		}

		vbox = {
			visible = "[GetVariableSystem.HasValue('oumma_dar_close_@B@', Title.GetKey)]"
			layoutpolicy_horizontal = expanding
			spacing = 5

			text_multi = {
				max_width = 540
				autoresize = yes
				text = "oumma_map_close_confirmation"
			}
			button_standard = {
				size = { 215 30 }
				text = "oumma_map_confirm"
				enabled = "[OummaChargeGui('@B@', '_close').IsValid(OummaMapPlayer(Title))]"
				onclick = "[OummaChargeGui('@B@', '_close').Execute(OummaMapPlayer(Title))]"
				using = OummaCloseChargePanels
			}
		}

		vbox = {
			visible = "[GetVariableSystem.HasValue('oumma_dar_candidates_@B@', Title.GetKey)]"
			layoutpolicy_horizontal = expanding
			ignoreinvisible = yes

			text_multi = {
				max_width = 540
				autoresize = yes
				visible = "[Not(OummaChargeGui('@B@', '_candidates').IsShown(OummaMapPlayer(Title)))]"
				text = "oumma_map_no_candidates"
			}
			scrollbox = {
				visible = "[OummaChargeGui('@B@', '_candidates').IsShown(OummaMapPlayer(Title))]"
				layoutpolicy_horizontal = expanding
				minimumsize = { 0 165 }
				maximumsize = { -1 165 }

				blockoverride "scrollbox_content" {
					vbox = {
						layoutpolicy_horizontal = expanding
						ignoreinvisible = yes
						spacing = 2
						datamodel = "[GetPlayer.MakeScope.GetList('oumma_caliphal_map_candidates')]"

						item = {
							button_standard = {
								datacontext = "[Scope.Char]"
								layoutpolicy_horizontal = expanding
								minimumsize = { -1 96 }
								visible = "[Character.IsValid]"
								enabled = "[OummaChargeGui('@B@', '_nominate').IsValid(OummaMapCandidate(Title, Character))]"
								tooltip = "oumma_map_appoint_this"
								onclick = "[OummaChargeGui('@B@', '_nominate').Execute(OummaMapCandidate(Title, Character))]"
								using = OummaCloseChargePanels

								hbox = {
									position = { 6 0 }
									parentanchor = left|vcenter
									spacing = 8

									portrait_head_small = {}
									text_single = {
										text = "[Character.GetFirstNameNoTooltip]"
										max_width = 300
									}
									expand = {}
								}
							}
						}
					}
				}
			}
		}

		button_standard = {
			size = { 215 30 }
			text = "oumma_map_cancel"
			using = OummaCloseChargePanels
		}
	}

"""


def charges():
    branches = "".join(BRANCH.replace("@B@", b) for b in ("command", "justice"))
    write("gui/oumma_dar_charges.gui", CHARGES.replace("@BRANCHES@", branches.rstrip("\n") + "\n"))


if __name__ == "__main__":
    mapmodes()
    window_title()
    charges()
