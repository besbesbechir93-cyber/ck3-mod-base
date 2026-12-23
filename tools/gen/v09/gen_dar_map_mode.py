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
    shared = (
        "\t\t\t\t\t\thbox_title_shared_buttons = {\n"
        "\t\t\t\t\t\t\tdatacontext = \"[TitleViewWindow.GetTitle]\"\n"
        "\t\t\t\t\t\t\tdatacontext = \"[Title.GetHolder]\"\n"
        "\t\t\t\t\t\t}\n"
    )
    t = put(t, shared, shared + f"\n\t\t\t\t\t\t{MARK}\n\t\t\t\t\t\toumma_dar_title_actions = {{}}\n")
    history = '\t\t\t\t\t\t\t\ttext = "TITLE_HISTORY"\n\t\t\t\t\t\t\t\tmax_width = 90\n\t\t\t\t\t\t\t}\n\t\t\t\t\t\t}\n'
    t = put(t, history, history + f"\n\t\t\t\t\t\t{MARK}\n\t\t\t\t\t\toumma_dar_history_link = {{\n\t\t\t\t\t\t\tparentanchor = right\n\t\t\t\t\t\t}}\n")
    lieges = "\t\t\t\t\t\t\t\t\t\tusing = tooltip_se\n\t\t\t\t\t\t\t\t\t}\n\t\t\t\t\t\t\t\t}\n\t\t\t\t\t\t\t}\n\t\t\t\t\t\t}\n"
    t = put(t, lieges, lieges + f"\n\t\t\t\t\t\t{MARK}\n\t\t\t\t\t\toumma_dar_ministry_link = {{}}\n")
    hide = "\t\ton_start = \"[GetVariableSystem.Clear( 'hide_bottom_left_HUD' )]\"\n"
    t = put(
        t,
        hide,
        hide
        + f"\t\t{MARK}\n"
        + "".join(
            f"\t\ton_start = \"[GetVariableSystem.Clear('oumma_dar_{v}')]\"\n"
            for v in ("candidates_command", "candidates_justice", "close_command", "close_justice", "history_area")
        ),
    )
    main = "\t#################### TITLE VIEW ######################\n\t######################################################\n"
    t = put(t, main, main + f"\t{MARK}\n\toumma_dar_side_window = {{}}\n\n")
    # La liste des fiefs de droit cède la place des charges quand la fenêtre est pleine.
    t = put(t, "minimumsize = { 0 250 }", "minimumsize = { 0 165 }")
    # Une charge porte déjà son nom complet : pas de « Empire de Ministère... » au-dessus de la liste.
    label = '\t\t\t\t\ttext_label_center = {\n\t\t\t\t\t\ttext = "[TitleViewWindow.GetDeJureDescription]"\n'
    office = "OummaIsOffice(TitleViewWindow.GetTitle)"
    t = put(
        t,
        label,
        f"\t\t\t\t\t{MARK}\n"
        f"\t\t\t\t\ttext_label_center = {{\n\t\t\t\t\t\tvisible = \"[{office}]\"\n"
        "\t\t\t\t\t\ttext = \"oumma_office_de_jure_titles\"\n\t\t\t\t\t}\n\n"
        + label.replace("{\n", f"{{\n\t\t\t\t\t\tvisible = \"[Not({office})]\"\n", 1),
    )
    write("gui/window_title.gui", t)


CHARGES = """# Généré par tools/gen/v09/gen_dar_map_mode.py. Ne pas modifier à la main.
# Charges du Dar dans la fenêtre vanilla du titre. Chaque charge est un vrai titre : son blason ouvre
# la même fenêtre, avec son titulaire et sa succession. Les actions rejoignent la rangée d'icônes
# vanilla, les listes s'ouvrent à droite comme les prétendants.
types OummaDarCharges
{
	type oumma_dar_charges = vbox {
		visible = "[Title.HasHolder]"
		layoutpolicy_horizontal = expanding
		ignoreinvisible = yes

		hbox = {
			visible = "[OummaMapCivilArea(Title)]"
			layoutpolicy_horizontal = expanding
			ignoreinvisible = yes
			margin = { 10 0 }
			spacing = 10

			oumma_dar_charge_command = {}
			oumma_dar_charge_justice = {}
			expand = {}
		}

		hbox = {
			visible = "[OummaIsOffice(Title)]"
			ignoreinvisible = yes
			margin = { 10 5 }

			oumma_dar_ministry_command = {}
			oumma_dar_ministry_justice = {}
		}
	}

	# Blason du ministère, à la suite des supérieurs de droit vanilla.
	type oumma_dar_ministry_link = hbox {
		visible = "[OummaIsOffice(Title)]"
		ignoreinvisible = yes

		oumma_dar_ministry_link_command = {}
		oumma_dar_ministry_link_justice = {}
	}

	# Même fond et même cadrage que le titulaire actuel (vbox_title_current_holder).
	type oumma_dar_charge_column = vbox {
		ignoreinvisible = yes
		minimumsize = { 285 -1 }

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

	type oumma_dar_charge_portrait = widget {
		size = { 165 185 }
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

	# Rangée d'actions du titre, à côté de Détruire ou Usurper.
	type oumma_dar_title_actions = hbox {
		datacontext = "[TitleViewWindow.GetTitle]"
		ignoreinvisible = yes
		visible = "[And(Not(IsObserver), GetPlayer.IsValid)]"

		hbox = {
			visible = "[OummaIsOffice(Title)]"
			ignoreinvisible = yes

			oumma_dar_office_command_actions = {}
			oumma_dar_office_justice_actions = {}
		}

		hbox = {
			visible = "[And(Title.HasHolder, Not(OummaIsOffice(Title)))]"
			ignoreinvisible = yes
			spacing = 3

			oumma_dar_area_command_actions = {}
			oumma_dar_area_justice_actions = {}
		}
	}

	# Sous « Historique du titre ».
	type oumma_dar_history_link = widget {
		size = { 120 24 }
		datacontext = "[TitleViewWindow.GetTitle]"

		button_sidepanel_right = {
			visible = "[And3(Title.HasHolder, Not(OummaIsOffice(Title)), OummaMapCivilArea(Title))]"
			parentanchor = right
			tooltip = "oumma_history_open"
			using = OummaCloseChargePanels
			onclick = "[GetVariableSystem.Set('oumma_dar_history_branch', 'civil')]"
			onclick = "[GetVariableSystem.Set('oumma_dar_history_area', Title.GetKey)]"

			blockoverride "button_text" {
				text = "oumma_history_open"
				max_width = 90
			}
		}
	}

	# Fenêtre latérale, à la place et à la taille de celle de l'historique vanilla.
	type oumma_dar_side_window = widget {
		position = { 630 80 }
		size = { 580 90% }
		datacontext = "[TitleViewWindow.GetTitle]"
		alwaystransparent = yes

		oumma_dar_side_panel = {}

		oumma_dar_charge_redirect_command = {}
		oumma_dar_charge_redirect_justice = {}

		widget = {
			size = { 100% 100% }
			visible = "[OummaIsOffice(Title)]"
			alwaystransparent = yes

			widget = {
				size = { 100% 100% }
				datacontext = "[Title.MakeScope.GetVariable('oumma_caliphal_territory')]"
				alwaystransparent = yes

				widget = {
					size = { 100% 100% }
					datacontext = "[Scope.Title]"
					alwaystransparent = yes

					oumma_dar_side_panel = {}
				}
			}
		}
	}

	type oumma_dar_side_panel = widget {
		size = { 100% 100% }
		visible = "[OummaChargePanelOpen(Title)]"

		using = Window_Decoration
		using = Window_Background

		vbox = {
			using = Window_Margins
			ignoreinvisible = yes
			spacing = 10

			header_pattern = {
				layoutpolicy_horizontal = expanding

				blockoverride "header_text" {
					text = "[Title.GetNameNoTooltip]"
				}

				blockoverride "button_close" {
					using = OummaCloseChargePanels
				}
			}

			oumma_dar_charge_command_panel = {}
			oumma_dar_charge_justice_panel = {}
			oumma_map_history = {}

			expand = {}
		}
	}

@BRANCHES@}
"""

BRANCH = """	type oumma_dar_charge_@B@ = oumma_dar_charge_column {
		visible = "[OummaChargeGui('@B@', '_jurisdiction').IsShown(OummaMapRead(Title))]"

		text_label_center = {
			layoutpolicy_horizontal = expanding
			text = "[SelectLocalization(EqualTo_string(Title.GetKey, 'h_dar_al_islam'), 'oumma_caliphal_@B@_ministry_title_name', 'oumma_map_@B@')]"
			max_width = 250
		}

		widget = {
			size = { 285 185 }
			datacontext = "[OummaMapOfficeScope(Title, 'oumma_caliphal_@B@_title')]"

			text_single = {
				visible = "[Not(OummaChargeHeld(Title, '@B@'))]"
				parentanchor = left|vcenter
				position = { 50 0 }
				text = "[SelectLocalization(OummaChargeOpen(Title, '@B@'), 'oumma_map_vacant_short', 'oumma_map_closed_short')]"
				default_format = "#weak"
			}

			widget = {
				size = { 100% 100% }
				visible = "[Scope.IsSet]"

				widget = {
					size = { 100% 100% }
					datacontext = "[Scope.Title]"

					oumma_dar_charge_portrait = {
						visible = "[Title.HasHolder]"
						datacontext = "[Title.GetHolder]"
					}

					coa_title_medium_crown = {
						parentanchor = right|vcenter
						position = { -20 0 }
					}
				}
			}
		}
	}

	# Carte des charges : cliquer un ressort ouvre le titre de sa charge, comme une région cléricale.
	# Une charge fermée garde la fenêtre civile, où se trouve l'icône pour l'ouvrir.
	type oumma_dar_charge_redirect_@B@ = widget {
		size = { 1 1 }
		alwaystransparent = yes

		state = {
			name = open_charge
			trigger_when = "[And5(OummaMapAtlasOpen, OummaMapTrack('@B@'), OummaMapCivilArea(Title), OummaChargeOpen(Title, '@B@'), OummaMapOfficeScope(Title, 'oumma_caliphal_@B@_title').IsSet)]"
			on_finish = "[OpenGameViewData('title_view_window', OummaMapOfficeTitle(Title, 'oumma_caliphal_@B@_title').GetID)]"
		}
	}

	type oumma_dar_ministry_link_@B@ = hbox {
		visible = "[And3(OummaOfficeBranch(Title, '@B@'), Not(OummaIsMinistry(Title)), Not(Title.GetDeJureLiege.IsValid))]"
		datacontext = "[OummaMapOfficeScope(OummaMapCrown, 'oumma_caliphal_@B@_title')]"

		hbox = {
			visible = "[Scope.IsSet]"
			spacing = 5

			text_single = {
				text = "TITLE_VIEW_DE_JURE_PART_OF"
				max_width = 180
				align = nobaseline
			}

			widget = {
				size = { 40 50 }

				coa_title_tiny_crown = {
					datacontext = "[Scope.Title]"
					parentanchor = center
					using = tooltip_se
				}
			}
		}
	}

	# Sièges impériaux : même rang que le ministère, donc sans supérieur de droit possible.
	# Cadre à largeur fixe : la rangée ne doit jamais élargir la fenêtre.
	type oumma_dar_ministry_@B@ = vbox {
		visible = "[And3(OummaOfficeBranch(Title, '@B@'), OummaIsMinistry(Title), OummaChargeGui('@B@', '_has_imperial_seats').IsShown(OummaMapRead(Title)))]"
		ignoreinvisible = yes

		text_label_center = {
			text = "oumma_ministry_seats"
			max_width = 500
		}

		widget = {
			size = { 580 60 }
			allow_outside = no

			hbox = {
				ignoreinvisible = yes
				spacing = 5
				datamodel = "[OummaMapCrown.MakeScope.GetList('oumma_caliphal_constituted_offices')]"

				item = {
					hbox = {
						datacontext = "[Scope.Title]"
						visible = "[And3(OummaOfficeBranch(Title, '@B@'), Not(OummaIsMinistry(Title)), Not(Title.GetDeJureLiege.IsValid))]"

						widget = {
							size = { 50 60 }

							coa_title_small_crown = {
								parentanchor = center
							}
						}
					}
				}
			}
		}
	}

	# Fenêtre du ressort : ouvrir la charge, ou pourvoir une vacance.
	type oumma_dar_area_@B@_actions = hbox {
		visible = "[OummaChargeGui('@B@', '_jurisdiction').IsShown(OummaMapRead(Title))]"
		ignoreinvisible = yes
		spacing = 3

		button_round = {
			visible = "[OummaChargeGui('@B@', '_open').IsValid(OummaMapPlayer(Title))]"
			onclick = "[OummaChargeGui('@B@', '_open').Execute(OummaMapPlayer(Title))]"
			tooltip = "oumma_map_open_@B@"

			button_plus = {
				parentanchor = center
				alwaystransparent = yes
			}
		}

		button_round = {
			visible = "[And(Not(OummaChargeHeld(Title, '@B@')), OummaChargeGui('@B@', '_candidates').IsValid(OummaMapPlayer(Title)))]"
			using = OummaCloseChargePanels
			onclick = "[OummaChargeGui('@B@', '_candidates').Execute(OummaMapPlayer(Title))]"
			onclick = "[GetVariableSystem.Set('oumma_dar_candidates_@B@', Title.GetKey)]"
			tooltip = "oumma_map_nominate_@B@"

			button_add_character = {
				parentanchor = center
				alwaystransparent = yes
			}
		}
	}

	# Fenêtre de la charge : remplacer son titulaire ou la fermer.
	type oumma_dar_office_@B@_actions = widget {
		size = { 90 45 }
		visible = "[OummaOfficeBranch(Title, '@B@')]"

		widget = {
			size = { 100% 100% }
			datacontext = "[Title.MakeScope.GetVariable('oumma_caliphal_territory')]"

			hbox = {
				datacontext = "[Scope.Title]"
				ignoreinvisible = yes
				spacing = 3

				button_round = {
					visible = "[OummaChargeGui('@B@', '_candidates').IsValid(OummaMapPlayer(Title))]"
					using = OummaCloseChargePanels
					onclick = "[OummaChargeGui('@B@', '_candidates').Execute(OummaMapPlayer(Title))]"
					onclick = "[GetVariableSystem.Set('oumma_dar_candidates_@B@', Title.GetKey)]"
					tooltip = "[SelectLocalization(OummaChargeHeld(Title, '@B@'), 'oumma_map_replace', 'oumma_map_nominate')]"

					button_add_character = {
						parentanchor = center
						alwaystransparent = yes
					}
				}

				button_round = {
					visible = "[OummaChargeGui('@B@', '_close').IsValid(OummaMapPlayer(Title))]"
					using = OummaCloseChargePanels
					onclick = "[GetVariableSystem.Set('oumma_dar_close_@B@', Title.GetKey)]"
					tooltip = "oumma_map_close_seat"

					button_destroy_title = {
						parentanchor = center
						alwaystransparent = yes
					}
				}
			}
		}
	}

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
			spacing = 10

			text_multi = {
				max_width = 480
				autoresize = yes
				text = "oumma_map_close_confirmation"
			}
			button_standard = {
				size = { 215 33 }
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
				max_width = 480
				autoresize = yes
				visible = "[Not(OummaChargeGui('@B@', '_candidates').IsShown(OummaMapPlayer(Title)))]"
				text = "oumma_map_no_candidates"
			}
			scrollbox = {
				visible = "[OummaChargeGui('@B@', '_candidates').IsShown(OummaMapPlayer(Title))]"
				layoutpolicy_horizontal = expanding
				minimumsize = { 0 600 }

				blockoverride "scrollbox_content" {
					vbox = {
						layoutpolicy_horizontal = expanding
						ignoreinvisible = yes
						spacing = 3
						datamodel = "[GetPlayer.MakeScope.GetList('oumma_caliphal_map_candidates')]"

						item = {
							button_standard = {
								datacontext = "[Scope.Char]"
								layoutpolicy_horizontal = expanding
								minimumsize = { 480 100 }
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
	}

"""


def charges():
    branches = "".join(BRANCH.replace("@B@", b) for b in ("command", "justice"))
    write("gui/oumma_dar_charges.gui", CHARGES.replace("@BRANCHES@", branches.rstrip("\n") + "\n"))


if __name__ == "__main__":
    mapmodes()
    window_title()
    charges()
