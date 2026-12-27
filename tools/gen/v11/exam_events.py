"""Évènements et on_actions des examens. Tous de type activity_event, comme imperial_examination_events.txt :
ils s'ouvrent dans la fenêtre de l'activité, jamais par-dessus la carte.

Numéros : 0001-0009 ouverture, 0010-0049 réunion, 0050-0099 préparation, 0100-0119 épreuves,
0120-0149 pendant les épreuves, 0200-0209 dispute finale, 0300 résultats, 0900 fausse ijâza révélée.
"""
import re

NS = "oumma_exam"

ADV = "imperial_examination_adjust_advantage_variable_effect = yes\ncustom_tooltip = imperial_examination.advantage.tt\n"
CHEAT_TT = "custom_tooltip = imperial_examination.cheat.tt\n"
IS_ILM = "scope:activity = { has_activity_type = activity_oumma_majlis }"
IS_FURU = "scope:activity = { has_activity_type = activity_oumma_furusiyya }"
ENTRANT = "is_in_guest_subset = { name = entrants }"
EXAMINER = "is_in_guest_subset = { name = imperial_examiners }"
GUEST = "exists = involved_activity\nis_in_guest_subset = { name = guests }"
HOST = "this = scope:host"
ANY_EXAMINER = "scope:activity = { any_guest_subset = { name = imperial_examiners is_ai = yes this != root } }"
ANY_ENTRANT = "scope:activity = { any_guest_subset = { name = entrants is_ai = yes this != root } }"
FETCH_EX = "oumma_exam_fetch_examiner_effect = yes\n"
FETCH_EN = "oumma_exam_fetch_entrant_effect = yes\n"

# clé -> (cursus, compétences, animation, FR nom, EN nom)
TESTS = {
    "recitation": ("ilm", "learning", "prayer_standing"),
    "law": ("ilm", "learning stewardship", "reading"),
    "munazara": ("ilm", "learning diplomacy", "debating"),
    "riding": ("furu", "martial prowess", "chariot_w_horses_neutral"),
    "archery": ("furu", "prowess", "hunting_shortbow_aim_arrow_default"),
    "command": ("furu", "martial", "marshal"),
}
# Ce qui aide ou gêne dans chaque épreuve (branches de réussite)
BONUS = {
    "recitation": [("has_trait = oumma_hafiz", 25), ("has_trait = lifestyle_poet", 8), ("has_trait = zealous", 5), ("has_trait = shy", -8)],
    "law": [("oumma_exam_same_madhhab_trigger = yes", 8), ("has_trait = just", 5), ("has_trait = theologian", 8), ("NOT = { faith = scope:host.faith }", -12)],
    "munazara": [("has_trait = gregarious", 8), ("has_trait = arrogant", -5), ("has_trait = shy", -10), ("has_trait = patient", 5)],
    "riding": [("has_trait = brave", 5), ("has_trait = athletic", 8), ("has_trait = craven", -10), ("has_trait = wounded", -15)],
    "archery": [("has_trait = lifestyle_hunter", 12), ("has_trait = calm", 5), ("has_trait = impatient", -5), ("has_trait = wounded", -15)],
    "command": [("number_of_commander_traits >= 1", 8), ("number_of_commander_traits >= 2", 8), ("has_trait = strategist", 12), ("has_trait = fickle", -5)],
}
# Trois façons de passer une épreuve : poids (décisive, grande, simple, échec)
MODES = {"plain": (10, 20, 30, 40), "safe": (0, 10, 60, 30), "bold": (30, 15, 5, 55)}

# Chances plancher : un ignorant ne décroche presque jamais un coup d'éclat (5 partout dans le jeu de base)
MINS = {"critical_success": 1, "great_success": 3, "success": 5, "failure": 5}

OUTCOMES = [
    ("critical_success", "event_toast_text_and_effect_good", "imperial_examination_critical_success_value"),
    ("great_success", "event_toast_text_good", "imperial_examination_great_success_value"),
    ("success", "event_toast_text_good", "imperial_examination_success_value"),
    ("failure", "event_toast_text_bad", "0"),
]
DUEL_TEXT = {
    "recitation": (("Pas un souffle dans la salle : votre récitation est parfaite", "Not a breath in the hall: your recitation is flawless"),
                   ("Votre voix porte et ne trébuche jamais", "Your voice carries and never stumbles"),
                   ("Vous allez jusqu'au bout du passage", "You make it to the end of the passage"),
                   ("Un verset vous échappe devant tout le monde", "A verse escapes you in front of everyone")),
    "law": (("Les maîtres font noter votre réponse", "The masters have your answer written down"),
            ("Vous tranchez le cas avec assurance", "You settle the case with confidence"),
            ("Votre réponse se tient", "Your answer holds up"),
            ("Vous vous contredisez", "You contradict yourself")),
    "munazara": (("Votre adversaire reconnaît sa défaite à voix haute", "Your opponent admits defeat aloud"),
                 ("Vous menez le débat du début à la fin", "You lead the debate from beginning to end"),
                 ("Vous tenez tête à votre adversaire", "You hold your own"),
                 ("Votre adversaire vous réduit au silence", "Your opponent reduces you to silence")),
    "riding": (("Cheval et cavalier ne font plus qu'un", "Horse and rider are as one"),
               ("Vous replantez la lance au grand galop", "You plant the lance again at full gallop"),
               ("Vous finissez le parcours en selle", "You finish the course in the saddle"),
               ("Vous roulez dans la poussière", "You tumble into the dust")),
    "archery": (("Votre dernière flèche fend la précédente", "Your last arrow splits the one before"),
                ("Presque toutes vos flèches touchent au cœur", "Nearly all your arrows strike the heart"),
                ("Vos flèches touchent la cible", "Your arrows hit the target"),
                ("Vos flèches se perdent dans le sable", "Your arrows are lost in the sand")),
    "command": (("Vos cavaliers enveloppent l'ennemi en un seul mouvement", "Your riders envelop the enemy in a single movement"),
                ("Votre troupe garde ses rangs et prend la colline", "Your troop keeps its ranks and takes the hill"),
                ("Vous tenez votre position", "You hold your position"),
                ("Votre escadron se disperse", "Your squadron scatters")),
    "final": (("Personne n'ose plus parler après vous", "Nobody dares speak after you"),
              ("Vous dominez l'épreuve finale", "You dominate the final trial"),
              ("Vous sortez de l'épreuve la tête haute", "You leave the trial with your head high"),
              ("L'enjeu vous écrase", "The stakes crush you")),
}


def ind(text, n):
    text = text.strip("\n")
    return "".join(("\t" * n + ln if ln.strip() else "") + "\n" for ln in text.split("\n"))


def duel(test, mode, skills, bonus):
    """Copie de imperial_examination_exam_duel_effect, avec nos épreuves et trois façons de les passer."""
    o = [f"""{NS}_duel_{test}_{mode}_effect = {{
	if = {{
		limit = {{ has_variable = has_exam_advantage }}
		if = {{
			limit = {{ var:has_exam_advantage >= 2 }}
			custom_tooltip = imperial_examination.has_increased_advantage.tt
		}}
		else = {{ custom_tooltip = imperial_examination.has_advantage.tt }}
	}}
	duel = {{
		{"skills = { " + skills + " }" if " " in skills else "skill = " + skills}
		value = oumma_exam_duel_difficulty
"""]
    for (out, toast, val), w in zip(OUTCOMES, MODES[mode]):
        if not w:
            continue
        good = out != "failure"
        o.append(f"\t\t{w} = {{\n\t\t\tcompare_modifier = {{\n\t\t\t\tvalue = scope:duel_value\n\t\t\t\tmultiplier = {'3.5' if good else '-3.5'}\n\t\t\t\tmin = -49\n\t\t\t}}\n")
        if good:
            for trig, add in bonus:
                a = add if out != "success" else 0
                if a:
                    o.append(f"\t\t\tmodifier = {{\n\t\t\t\t{trig}\n\t\t\t\tadd = {a}\n\t\t\t}}\n")
            # L'isnad : un maître du dernier degré derrière soi
            o.append("\t\t\tmodifier = {\n\t\t\t\tvar:oumma_exam_master ?= { OR = { has_trait = oumma_mujtahid has_trait = oumma_ustadh } }\n\t\t\t\tadd = 5\n\t\t\t}\n")
            o.append("\t\t\tmodifier = {\n\t\t\t\thas_variable = has_exam_advantage\n\t\t\t\tfactor = oumma_exam_advantage_mult\n\t\t\t}\n")
        o.append(f"""			min = {MINS[out]}
			desc = {NS}.duel.{test}.{out}
			custom_tooltip = imperial_examination.score.{out}.tt
			send_interface_toast = {{
				type = {toast}
				title = imperial_examination.duel.{out}.t
				desc = {NS}.duel.{test}.{out}
				left_icon = root
			}}
			hidden_effect = {{
				{NS}_add_score_effect = {{ TEST = {test} VALUE = {val} }}
""")
        if out == "critical_success":
            o.append(f"""				add_prestige = miniscule_prestige_gain
				add_stress = minor_stress_impact_loss
				scope:activity = {{
					add_activity_log_entry = {{
						key = {NS}_ace_{test}_log
						tags = {{ good }}
						score = 50
						character = root
					}}
				}}
""")
            if test == "recitation":
                o.append("\t\t\t\tset_variable = oumma_exam_recitation_perfect\n")
        if out == "failure" and mode == "bold":
            o.append("\t\t\t\tadd_stress = minor_stress_gain\n")
        if out == "failure" and test == "riding" and mode == "bold":
            o.append("\t\t\t\trandom = {\n\t\t\t\t\tchance = 15\n\t\t\t\t\tincrease_wounds_effect = { REASON = fight }\n\t\t\t\t}\n")
        o.append("\t\t\t}\n\t\t}\n")
    o.append("\t}\n}\n\n")
    return "".join(o)


TRIGGERS = """
# Un candidat proche de la famille ou de la cour de root
oumma_exam_is_mine_trigger = {
	is_ai = yes
	OR = {
		is_close_or_extended_family_of = root
		court_owner ?= root
	}
}
"""

HELPERS = """# Le maître et le candidat mis en scène
oumma_exam_fetch_examiner_effect = {
	scope:activity = {
		random_guest_subset = {
			name = imperial_examiners
			limit = { is_ai = yes this != root is_alive = yes }
			save_scope_as = examiner
		}
	}
}

oumma_exam_fetch_entrant_effect = {
	scope:activity = {
		random_guest_subset = {
			name = entrants
			limit = { is_ai = yes this != root is_alive = yes }
			weight = {
				base = 1
				modifier = { add = 5 is_in_guest_subset = { name = oumma_scoreboard } }
				modifier = { factor = 0.1 has_character_flag = oumma_exam_met }
			}
			save_scope_as = entrant
		}
	}
	scope:entrant ?= { add_character_flag = oumma_exam_met }
}

oumma_exam_fetch_relative_effect = {
	scope:activity = {
		random_guest_subset = {
			name = entrants
			limit = { oumma_exam_is_mine_trigger = yes }
			weight = {
				base = 1
				modifier = { add = 10 is_close_family_of = root }
			}
			save_scope_as = relative
		}
	}
}

# Points : score du tableau vanilla, et meilleure épreuve pour le trait de commandant
oumma_exam_add_score_effect = {
	if = {
		limit = { has_variable = imperial_examination_score }
		change_variable = { name = imperial_examination_score add = $VALUE$ }
	}
	else = { set_variable = { name = imperial_examination_score value = $VALUE$ } }
	if = {
		limit = { NOT = { has_variable = oumma_exam_best_points } }
		set_variable = { name = oumma_exam_best_points value = 0 }
	}
	if = {
		limit = { var:oumma_exam_best_points < $VALUE$ }
		set_variable = { name = oumma_exam_best_points value = $VALUE$ }
		set_variable = { name = oumma_exam_best_test value = flag:$TEST$ }
	}
}

# Tricher : 85 % de réussite, 60 % devant des maîtres redoutés (90 % dans le jeu de base)
oumma_exam_cheat_effect = {
	custom_tooltip = imperial_examination.cheat_spent.tt
	random_list = {
		85 = {
			desc = imperial_examination.cheat.success.desc
			custom_tooltip = imperial_examination.cheat.success.tt
			modifier = {
				scope:activity = { oumma_exam_is_severe_trigger = yes }
				add = -25
			}
			hidden_effect = {
				oumma_exam_add_score_effect = { TEST = $TEST$ VALUE = imperial_examination_cheat_value }
				add_character_flag = oumma_exam_cheated
			}
			send_interface_toast = {
				type = event_toast_text_good
				title = imperial_examination.duel.success.t
				desc = imperial_examination.cheat.success.desc
				left_icon = root
			}
		}
		15 = {
			desc = imperial_examination.cheat.failure.desc
			modifier = {
				scope:activity = { oumma_exam_is_severe_trigger = yes }
				add = 25
			}
			hidden_effect = {
				set_variable = been_caught_cheating
				set_variable = been_caught_cheating_longterm
			}
			add_prestige = medium_prestige_loss
			stress_and_fulfillment_impact = { base = major_stress_impact_gain }
			trigger_event = oumma_exam.0140
		}
	}
}

"""


class Ev:
    def __init__(self, L):
        self.L = L
        self.out = []

    def text(self, key, v):
        """v = (fr, en) ou {"ilm": (fr, en), "furu": (fr, en)}. Renvoie le bloc desc."""
        if isinstance(v, tuple):
            self.L.add(key, v[0], v[1])
            return key
        self.L.add(key + ".ilm", *v["ilm"])
        self.L.add(key + ".furu", *v["furu"])
        return f"""{{
		first_valid = {{
			triggered_desc = {{
				trigger = {{ {IS_ILM} }}
				desc = {key}.ilm
			}}
			desc = {key}.furu
		}}
	}}"""

    def add(self, n, title, desc, left, options, right=None, center=None, lower=None, trigger=None, immediate=None,
            after=None, cooldown=True, extra_desc=None, bg=None, kind="activity_event"):
        """options : (texte, effets, base IA[, corps ai_chance[, trigger]])"""
        k = f"{NS}.{n:04d}"
        t = self.text(k + ".t", title)
        d = self.text(k + ".desc", desc)
        if extra_desc:
            rows = ""
            for i, (trig, txt) in enumerate(extra_desc):
                self.L.add(f"{k}.desc_{i}", *txt)
                rows += f"\t\t\ttriggered_desc = {{\n\t\t\t\ttrigger = {{ {trig} }}\n\t\t\t\tdesc = {k}.desc_{i}\n\t\t\t}}\n"
            inner = f"\t\tdesc = {d}\n" if isinstance(desc, tuple) else "\t\t" + d[1:-1].strip() + "\n"
            d = "{\n" + inner + "\t\tfirst_valid = {\n" + rows + "\t\t}\n\t}"
        if bg:
            back = f"\toverride_background = {{ reference = {bg} }}\n"
        else:
            back = f"""	override_background = {{
		trigger = {{ {IS_ILM} }}
		reference = bp2_university
	}}
	override_background = {{
		trigger = {{ {IS_FURU} }}
		reference = ep2_tournament
	}}
"""
        o = [f"{k} = {{\n\ttype = {kind}\n\ttitle = {t}\n\tdesc = {d}\n\ttheme = imperial_examination\n{back}"]
        for pos, p in (("left", left), ("center", center), ("right", right), ("lower_right", lower)):
            if p:
                who, anim = p
                an = (f"\t\tanimation = {anim}\n" if isinstance(anim, str) else
                      f"\t\ttriggered_animation = {{\n\t\t\ttrigger = {{ {IS_ILM} }}\n\t\t\tanimation = {anim[0]}\n\t\t}}\n\t\tanimation = {anim[1]}\n")
                o.append(f"\t{pos}_portrait = {{\n\t\tcharacter = {who}\n{an}\t}}\n")
        if cooldown:
            o.append("\tcooldown = { months = 8 }\n")
        if trigger:
            o.append("\ttrigger = {\n" + ind(trigger, 2) + "\t}\n")
        if immediate:
            o.append("\timmediate = {\n" + ind(immediate, 2) + "\t}\n")
        for i, op in enumerate(options):
            txt, eff, base = op[:3]
            ai = op[3] if len(op) > 3 else ""
            trig = op[4] if len(op) > 4 else ""
            name = self.text(f"{k}.{chr(97 + i)}", txt) if isinstance(txt, tuple) else txt
            o.append(f"\toption = {{\n\t\tname = {name}\n")
            if trig:
                o.append("\t\ttrigger = {\n" + ind(trig, 3) + "\t\t}\n")
            o.append(ind(eff, 2) if eff else "")
            o.append(f"\t\tai_chance = {{\n\t\t\tbase = {base}\n" + (ind(ai, 3) if ai else "") + "\t\t}\n\t}\n")
        if after:
            o.append("\tafter = {\n" + ind(after, 2) + "\t}\n")
        o.append("}\n\n")
        # Un hôte sans légitimité (tribal, comte étranger) : add_legitimacy serait refusé
        self.out.append(re.sub(r"^(\t*)(add_legitimacy = \w+)$",
                               r"\1if = {\n\1\tlimit = { has_legitimacy = yes }\n\1\t\2\n\1}", "".join(o), flags=re.M))


def opening(e):
    e.add(1, {"ilm": ("Devant la porte de la madrasa", "At the Gate of the Madrasa"), "furu": ("Au bord du maydân", "At the Edge of the Maydan")},
          {"ilm": ("La cour est pleine d'étudiants venus de partout. Certains récitent tout bas, d'autres comptent leurs dernières pièces. Au fond, les maîtres préparent leurs questions. J'ai travaillé des années pour ce moment.",
                   "The courtyard is full of students from everywhere. Some recite under their breath, others count their last coins. At the back, the masters prepare their questions. I have worked years for this moment."),
           "furu": ("Les chevaux piaffent, les arcs sont tendus. Autour du maydân, on parie déjà sur les favoris. Les maîtres d'armes nous regardent passer sans un mot. J'ai travaillé des années pour ce moment.",
                    "Horses paw the ground, bows are strung. Around the maydan, people already bet on the favorites. The masters-at-arms watch us pass without a word. I have worked years for this moment.")},
          ("root", ("holding_scrolls", "inspect_weapon")), [
              (("Je ne devrai ma réussite qu'à moi-même.", "I shall owe my success to nobody but myself."),
               "add_piety = minor_piety_gain\nadd_character_flag = exam_perform_intent\n", 100, "ai_value_modifier = { ai_honor = 1 }"),
              (("Je réussirai, par tous les moyens.", "I will succeed, by any means."),
               "custom_tooltip = oumma_exam.0001.b.tt\nadd_character_flag = exam_cheat_intent\nstress_and_fulfillment_impact = {\n\tjust = medium_stress_impact_gain\n\thonest = medium_stress_impact_gain\n}\n",
               60, "ai_value_modifier = { ai_honor = -1 }\nmodifier = { factor = 0 OR = { has_trait = just has_trait = honest } }"),
              (("Qu'on m'entende : je serai le premier !", "Let everyone hear: I shall be the first!"),
               "custom_tooltip = oumma_exam.0001.c.tt\nadd_character_flag = exam_perform_intent\nadd_character_flag = oumma_exam_wager\nstress_and_fulfillment_impact = {\n\tshy = medium_stress_impact_gain\n\thumble = minor_stress_impact_gain\n\tarrogant = minor_stress_impact_loss\n}\n",
               20, "ai_value_modifier = { ai_boldness = 0.5 }"),
          ], right=("scope:examiner", "personality_rational"), immediate=FETCH_EX, cooldown=False)
    e.L.add("oumma_exam.0001.b.tt", "Vous aurez des occasions de tricher avant les épreuves", "You will find chances to cheat before the trials")
    e.L.add("oumma_exam.0001.c.tt", "Beaucoup de [prestige|E] en cas de réussite, autant de perdu en cas d'échec", "Much [prestige|E] if you pass, as much lost if you fail")
    e.add(2, {"ilm": ("J'ouvre le majlis", "I Open the Majlis"), "furu": ("J'ouvre l'épreuve", "I Open the Trial")},
          {"ilm": ("Les maîtres ont pris place sur leurs tapis, les étudiants se serrent devant eux. Quand je me lève, le silence se fait. On attend de moi que je donne le ton de ces journées.",
                   "The masters have taken their places on their rugs, the students crowd before them. When I rise, silence falls. They expect me to set the tone for these days."),
           "furu": ("Les maîtres d'armes se tiennent à l'ombre des tentes, les cavaliers attendent en ligne. Quand je me lève, le silence se fait. On attend de moi que je donne le ton de ces journées.",
                    "The masters-at-arms stand in the shade of the tents, the riders wait in line. When I rise, silence falls. They expect me to set the tone for these days.")},
          ("root", "personality_honorable"), [
              (("Que les maîtres jugent sans craindre personne, pas même moi.", "Let the masters judge without fear of anyone, not even me."),
               "add_legitimacy = miniscule_legitimacy_gain\nscope:activity = {\n\tevery_guest_subset = {\n\t\tname = imperial_examiners\n\t\tcustom = oumma_exam_every_examiner\n\t\tadd_opinion = { target = root modifier = respect_opinion opinion = 15 }\n\t}\n}\nstress_and_fulfillment_impact = { arbitrary = minor_stress_impact_gain }\n",
               100, "ai_value_modifier = { ai_honor = 0.5 }"),
              (("Qu'on nourrisse et loge les candidats pauvres !", "Feed and lodge the poor candidates!"),
               "remove_short_term_gold = minor_gold_value\nadd_piety = minor_piety_gain\nscope:activity = {\n\tevery_guest_subset = {\n\t\tname = entrants\n\t\tlimit = { this != root }\n\t\tcustom = oumma_exam_every_entrant\n\t\tadd_opinion = { target = root modifier = grateful_opinion opinion = 15 }\n\t}\n}\nstress_and_fulfillment_impact = {\n\tgreedy = medium_stress_impact_gain\n\tgenerous = medium_stress_impact_loss\n\tcompassionate = minor_stress_impact_loss\n}\n",
               60, "ai_value_modifier = { ai_compassion = 0.5 ai_greed = -0.5 }\nmodifier = { factor = 0 short_term_gold < medium_gold_value }"),
              (("Impressionnez-moi. Je n'oublie ni les meilleurs ni les pires.", "Impress me. I forget neither the best nor the worst."),
               "add_prestige = minor_prestige_gain\nadd_dread = minor_dread_gain\n", 40, "ai_value_modifier = { ai_vengefulness = 0.5 }"),
          ], right=("scope:examiner", "acknowledging"), immediate=FETCH_EX, cooldown=False)
    e.L.add("oumma_exam_every_examiner", "Tous les maîtres présents", "All masters present")
    e.L.add("oumma_exam_every_entrant", "Tous les candidats", "All candidates")
    e.add(3, ("On m'a demandé de juger", "I Was Asked to Judge"),
          {"ilm": ("On me donne une place parmi les maîtres. De mes questions dépendront des carrières, des fortunes, et peut-être la justice de villes entières.",
                   "I am given a place among the masters. Careers, fortunes, and perhaps the justice of whole cities will depend on my questions."),
           "furu": ("On me donne une place parmi les maîtres d'armes. Ceux que je laisserai passer mèneront un jour des hommes à la mort ou à la victoire.",
                    "I am given a place among the masters-at-arms. Those I let through will one day lead men to death or victory.")},
          ("root", "happy_teacher"), [
              (("Je jugerai chacun selon ce qu'il sait.", "I will judge each by what they know."), "add_piety = minor_piety_gain\n", 100, "ai_value_modifier = { ai_honor = 1 }"),
              (("Les familles généreuses sauront me trouver.", "Generous families will know where to find me."),
               "custom_tooltip = oumma_exam.0003.b.tt\nadd_character_flag = oumma_exam_for_sale\nstress_and_fulfillment_impact = {\n\tjust = medium_stress_impact_gain\n\thonest = minor_stress_impact_gain\n\tgreedy = minor_stress_impact_loss\n}\n",
               40, "ai_value_modifier = { ai_greed = 1 ai_honor = -1 }"),
          ], right=("scope:host", "personality_honorable"), cooldown=False)
    e.L.add("oumma_exam.0003.b.tt", "On viendra plus souvent vous offrir de l'or", "You will be offered gold more often")
    e.add(4, ("Parmi la foule", "Among the Crowd"),
          {"ilm": ("Marchands, juristes et curieux se pressent sous les arcades. On se montre les favoris du doigt, on discute déjà des questions.",
                   "Merchants, jurists and onlookers press under the arches. People point out the favorites and already argue about the questions."),
           "furu": ("Marchands, soldats et curieux se pressent autour du maydân. On se montre les favoris du doigt, l'argent des paris change déjà de mains.",
                    "Merchants, soldiers and onlookers press around the maydan. People point out the favorites, and betting money already changes hands.")},
          ("root", "admiration"), [
              (("Bonne chance, [relative.GetFirstName]. Je suis là.", "Good luck, [relative.GetFirstName]. I am here."),
               "custom_tooltip = oumma_exam.0004.a.tt\nscope:relative = {\n\timperial_examination_adjust_advantage_variable_effect = yes\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 10 }\n}\n",
               100, "", "exists = scope:relative"),
              (("Voyons ce que vaut cette nouvelle génération.", "Let us see what this new generation is worth."),
               "add_prestige = miniscule_prestige_gain\n", 60),
          ], right=("scope:relative", "happiness"), immediate="oumma_exam_fetch_relative_effect = yes\n", cooldown=False)
    e.L.add("oumma_exam.0004.a.tt", "[relative.GetShortUIName|U] gagne un avantage", "[relative.GetShortUIName|U] gains an advantage")


def assembly(e):
    e.L.add("oumma_exam.0010.a.tt", "[entrant.GetShortUIName|U] gagne un avantage pour ses épreuves", "[entrant.GetShortUIName|U] gains an advantage in the trials")
    # Hôte
    e.add(10, ("L'élève sans fortune", "The Penniless Student"),
          {"ilm": ("[entrant.GetFirstName] dort dans la cour, un manuscrit pour oreiller. Les maîtres me disent n'avoir jamais entendu une telle mémoire ; mais sans repas ni lampe, elle ne servira à rien.",
                   "[entrant.GetFirstName] sleeps in the courtyard with a manuscript for a pillow. The masters tell me they have never heard such a memory; but without food or lamp, it will be of no use."),
           "furu": ("[entrant.GetFirstName] monte une bête de labour et tire mieux que les fils d'émirs. Les maîtres d'armes en parlent à voix basse. Avec un vrai cheval, qui sait ?",
                    "[entrant.GetFirstName] rides a plow horse and shoots better than the sons of emirs. The masters-at-arms speak of it in low voices. With a real horse, who knows?")},
          ("root", "interested"), [
              (("Qu'on lui donne tout ce qui lui manque.", "Give them everything they lack."),
               "remove_short_term_gold = minor_gold_value\ncustom_tooltip = oumma_exam.0010.a.tt\nscope:entrant = {\n\timperial_examination_adjust_advantage_variable_effect = yes\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n}\nstress_and_fulfillment_impact = {\n\tcompassionate = minor_stress_impact_loss\n\tgreedy = minor_stress_impact_gain\n}\n",
               60, "ai_value_modifier = { ai_compassion = 0.5 }\nmodifier = { factor = 0 short_term_gold < medium_gold_value }"),
              (("Ce talent finira à ma cour, diplôme ou non.", "This talent will end up at my court, diploma or not."),
               "add_courtier = scope:entrant\nadd_prestige = minor_prestige_loss\n",
               40, "", "scope:entrant = { is_pool_character = yes is_lowborn = yes }"),
              (("La pauvreté est aussi une épreuve.", "Poverty is a trial too."), "add_piety = miniscule_piety_gain\n", 40),
          ], right=("scope:entrant", ("reading", "bow_idle")),
          trigger=f"{HOST}\nscope:activity = {{ any_guest_subset = {{ name = entrants is_ai = yes is_lowborn = yes }} }}",
          immediate="""scope:activity = {
	ordered_guest_subset = {
		name = entrants
		limit = { is_ai = yes is_lowborn = yes }
		order_by = oumma_exam_aptitude
		save_scope_as = entrant
	}
}
""")
    e.add(11, ("Une inscription contestée", "A Disputed Enrolment"),
          {"ilm": ("[examiner.GetFirstName] refuse d'inscrire [entrant.GetFirstName] : « Qui est son maître ? De qui tient-il ce qu'il sait ? Un savoir sans chaîne n'est que du bruit. » Le candidat réclame mon arbitrage.",
                   "[examiner.GetFirstName] refuses to enroll [entrant.GetFirstName]: \"Who was the master? From whom comes this knowledge? Learning without a chain is mere noise.\" The candidate asks for my ruling."),
           "furu": ("[examiner.GetFirstName] refuse d'inscrire [entrant.GetFirstName] : « Qui l'a formé ? Je n'enverrai pas sur le maydân un inconnu qui blessera les autres. » Le candidat réclame mon arbitrage.",
                    "[examiner.GetFirstName] refuses to enroll [entrant.GetFirstName]: \"Who trained this one? I will not send onto the maydan a stranger who will injure others.\" The candidate asks for my ruling.")},
          ("root", "personality_rational"), [
              (("La porte est ouverte à tous. Inscrivez-le.", "The door is open to all. Enrol them."),
               "scope:entrant = { add_opinion = { target = root modifier = grateful_opinion opinion = 30 } }\nscope:examiner = { add_opinion = { target = root modifier = annoyed_opinion opinion = -20 } }\nstress_and_fulfillment_impact = { compassionate = minor_stress_impact_loss }\n",
               60, "ai_value_modifier = { ai_compassion = 0.5 }"),
              (("Le maître a raison : qu'il rentre chez lui.", "The master is right: send them home."),
               "scope:entrant = {\n\toumma_exam_expel_effect = yes\n\tadd_opinion = { target = root modifier = disappointed_opinion opinion = -30 }\n}\nscope:examiner = { add_opinion = { target = root modifier = respect_opinion opinion = 20 } }\nadd_piety = minor_piety_gain\n",
               40),
              (("Je l'interrogerai moi-même, ici et maintenant.", "I will question them myself, here and now."),
               """duel = {
	skills = { learning martial }
	target = scope:entrant
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0011.c.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0011.c.success
			left_icon = root
			right_icon = scope:entrant
			add_prestige = medium_prestige_gain
			scope:entrant = { add_opinion = { target = root modifier = respect_opinion opinion = 20 } }
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0011.c.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0011.c.failure
			left_icon = root
			right_icon = scope:entrant
			add_prestige = minor_prestige_loss
			scope:entrant = { imperial_examination_adjust_advantage_variable_effect = yes }
		}
	}
}
""", 30),
          ], right=("scope:examiner", "disapproval"), lower=("scope:entrant", "beg"),
          trigger=f"{HOST}\n{ANY_EXAMINER}\n{ANY_ENTRANT}", immediate=FETCH_EX + FETCH_EN)
    e.L.add("oumma_exam.0011.c.success", "Vos questions impressionnent toute l'assemblée", "Your questions impress the whole assembly")
    e.L.add("oumma_exam.0011.c.failure", "Le candidat vous en remontre devant tous", "The candidate outshines you before everyone")
    # Candidat
    e.add(20, ("Un rival à ma mesure", "A Rival of My Measure"),
          {"ilm": ("[entrant.GetFirstName] récite de mémoire des chapitres que je lis encore avec le doigt. Nos regards se croisent : nous avons compris tous deux que l'autre serait difficile à battre.",
                   "[entrant.GetFirstName] recites from memory chapters I still read with my finger. Our eyes meet: we have both understood that the other will be hard to beat."),
           "furu": ("[entrant.GetFirstName] change de monture en pleine course, sans toucher terre. Nos regards se croisent : nous avons compris tous deux que l'autre serait difficile à battre.",
                    "[entrant.GetFirstName] changes mounts mid-gallop without touching the ground. Our eyes meet: we have both understood that the other will be hard to beat.")},
          ("root", "personality_bold"), [
              (("Travaillons ensemble : nous irons plus loin à deux.", "Let us work together: two will go further."),
               ADV + "scope:entrant = { imperial_examination_adjust_advantage_variable_effect = yes }\nprogress_towards_friend_effect = {\n\tCHARACTER = scope:entrant\n\tREASON = friend_bonded_over_exam_jitters\n\tOPINION = default_friend_opinion\n}\n",
               60, "ai_value_modifier = { ai_sociability = 0.5 }"),
              (("Je vais lui faire perdre son assurance.", "I will shake that confidence."),
               """duel = {
	skills = { intrigue diplomacy }
	target = scope:entrant
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0020.b.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0020.b.success
			left_icon = root
			right_icon = scope:entrant
			imperial_examination_adjust_advantage_variable_effect = yes
			scope:entrant = { add_stress = medium_stress_gain }
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0020.b.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0020.b.failure
			left_icon = root
			right_icon = scope:entrant
			add_stress = minor_stress_gain
			scope:entrant = { imperial_examination_adjust_advantage_variable_effect = yes }
		}
	}
}
progress_towards_rival_effect = {
	CHARACTER = scope:entrant
	REASON = rival_accused_cheater
	OPINION = default_rival_opinion
}
""", 30, "ai_value_modifier = { ai_honor = -0.5 }"),
              (("Que le meilleur gagne.", "May the best one win."), "add_prestige = miniscule_prestige_gain\n", 60),
          ], right=("scope:entrant", ("reading", "personality_bold")), trigger=f"{ENTRANT}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.L.add("oumma_exam.0020.b.success", "Votre rival perd ses moyens", "Your rival loses their nerve")
    e.L.add("oumma_exam.0020.b.failure", "Votre rival se moque de vous", "Your rival laughs at you")
    e.add(21, {"ilm": ("« De qui tiens-tu ton savoir ? »", "\"From Whom Is Your Learning?\""), "furu": ("« Qui t'a appris à monter ? »", "\"Who Taught You to Ride?\"")},
          {"ilm": ("Avant toute question, [examiner.GetFirstName] veut entendre mon isnad : le nom de mon maître, celui de son maître, et ainsi de suite jusqu'aux anciens. C'est par cette chaîne que passe tout le savoir de l'Oumma.",
                   "Before any question, [examiner.GetFirstName] wants to hear my isnad: my master's name, their master's name, and so on back to the ancients. All the learning of the Ummah passes through this chain."),
           "furu": ("[examiner.GetFirstName] tourne autour de mon cheval, vérifie la sangle, l'arc, le tranchant. Puis il veut savoir de quel maître je tiens mon art, et de qui ce maître tenait le sien.",
                    "[examiner.GetFirstName] walks around my horse, checks the girth, the bow, the edge. Then comes the question: from which master do I hold my art, and from whom did that master hold it?")},
          ("root", "personality_honorable"), [
              (("Mon maître est [exam_master.GetShortUIName], et je connais toute la chaîne.", "My master is [exam_master.GetShortUIName], and I know the whole chain."),
               ADV + "if = {\n\tlimit = { scope:exam_master = { is_alive = yes } }\n\tscope:exam_master = { add_prestige = minor_prestige_gain }\n}\n", 200, "", "exists = scope:exam_master"),
              (("Je dirai la vérité : mon maître n'était pas célèbre.", "I will tell the truth: my master was not famous."),
               "add_piety = minor_piety_gain\nscope:examiner = { add_opinion = { target = root modifier = respect_opinion opinion = 15 } }\nstress_and_fulfillment_impact = { honest = minor_stress_impact_loss }\n",
               60, "ai_value_modifier = { ai_honor = 0.5 }", "NOT = { exists = scope:exam_master }"),
              (("Je peux citer un nom prestigieux... personne ne vérifiera.", "I can cite a famous name... nobody will check."),
               """duel = {
	skill = intrigue
	target = scope:examiner
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0021.c.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0021.c.success
			left_icon = root
			right_icon = scope:examiner
			imperial_examination_adjust_advantage_variable_effect = yes
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0021.c.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0021.c.failure
			left_icon = root
			right_icon = scope:examiner
			add_prestige = medium_prestige_loss
			scope:examiner = { add_opinion = { target = root modifier = disappointed_opinion opinion = -20 } }
		}
	}
}
stress_and_fulfillment_impact = { honest = medium_stress_impact_gain }
""", 30, "ai_value_modifier = { ai_honor = -1 }"),
          ], right=("scope:examiner", "personality_rational"), trigger=f"{ENTRANT}\n{ANY_EXAMINER}",
          immediate=FETCH_EX + "var:oumma_exam_master ?= { save_scope_as = exam_master }\n")
    e.L.add("oumma_exam.0021.c.success", "Le maître hoche la tête, impressionné", "The master nods, impressed")
    e.L.add("oumma_exam.0021.c.failure", "Le maître connaissait très bien cet homme", "The master knew that man very well")
    e.add(22, ("La ville déborde", "The City Overflows"),
          ("Plus une chambre dans tout le caravansérail. Les candidats s'entassent à six par pièce, on tousse, on ronfle, on se dispute. Impossible de réviser ici.",
           "Not a room left in the whole caravanserai. Candidates crowd six to a chamber, coughing, snoring, arguing. No way to prepare here."),
          ("root", "worry"), [
              (("L'aubergiste trouvera une chambre pour ma bourse.", "The innkeeper will find a room for my purse."),
               "remove_short_term_gold = minor_gold_value\nadd_stress = minor_stress_loss\n" + ADV, 40, "modifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= minor_gold_value"),
              (("Je dormirai à la mosquée.", "I will sleep in the mosque."),
               "add_piety = minor_piety_gain\nstress_and_fulfillment_impact = {\n\tbase = minor_stress_impact_gain\n\tzealous = medium_stress_impact_loss\n}\n", 60),
              (("Partageons ma chambre et nos repas.", "Let us share my room and our meals."),
               "stress_and_fulfillment_impact = {\n\tbase = minor_stress_impact_gain\n\tgregarious = medium_stress_impact_loss\n\tshy = minor_stress_impact_gain\n}\nprogress_towards_friend_effect = {\n\tCHARACTER = scope:entrant\n\tREASON = friend_bonded_over_exam_jitters\n\tOPINION = default_friend_opinion\n}\n",
               50, "ai_value_modifier = { ai_sociability = 0.5 }"),
          ], right=("scope:entrant", "boredom"), trigger=f"{ENTRANT}\n{ANY_ENTRANT}", immediate=FETCH_EN, bg="market")
    # Maître
    e.add(30, ("Une mémoire à sauver", "A Gift Worth Saving"),
          {"ilm": ("[entrant.GetFirstName] me demande la permission de recopier mes livres pendant la nuit : il n'a jamais pu en acheter un seul.",
                   "[entrant.GetFirstName] asks my permission to copy my books at night: they never could buy a single one."),
           "furu": ("[entrant.GetFirstName] me demande si je voudrais corriger sa garde, le soir, après les autres. Il n'a jamais eu de vrai maître.",
                    "[entrant.GetFirstName] asks whether I would correct their guard, in the evening, after the others. They never had a real master.")},
          ("root", "happy_teacher"), [
              (("Viens après la dernière prière.", "Come after the last prayer."),
               "scope:entrant = {\n\timperial_examination_adjust_advantage_variable_effect = yes\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 30 }\n}\nadd_piety = minor_piety_gain\nadd_stress = minor_stress_gain\n",
               80, "ai_value_modifier = { ai_compassion = 0.5 }"),
              (("Un juge n'aide personne avant les épreuves.", "A judge helps nobody before the trials."),
               "add_prestige = minor_prestige_gain\nstress_and_fulfillment_impact = { compassionate = minor_stress_impact_gain }\n", 60),
          ], right=("scope:entrant", "beg"), trigger=f"{EXAMINER}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.add(31, ("Deux écoles, deux réponses", "Two Schools, Two Answers"),
          {"ilm": ("[examiner.GetFirstName] et moi ne sommes d'accord sur rien : lui juge d'après la lettre des textes, moi d'après l'intention. Les étudiants nous écoutent, bouche bée. Celui qui l'emportera fixera la façon de noter.",
                   "[examiner.GetFirstName] and I agree on nothing: one of us judges by the letter of the texts, the other by their intent. The students listen, open-mouthed. Whoever prevails will set how marks are given."),
           "furu": ("[examiner.GetFirstName] et moi ne sommes d'accord sur rien : l'un juge la force, l'autre la maîtrise. Les cavaliers nous écoutent. Celui qui l'emportera fixera la façon de noter.",
                    "[examiner.GetFirstName] and I agree on nothing: one of us judges strength, the other control. The riders listen. Whoever prevails will set how marks are given.")},
          ("root", "debating"), [
              (("Je défendrai mon école jusqu'au bout.", "I will defend my school to the end."),
               """duel = {
	skills = { learning martial }
	target = scope:examiner
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0031.a.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0031.a.success
			left_icon = root
			right_icon = scope:examiner
			add_prestige = medium_prestige_gain
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0031.a.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0031.a.failure
			left_icon = root
			right_icon = scope:examiner
			add_prestige = minor_prestige_loss
		}
	}
}
""", 60, "ai_value_modifier = { ai_boldness = 0.5 }"),
              (("La divergence des savants est une miséricorde.", "The disagreement of scholars is a mercy."),
               "add_piety = minor_piety_gain\nscope:examiner = { add_opinion = { target = root modifier = respect_opinion opinion = 20 } }\n", 60),
          ], right=("scope:examiner", "debating"), trigger=f"{EXAMINER}\n{ANY_EXAMINER}", immediate=FETCH_EX)
    e.L.add("oumma_exam.0031.a.success", "L'assemblée se range à votre avis", "The assembly sides with you")
    e.L.add("oumma_exam.0031.a.failure", "L'assemblée donne raison à l'autre maître", "The assembly sides with the other master")
    # Famille
    mine = "scope:activity = { any_guest_subset = { name = entrants oumma_exam_is_mine_trigger = yes } }"
    e.add(40, ("Un maître a remarqué l'un des miens", "A Master Has Noticed One of Mine"),
          ("[examiner.GetFirstName] s'arrête près de moi : « [relative.GetFirstName] a de grandes qualités. Dommage que tant de bons candidats se présentent cette année... » Il laisse sa phrase en suspens et regarde mes bagues.",
           "[examiner.GetFirstName] stops beside me: \"[relative.GetFirstName] has great qualities. A pity that so many good candidates came this year...\" The sentence is left hanging, eyes on my rings."),
          ("root", "personality_cynical"), [
              (("Acceptez ce modeste présent pour votre madrasa.", "Accept this modest gift for your madrasa."),
               "remove_short_term_gold = medium_gold_value\nscope:relative = {\n\tset_variable = { name = parent_has_bribed_examiner value = scope:examiner }\n}\ncustom_tooltip = oumma_exam.0040.a.tt\nstress_and_fulfillment_impact = {\n\thonest = medium_stress_impact_gain\n\tjust = medium_stress_impact_gain\n}\n",
               30, "ai_value_modifier = { ai_honor = -1 }\nmodifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
              (("Mon nom ne s'achète pas, et vos notes non plus.", "My name is not for sale, and neither are your marks."),
               "add_prestige = minor_prestige_gain\nscope:examiner = { add_opinion = { target = root modifier = annoyed_opinion opinion = -15 } }\n", 60, "ai_value_modifier = { ai_honor = 0.5 }"),
              (("Je répéterai ces mots à l'hôte.", "I shall repeat these words to the host."),
               """random_list = {
	60 = {
		desc = oumma_exam.0040.c.success
		add_prestige = medium_prestige_gain
		scope:host = { add_opinion = { target = root modifier = grateful_opinion opinion = 20 } }
		scope:examiner = { add_prestige = major_prestige_loss }
	}
	40 = {
		desc = oumma_exam.0040.c.failure
		add_prestige = medium_prestige_loss
		scope:examiner = { add_opinion = { target = root modifier = angry_opinion opinion = -40 } }
	}
}
""", 20, "ai_value_modifier = { ai_vengefulness = 0.5 }"),
          ], right=("scope:examiner", "personality_greedy"), lower=("scope:relative", "worry"),
          trigger=f"{GUEST}\nthis != scope:host\n{mine}\n{ANY_EXAMINER}", immediate=FETCH_EX + "oumma_exam_fetch_relative_effect = yes\n")
    e.L.add("oumma_exam.0040.a.tt", "[relative.GetShortUIName|U] pourra compter sur ce maître pendant une épreuve", "[relative.GetShortUIName|U] will be able to count on this master in one trial")
    e.L.add("oumma_exam.0040.c.success", "L'hôte vous croit", "The host believes you")
    e.L.add("oumma_exam.0040.c.failure", "C'est votre parole contre la sienne", "It is your word against theirs")
    e.add(41, ("Une rencontre utile", "A Useful Meeting"),
          ("À l'ombre d'une arcade, je me retrouve à partager des dattes avec [entrant.GetFirstName], qui parle bien et regarde droit. On ne sait jamais où ira celui qui n'est encore personne.",
           "In the shade of an arch, I find myself sharing dates with [entrant.GetFirstName], who speaks well and looks straight at people. One never knows how far a nobody may go."),
          ("root", "happiness"), [
              (("Souvenez-vous de moi quand vous serez quelqu'un.", "Remember me when you are someone."),
               "remove_short_term_gold = minor_gold_value\nscope:entrant = { add_opinion = { target = root modifier = grateful_opinion opinion = 30 } }\nadd_hook = { type = favor_hook target = scope:entrant }\n",
               50, "modifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= minor_gold_value\nNOT = { has_hook = scope:entrant }"),
              (("Raconte-moi ce que tu apprends.", "Tell me what you are learning."),
               "if = {\n\tlimit = { " + IS_ILM + " }\n\tadd_learning_lifestyle_xp = 150\n}\nelse = { add_martial_lifestyle_xp = 150 }\nadd_stress = minor_stress_loss\n", 60),
          ], right=("scope:entrant", "storyteller"), trigger=f"{GUEST}\n{ANY_ENTRANT}", immediate=FETCH_EN)


def preparation(e):
    # Hôte
    e.add(50, ("Sous un manteau d'emprunt", "Under a Borrowed Cloak"),
          ("On dit que Hârûn ar-Rachîd parcourait Bagdad de nuit, déguisé en marchand. Un manteau usé, un turban de travers : qui me reconnaîtrait parmi les candidats ?",
           "They say Harun al-Rashid walked Baghdad by night, dressed as a merchant. A worn cloak, a crooked turban: who would know me among the candidates?"),
          ("root", "scheme"), [
              (("Je veux entendre ce qu'ils disent quand je n'y suis pas.", "I want to hear what they say when I am not there."),
               """duel = {
	skill = intrigue
	value = decent_skill_rating
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0050.a.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0050.a.success
			left_icon = root
			add_prestige = medium_prestige_gain
			if = {
				limit = { exists = scope:cheater }
				add_hook = { type = weak_blackmail_hook_no_secret target = scope:cheater }
			}
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0050.a.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0050.a.failure
			left_icon = root
			add_prestige = minor_prestige_loss
			add_stress = minor_stress_gain
		}
	}
}
""", 60, "ai_value_modifier = { ai_boldness = 0.5 }"),
              (("Une aumône discrète à chacun, sans dire mon nom.", "A discreet gift to each, without giving my name."),
               "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n", 30, "modifier = { factor = 0 short_term_gold < medium_gold_value }"),
              (("Ma place est ici, dormons.", "My place is here; let us sleep."), "add_stress = minor_stress_loss\n", 40),
          ], trigger=HOST, bg="alley_night",
          immediate="""scope:activity = {
	random_guest_subset = {
		name = entrants
		limit = {
			is_ai = yes
			has_character_flag = exam_cheat_intent
			NOT = { root = { has_hook = prev } }
		}
		save_scope_as = cheater
	}
}
""")
    e.L.add("oumma_exam.0050.a.success", "Personne ne vous reconnaît, et les langues se délient", "Nobody recognizes you, and tongues loosen")
    e.L.add("oumma_exam.0050.a.failure", "Un marchand de soupe vous salue par votre nom", "A soup seller greets you by name")
    e.add(51, ("Un maître à vendre", "A Master for Sale"),
          ("On vient me dire que [examiner.GetFirstName] reçoit la nuit, l'un après l'autre, les candidats les plus riches. Personne ne l'accusera en public, mais tout le monde le sait.",
           "I am told that [examiner.GetFirstName] receives the richest candidates at night, one after another. Nobody will accuse in public, but everybody knows."),
          ("root", "anger"), [
              (("Qu'on le chasse devant tout le monde !", "Drive them out before everyone!"),
               "add_legitimacy = minor_legitimacy_gain\nscope:examiner = {\n\tadd_opinion = { target = root modifier = hate_opinion opinion = -50 }\n\tadd_prestige = major_prestige_loss\n\tsave_temporary_scope_as = temp_character\n\tscope:activity = { remove_from_guest_subset = { name = imperial_examiners target = scope:temp_character } }\n}\nhidden_effect = { oumma_exam_create_examiner_effect = yes }\nstress_and_fulfillment_impact = { just = medium_stress_impact_loss }\n",
               60, "ai_value_modifier = { ai_honor = 0.5 }"),
              (("Il le saura : je le tiens, désormais.", "They will learn that I now hold them."),
               "add_hook = { type = weak_blackmail_hook_no_secret target = scope:examiner }\nadd_dread = minor_dread_gain\nstress_and_fulfillment_impact = { just = medium_stress_impact_gain }\n",
               40, "", "NOT = { has_hook = scope:examiner }"),
              (("Qu'il partage avec son hôte, alors.", "Then let them share with their host."),
               "add_gold = medium_gold_value\nadd_piety = medium_piety_loss\nstress_and_fulfillment_impact = {\n\tjust = major_stress_impact_gain\n\thonest = medium_stress_impact_gain\n\tgreedy = medium_stress_impact_loss\n}\n",
               20, "ai_value_modifier = { ai_greed = 1 ai_honor = -1 }"),
          ], right=("scope:examiner", "personality_greedy"), trigger=f"{HOST}\n{ANY_EXAMINER}", immediate=FETCH_EX)
    # Candidat : tricher
    cheat = f"{ENTRANT}\nhas_character_flag = exam_cheat_intent"
    e.add(60, ("La bourse et la conscience", "The Purse and the Conscience"),
          ("[examiner.GetFirstName] vit au-dessus de ses moyens, tout le monde le sait. Je l'attends au coin d'une ruelle, une bourse sous mon manteau. Il ralentit en me voyant.",
           "[examiner.GetFirstName] lives beyond their means, everybody knows it. I wait at the corner of an alley, a purse under my cloak. The steps slow down at the sight of me."),
          ("root", "scheme"), [
              (("Pour vos œuvres, maître. Et pour mon épreuve.", "For your good works, master. And for my trial."),
               CHEAT_TT + "set_variable = { name = has_bribed_examiner value = scope:examiner }\npay_short_term_gold = {\n\ttarget = scope:examiner\n\tgold = medium_gold_value\n}\n",
               60, "modifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= medium_gold_value"),
              (("Non. Pas comme cela.", "No. Not like this."), "add_piety = minor_piety_gain\nremove_character_flag = exam_cheat_intent\nadd_character_flag = exam_perform_intent\n", 40, "ai_value_modifier = { ai_honor = 1 }"),
          ], right=("scope:examiner", "personality_greedy"), bg="alley_night",
          trigger=f"{cheat}\nNOT = {{ has_variable = has_bribed_examiner }}\n{ANY_EXAMINER}", immediate=FETCH_EX)
    e.add(61, {"ilm": ("La voix derrière la colonne", "The Voice behind the Column"), "furu": ("Le cavalier masqué", "The Masked Rider")},
          {"ilm": ("Un ancien étudiant, tombé dans la misère, me propose de se cacher derrière la colonne la plus proche et de me souffler les réponses. « Personne ne regarde les colonnes », dit-il.",
                   "A former student, fallen into poverty, offers to hide behind the nearest column and whisper me the answers. \"Nobody looks at the columns,\" they say."),
           "furu": ("Sous le casque et le voile de mailles, tous les cavaliers se ressemblent. Un mercenaire turc me propose de courir à ma place : « Tu n'auras qu'à soulever ton casque à la fin. »",
                    "Under helmet and mail veil, all riders look alike. A Turkic mercenary offers to ride in my place: \"You need only lift your helmet at the end.\"")},
          ("root", "worry"), [
              (("Marché conclu.", "We have a deal."),
               CHEAT_TT + "remove_short_term_gold = minor_gold_value\nset_variable = { name = has_exam_taker value = root }\nadd_stress = minor_stress_gain\n",
               60, "modifier = { factor = 0 short_term_gold < minor_gold_value }", "short_term_gold >= minor_gold_value"),
              (("Et si l'on me demande de recommencer seul ?", "And if they ask me to do it again alone?"), "add_stress = miniscule_stress_loss\n", 40),
          ], bg="alley_night", trigger=f"{cheat}\nNOT = {{ has_variable = has_exam_taker }}")
    e.add(62, {"ilm": ("Les questions du lendemain", "Tomorrow's Questions"), "furu": ("Les flèches du lendemain", "Tomorrow's Arrows")},
          {"ilm": ("La porte de la bibliothèque est restée entrouverte. Sur la table des maîtres, une feuille pliée : les cas de droit choisis pour l'épreuve.",
                   "The library door was left ajar. On the masters' table, a folded sheet: the legal cases chosen for the trial."),
           "furu": ("La tente des juges est vide. Les cibles sont là, et les flèches de demain, rangées par candidat. Il suffirait de déplacer une cible, d'alléger quelques pointes.",
                    "The judges' tent is empty. The targets are there, and tomorrow's arrows, sorted by candidate. Moving one target or lightening a few heads would be enough.")},
          ("root", "eavesdrop"), [
              (("Vite, avant que quelqu'un vienne.", "Quick, before someone comes."),
               """duel = {
	skill = intrigue
	value = average_skill_rating
	60 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0062.a.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0062.a.success
			left_icon = root
			custom_tooltip = imperial_examination.cheat.tt
			set_variable = { name = has_planted_answers value = root }
		}
	}
	40 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -39 }
		desc = oumma_exam.0062.a.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0062.a.failure
			left_icon = root
			add_stress = medium_stress_gain
			add_prestige = minor_prestige_loss
		}
	}
}
""", 60, "ai_value_modifier = { ai_boldness = 0.5 }"),
              (("Je referme la porte.", "I close the door."), "add_piety = minor_piety_gain\n", 40, "ai_value_modifier = { ai_honor = 1 }"),
          ], bg="study", trigger=f"{cheat}\nNOT = {{ has_variable = has_planted_answers }}")
    e.L.add("oumma_exam.0062.a.success", "Personne ne vous a vu", "Nobody saw you")
    e.L.add("oumma_exam.0062.a.failure", "Un gardien vous surprend, et vous fuyez sans rien", "A guard surprises you, and you flee with nothing")
    # Candidat : travailler
    e.add(63, ("L'huile de la lampe", "The Oil of the Lamp"),
          {"ilm": ("Tous dorment. Il me reste un chapitre, puis un autre, puis ce commentaire que personne n'a lu jusqu'au bout. Ma lampe fume, mes yeux brûlent.",
                   "Everyone sleeps. One chapter is left, then another, then that commentary nobody has read to the end. My lamp smokes, my eyes burn."),
           "furu": ("Tous dorment. Sous la lune, je recommence : galop, volte, tir. Mes doigts saignent sur la corde, mon cheval écume.",
                    "Everyone sleeps. Under the moon, I start again: gallop, turn, shot. My fingers bleed on the string, my horse foams.")},
          ("root", ("page_flipping", "inspect_weapon")), [
              (("Encore. Jusqu'à l'aube.", "Again. Until dawn."),
               ADV + "set_variable = has_stayed_up_studying\nstress_and_fulfillment_impact = {\n\tbase = medium_stress_impact_gain\n\tlazy = medium_stress_impact_gain\n\tdiligent = medium_stress_impact_loss\n}\n",
               60, "modifier = { factor = 0.2 stress_level >= 2 }"),
              (("Un esprit reposé vaut mieux qu'une page de plus.", "A rested mind is worth more than one more page."), "add_stress = minor_stress_loss\n", 50),
          ], trigger=f"{ENTRANT}\nNOT = {{ has_variable = has_stayed_up_studying }}", bg="study")
    e.add(64, ("Le cercle des compagnons", "The Circle of Companions"),
          {"ilm": ("[entrant.GetFirstName] a réuni quelques candidats : chacun explique aux autres ce qu'il sait le mieux. On manque de tout, sauf de questions.",
                   "[entrant.GetFirstName] has gathered a few candidates: each explains to the others what they know best. We lack everything except questions."),
           "furu": ("[entrant.GetFirstName] a réuni quelques cavaliers : on se charge, on se jette à terre, on rit, on recommence. Chacun montre aux autres ce qu'il sait le mieux.",
                    "[entrant.GetFirstName] has gathered a few riders: we charge, throw each other down, laugh, start again. Each shows the others what they do best.")},
          ("root", "happiness"), [
              (("J'apporte tout ce que je sais.", "I bring all that I know."),
               ADV + "set_variable = has_studied_with_friend\nscope:entrant = { imperial_examination_adjust_advantage_variable_effect = yes }\nprogress_towards_friend_effect = {\n\tCHARACTER = scope:entrant\n\tREASON = friend_bonded_over_exam_jitters\n\tOPINION = default_friend_opinion\n}\n",
               70, "ai_value_modifier = { ai_sociability = 0.5 }"),
              (("J'écoute, mais je garde mes secrets.", "I listen, but I keep my secrets."),
               ADV + "set_variable = has_studied_with_friend\nscope:entrant = { add_opinion = { target = root modifier = annoyed_opinion opinion = -20 } }\nstress_and_fulfillment_impact = { generous = minor_stress_impact_gain }\n",
               30, "ai_value_modifier = { ai_honor = -0.5 }"),
              (("Je préfère travailler seul.", "I prefer to work alone."),
               "stress_and_fulfillment_impact = {\n\tshy = minor_stress_impact_loss\n\tgregarious = minor_stress_impact_gain\n}\n", 30),
          ], right=("scope:entrant", "storyteller"), trigger=f"{ENTRANT}\nNOT = {{ has_variable = has_studied_with_friend }}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.add(65, {"ilm": ("Mes notes ont disparu", "My Notes Are Gone"), "furu": ("La sangle coupée", "The Cut Girth")},
          {"ilm": ("Des mois de travail, envolés de mon coffre. Près de la porte, [entrant.GetFirstName] détourne les yeux un peu trop vite.",
                   "Months of work, gone from my chest. Near the door, [entrant.GetFirstName] looks away a little too quickly."),
           "furu": ("La sangle de ma selle est tranchée aux trois quarts, net, au couteau. Près des écuries, [entrant.GetFirstName] détourne les yeux un peu trop vite.",
                    "My saddle girth is cut three quarters through, cleanly, with a knife. Near the stables, [entrant.GetFirstName] looks away a little too quickly.")},
          ("root", "anger"), [
              (("Je le confondrai devant les maîtres.", "I will confound them before the masters."),
               """duel = {
	skills = { diplomacy intrigue }
	target = scope:entrant
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0065.a.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0065.a.success
			left_icon = root
			right_icon = scope:entrant
			imperial_examination_adjust_advantage_variable_effect = yes
			scope:entrant = { oumma_exam_expel_effect = yes }
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0065.a.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0065.a.failure
			left_icon = root
			right_icon = scope:entrant
			add_prestige = minor_prestige_loss
			add_stress = medium_stress_gain
		}
	}
}
progress_towards_rival_effect = {
	CHARACTER = scope:entrant
	REASON = rival_accused_cheater
	OPINION = default_rival_opinion
}
""", 60),
              (("Œil pour œil.", "An eye for an eye."),
               "scope:entrant = {\n\tadd_stress = major_stress_gain\n\tremove_variable ?= has_exam_advantage\n}\ncustom_tooltip = oumma_exam.0065.b.tt\nadd_piety = minor_piety_loss\nprogress_towards_rival_effect = {\n\tCHARACTER = scope:entrant\n\tREASON = rival_accused_cheater\n\tOPINION = default_rival_opinion\n}\n",
               30, "ai_value_modifier = { ai_vengefulness = 1 }"),
              (("Ce que j'ai appris, personne ne peut le voler.", "What I have learned, nobody can steal."),
               "add_piety = minor_piety_gain\nstress_and_fulfillment_impact = {\n\tbase = medium_stress_impact_gain\n\tcalm = medium_stress_impact_loss\n\tpatient = minor_stress_impact_loss\n}\n", 40),
          ], right=("scope:entrant", "worry"), trigger=f"{ENTRANT}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.L.add("oumma_exam.0065.a.success", "Les maîtres trouvent la preuve dans ses affaires", "The masters find the proof among their things")
    e.L.add("oumma_exam.0065.a.failure", "Faute de preuve, on vous prie de vous taire", "For lack of proof, you are asked to be silent")
    e.L.add("oumma_exam.0065.b.tt", "Il perd tous ses avantages", "They lose all their advantages")
    e.add(66, ("La prière de la consultation", "The Prayer of Guidance"),
          ("À la veille de l'épreuve, le doute me prend. Deux rak'a dans la nuit, puis la demande que l'on fait avant toute grande décision : si cela est un bien pour moi, facilite-le ; sinon, éloigne-le.",
           "On the eve of the trial, doubt takes hold of me. Two rak'as in the night, then the plea made before every great decision: if this is good for me, make it easy; if not, turn it away."),
          ("root", "prayer_muslim"), [
              (("Que Sa volonté soit faite.", "His will be done."),
               "add_piety = minor_piety_gain\nstress_and_fulfillment_impact = {\n\tbase = medium_stress_impact_loss\n\tcynical = minor_stress_impact_gain\n}\nif = {\n\tlimit = { has_trait = zealous }\n\timperial_examination_adjust_advantage_variable_effect = yes\n}\n", 80),
              (("Je promets une aumône si je réussis.", "I promise alms if I pass."),
               "remove_short_term_gold = minor_gold_value\nadd_piety = medium_piety_gain\n", 30, "modifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= minor_gold_value"),
              (("Seul le travail décidera.", "Work alone will decide."),
               ADV + "add_piety = minor_piety_loss\nstress_and_fulfillment_impact = { zealous = medium_stress_impact_gain }\n", 20, "ai_value_modifier = { ai_zeal = -0.5 }"),
          ], trigger=ENTRANT, bg="temple_mosque")
    e.add(67, ("La leçon particulière", "The Private Lesson"),
          {"ilm": ("[examiner.GetFirstName] reçoit quelques élèves chez lui, contre un don à sa madrasa. Ce n'est pas interdit. Ce n'est pas glorieux non plus.",
                   "[examiner.GetFirstName] receives a few students at home, in return for a gift to the madrasa. It is not forbidden. It is not glorious either."),
           "furu": ("[examiner.GetFirstName] donne des leçons derrière les écuries, contre un don à son ribat. Ce n'est pas interdit. Ce n'est pas glorieux non plus.",
                    "[examiner.GetFirstName] gives lessons behind the stables, in return for a gift to the ribat. It is not forbidden. It is not glorious either.")},
          ("root", "interested"), [
              (("Je veux tout apprendre de lui.", "I want to learn everything."),
               "pay_short_term_gold = {\n\ttarget = scope:examiner\n\tgold = medium_gold_value\n}\n" + ADV + "imperial_examination_adjust_advantage_variable_effect = yes\n",
               50, "modifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= medium_gold_value"),
              (("Une seule question suffit, si c'est la bonne.", "One question is enough, if it is the right one."),
               """duel = {
	skills = { learning martial }
	value = decent_skill_rating
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0067.b.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0067.b.success
			left_icon = root
			right_icon = scope:examiner
			imperial_examination_adjust_advantage_variable_effect = yes
			scope:examiner = { add_opinion = { target = root modifier = respect_opinion opinion = 20 } }
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0067.b.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0067.b.failure
			left_icon = root
			right_icon = scope:examiner
			add_stress = minor_stress_gain
		}
	}
}
""", 50),
              (("Je n'ai rien à acheter.", "I have nothing to buy."), "add_prestige = miniscule_prestige_gain\n", 30),
          ], right=("scope:examiner", "happy_teacher"), trigger=f"{ENTRANT}\n{ANY_EXAMINER}", immediate=FETCH_EX, bg="courtyard")
    e.L.add("oumma_exam.0067.b.success", "Le maître s'arrête, sourit, et répond longuement", "The master stops, smiles, and answers at length")
    e.L.add("oumma_exam.0067.b.failure", "Le maître vous répond par une autre question", "The master answers with another question")
    # Maître
    e.add(70, ("La bourse sur le tapis", "The Purse on the Rug"),
          ("[entrant.GetFirstName] a laissé une bourse sur mon tapis, puis a parlé du temps qu'il fait. Elle est lourde.",
           "[entrant.GetFirstName] left a purse on my rug, then talked about the weather. It is heavy."),
          ("root", "personality_cynical"), [
              (("Le temps est en effet très beau.", "The weather is fine indeed."),
               "add_gold = medium_gold_value\nscope:entrant = { set_variable = { name = has_bribed_examiner value = root } }\nstress_and_fulfillment_impact = {\n\tjust = major_stress_impact_gain\n\thonest = medium_stress_impact_gain\n\tgreedy = medium_stress_impact_loss\n}\n",
               20, "modifier = { add = 100 has_character_flag = oumma_exam_for_sale }\nai_value_modifier = { ai_honor = -1 }"),
              (("Reprenez ceci. Je n'ai rien vu.", "Take this back. I saw nothing."),
               "add_piety = minor_piety_gain\nscope:entrant = { add_opinion = { target = root modifier = grateful_opinion opinion = 15 } }\n", 60),
              (("Gardes ! Voici un tricheur.", "Guards! Here is a cheat."),
               "add_prestige = medium_prestige_gain\nscope:entrant = {\n\toumma_exam_expel_effect = yes\n\tadd_opinion = { target = root modifier = hate_opinion opinion = -50 }\n}\nscope:host = { add_opinion = { target = root modifier = respect_opinion opinion = 15 } }\n",
               40, "ai_value_modifier = { ai_honor = 1 }"),
          ], right=("scope:entrant", "worry"),
          trigger=f"{EXAMINER}\nscope:activity = {{ any_guest_subset = {{ name = entrants is_ai = yes has_character_flag = exam_cheat_intent NOT = {{ has_variable = has_bribed_examiner }} }} }}",
          immediate="""scope:activity = {
	random_guest_subset = {
		name = entrants
		limit = {
			is_ai = yes
			has_character_flag = exam_cheat_intent
			NOT = { has_variable = has_bribed_examiner }
		}
		save_scope_as = entrant
	}
}
""")
    e.add(71, {"ilm": ("Choisir la question", "Choosing the Question"), "furu": ("Dessiner le parcours", "Drawing the Course")},
          {"ilm": ("L'encre sèche sur ma plume. Une question trop facile ne dira rien ; une question trop difficile n'apprendra rien à personne.",
                   "The ink dries on my pen. Too easy a question will reveal nothing; too hard a question will teach nobody anything."),
           "furu": ("Je marche sur le maydân, un bâton à la main, et je trace les lignes. Un parcours trop facile ne dira rien ; trop difficile, il cassera des jambes.",
                    "I walk the maydan, stick in hand, and draw the lines. Too easy a course will reveal nothing; too hard, and it will break legs.")},
          ("root", ("throne_room_writer", "personality_rational")), [
              (("Une épreuve que l'on racontera longtemps.", "A trial people will talk about for years."),
               "add_prestige = medium_prestige_gain\nscope:activity = {\n\tevery_guest_subset = {\n\t\tname = entrants\n\t\tcustom = oumma_exam_every_entrant\n\t\tadd_stress = minor_stress_gain\n\t}\n}\n", 50),
              (("Une épreuve juste, rien de plus.", "A fair trial, nothing more."), "add_piety = minor_piety_gain\nadd_stress = minor_stress_loss\n", 70),
          ], trigger=EXAMINER, bg="study")
    # Famille
    mine = "scope:activity = { any_guest_subset = { name = entrants oumma_exam_is_mine_trigger = yes } }"
    e.add(80, ("La veille de l'épreuve", "The Eve of the Trial"),
          ("[relative.GetFirstName] ne mange plus et parle tout seul. Demain, notre nom sera crié devant tout le monde, dans un sens ou dans l'autre.",
           "[relative.GetFirstName] no longer eats, and mutters alone. Tomorrow, our name will be called out before everyone, one way or the other."),
          ("root", "worry"), [
              (("Nous serons fiers de toi quoi qu'il arrive.", "We will be proud of you whatever happens."),
               "scope:relative = {\n\tadd_stress = medium_stress_loss\n\tadd_opinion = { target = root modifier = love_opinion opinion = 20 }\n}\nstress_and_fulfillment_impact = { callous = minor_stress_impact_gain }\n", 60, "ai_value_modifier = { ai_compassion = 0.5 }"),
              (("Ne reviens pas sans diplôme.", "Do not come back without a diploma."),
               "scope:relative = {\n\timperial_examination_adjust_advantage_variable_effect = yes\n\tadd_stress = medium_stress_gain\n\tadd_opinion = { target = root modifier = annoyed_opinion opinion = -15 }\n}\ncustom_tooltip = oumma_exam.0080.b.tt\n", 30),
              (("J'ai trouvé quelqu'un qui connaît les questions...", "I found someone who knows the questions..."),
               "remove_short_term_gold = medium_gold_value\nscope:relative = { set_variable = { name = has_planted_answers value = root } }\ncustom_tooltip = oumma_exam.0080.c.tt\nstress_and_fulfillment_impact = {\n\thonest = medium_stress_impact_gain\n\tjust = medium_stress_impact_gain\n}\n",
               20, "ai_value_modifier = { ai_honor = -1 }\nmodifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= medium_gold_value"),
          ], right=("scope:relative", "stress"), trigger=f"{GUEST}\nthis != scope:host\n{mine}", immediate="oumma_exam_fetch_relative_effect = yes\n")
    e.L.add("oumma_exam.0080.b.tt", "[relative.GetShortUIName|U] gagne un avantage", "[relative.GetShortUIName|U] gains an advantage")
    e.L.add("oumma_exam.0080.c.tt", "[relative.GetShortUIName|U] pourra tricher à une épreuve", "[relative.GetShortUIName|U] will be able to cheat in one trial")
    e.add(81, ("Paris autour du feu", "Bets around the Fire"),
          ("Autour du feu, les noms des candidats passent de bouche en bouche avec leur cote. « [entrant.GetFirstName], à cinq contre un ! » Les gens pieux font semblant de ne rien entendre.",
           "Around the fire, the candidates' names go from mouth to mouth with odds attached. \"[entrant.GetFirstName], five to one!\" The pious pretend not to hear."),
          ("root", "betting"), [
              (("Je mets une bourse sur [entrant.GetFirstName].", "I put a purse on [entrant.GetFirstName]."),
               """remove_short_term_gold = minor_gold_value
add_piety = minor_piety_loss
random_list = {
	35 = {
		desc = oumma_exam.0081.a.success
		modifier = { add = 25 scope:entrant = { is_in_guest_subset = { name = oumma_scoreboard } } }
		add_gold = medium_gold_value
	}
	65 = { desc = oumma_exam.0081.a.failure }
}
""", 30, "ai_value_modifier = { ai_zeal = -0.5 }\nmodifier = { factor = 0 short_term_gold < medium_gold_value }", "short_term_gold >= minor_gold_value"),
              (("Le jeu est interdit, et ces jeunes gens méritent mieux.", "Gambling is forbidden, and these young people deserve better."), "add_piety = minor_piety_gain\n", 60),
          ], trigger=f"{GUEST}\n{ANY_ENTRANT}", immediate=FETCH_EN, bg="army_camp")
    e.L.add("oumma_exam.0081.a.success", "Votre favori ne vous déçoit pas", "Your favorite does not let you down")
    e.L.add("oumma_exam.0081.a.failure", "Votre bourse change de main", "Your purse changes hands")


TRIAL_TEXT = {
    "recitation": (("La récitation", "The Recitation"),
                   ("On ferme les livres. [examiner.GetFirstName] prononce la moitié d'un verset, puis se tait : à moi de continuer, sans le texte, devant toute la salle.",
                    "The books are closed. [examiner.GetFirstName] speaks half a verse, then falls silent: it is for me to go on, without the text, before the whole hall."),
                   ("Je récite avec soin.", "I recite with care."), ("Un court passage que je connais bien.", "A short passage I know well."),
                   ("La plus longue sourate, d'une seule traite !", "The longest surah, in one go!")),
    "law": (("Le cas de droit", "The Legal Case"),
            ("« Un homme meurt en voyage. Il laisse deux veuves, une dette, un navire en mer et un fils que personne ne connaissait. » [examiner.GetFirstName] me regarde. « Partage. »",
             "\"A man dies on a journey. He leaves two widows, a debt, a ship at sea and a son nobody knew of.\" [examiner.GetFirstName] looks at me. \"Divide.\""),
            ("Je réponds point par point.", "I answer point by point."), ("Je m'en tiens à l'avis des anciens.", "I keep to the opinion of the ancients."),
            ("Je propose un avis que personne n'a encore soutenu.", "I offer an opinion nobody has yet defended.")),
    "munazara": (("La munâzara", "The Munazara"),
                 ("On me place face à [entrant.GetFirstName]. La règle est simple : l'un affirme, l'autre objecte, et le premier qui se tait a perdu. La salle s'est remplie d'un coup.",
                  "I am placed facing [entrant.GetFirstName]. The rule is simple: one asserts, the other objects, and the first to fall silent has lost. The hall has suddenly filled."),
                 ("Je débats avec méthode.", "I debate with method."), ("Je le laisse parler et je corrige.", "I let them speak and I correct."),
                 ("J'attaque sa thèse dès le premier mot.", "I attack their thesis from the first word.")),
    "riding": (("L'épreuve de la lance", "The Trial of the Lance"),
               ("Au grand galop, il faut arracher la lance plantée dans le sable, la faire passer au-dessus de sa tête et la replanter plus loin. [entrant.GetFirstName] vient de réussir. Mon cheval tremble.",
                "At full gallop, one must pull the lance from the sand, pass it overhead and plant it further on. [entrant.GetFirstName] has just done it. My horse is trembling."),
               ("Je lance mon cheval.", "I spur my horse."), ("Au petit galop, sans rien perdre en route.", "At a canter, losing nothing on the way."),
               ("Debout sur la selle !", "Standing on the saddle!")),
    "archery": (("Le tir au galop", "The Shot at Full Gallop"),
                ("La cible n'est pas plus grande qu'un bouclier. Il faut la toucher de face, de côté, puis en se retournant sur la selle une fois passé. [examiner.GetFirstName] compte les flèches.",
                 "The target is no bigger than a shield. It must be hit head-on, from the side, then turning in the saddle once past. [examiner.GetFirstName] counts the arrows."),
                ("Je tire comme on me l'a appris.", "I shoot as I was taught."), ("Peu de flèches, mais bien placées.", "Few arrows, but well placed."),
                ("Trois flèches à la fois en main, sans ralentir !", "Three arrows in hand at once, without slowing!")),
    "command": (("La bataille feinte", "The Mock Battle"),
                ("On me donne vingt cavaliers et une colline à prendre. En face, [entrant.GetFirstName] a déjà placé ses hommes. Les maîtres regardent moins les coups que les ordres.",
                 "I am given twenty riders and a hill to take. Opposite, [entrant.GetFirstName] has already placed their men. The masters watch the orders more than the blows."),
                ("J'avance en ordre, les ailes d'abord.", "I advance in order, wings first."), ("Je tiens ma ligne et j'attends sa faute.", "I hold my line and wait for a mistake."),
                ("Fuite simulée, puis demi-tour !", "A feigned retreat, then turn about!")),
}
LOGS = {
    "recitation": ("Récitation parfaite", "Flawless Recitation", "a récité sans une faute", "recited without a single mistake"),
    "law": ("Réponse mémorable", "A Memorable Answer", "a donné une réponse que les maîtres ont fait noter", "gave an answer the masters had written down"),
    "munazara": ("Débat gagné", "Debate Won", "a réduit son adversaire au silence", "reduced their opponent to silence"),
    "riding": ("Cavalier hors pair", "Peerless Rider", "a ébloui la foule à cheval", "dazzled the crowd on horseback"),
    "archery": ("Tir parfait", "Perfect Shot", "a fendu une flèche au galop", "split an arrow at full gallop"),
    "command": ("Victoire éclatante", "Brilliant Victory", "a enveloppé l'adversaire en un seul mouvement", "enveloped the opponent in a single movement"),
    "final": ("Maître de la finale", "Master of the Final", "a dominé l'épreuve finale", "dominated the final trial"),
}
CHEATS = [("has_exam_taker", "has_exam_taker_tt"), ("has_bribed_examiner", "has_bribed_examiner_tt"),
          ("has_planted_answers", "oumma_exam_cheat_answers_tt"), ("parent_has_bribed_examiner", "oumma_exam_cheat_family_tt")]
CHEAT_OPT = {
    "has_exam_taker": ("J'utilise l'aide que j'ai payée.", "I use the help I paid for."),
    "has_bribed_examiner": ("Je croise le regard du maître que j'ai payé.", "I catch the eye of the master I paid."),
    "has_planted_answers": ("Je sais déjà tout de cette épreuve.", "I already know all about this trial."),
    "parent_has_bribed_examiner": ("Ma famille a tout arrangé.", "My family has arranged everything."),
}


def trials(e):
    for i, (test, (track, skills, anim)) in enumerate(TESTS.items()):
        t, d, plain, safe, bold = TRIAL_TEXT[test]
        n = 100 + i + (7 if track == "furu" else 0)  # 0100-0102 et 0110-0112
        opts = [
            (plain, f"{NS}_duel_{test}_plain_effect = yes\n", 100),
            (safe, f"custom_tooltip = {NS}.safe.tt\n{NS}_duel_{test}_safe_effect = yes\n", 60, "ai_value_modifier = { ai_rationality = 0.5 ai_boldness = -0.5 }"),
            (bold, f"custom_tooltip = {NS}.bold.tt\n{NS}_duel_{test}_bold_effect = yes\n", 30, "ai_value_modifier = { ai_boldness = 0.5 }\nmodifier = { add = 40 has_character_flag = oumma_exam_wager }"),
        ]
        for var, tt in CHEATS:
            opts.append((CHEAT_OPT[var], f"add_internal_flag = special\ncustom_tooltip = {tt}\noumma_exam_cheat_effect = {{ TEST = {test} }}\nremove_variable = {var}\n", 200, "", f"has_variable = {var}"))
        other = "[entrant." in d[0]
        e.add(n, t, d, ("root", anim), opts, right=("scope:entrant", ("debating", "personality_bold")) if other else ("scope:examiner", "stressed_teacher"),
              trigger=f"{ENTRANT}\n{IS_ILM if track == 'ilm' else IS_FURU}\nNOT = {{ has_variable = oumma_exam_had_{test} }}\nNOT = {{ has_variable = been_caught_cheating }}\n{ANY_ENTRANT if other else ANY_EXAMINER}",
              immediate=f"set_variable = oumma_exam_had_{test}\n" + (FETCH_EN if other else FETCH_EX), cooldown=False,
              extra_desc=[("oumma_exam_degree_sought >= 3", ("\n\n#weak Pour le troisième degré, les maîtres ne laissent rien passer.#!", "\n\n#weak For the third degree, the masters let nothing slip.#!")),
                          ("oumma_exam_degree_sought = 2", ("\n\n#weak Pour le deuxième degré, on attend plus de moi que des autres.#!", "\n\n#weak For the second degree, more is expected of me than of others.#!"))])
    L = e.L
    L.add(f"{NS}.safe.tt", "#V Prudent#! : peu de risque d'échec, mais pas de coup d'éclat", "#V Careful#!: little risk of failure, but no brilliance")
    L.add(f"{NS}.bold.tt", "#V Audacieux#! : la gloire ou la chute", "#V Bold#!: glory or a fall")
    L.add("oumma_exam_cheat_answers_tt", "Possible parce que vous avez préparé l'épreuve en secret", "Available because you secretly prepared the trial")
    L.add("oumma_exam_cheat_family_tt", "Possible parce que votre famille a payé un maître", "Available because your family paid a master")
    for test, rows in DUEL_TEXT.items():
        for (out, _, _), txt in zip(OUTCOMES, rows):
            L.add(f"{NS}.duel.{test}.{out}", *txt)
    for test, (tf, te, df, de) in LOGS.items():
        L.add(f"{NS}_ace_{test}_log_title", tf, te)
        L.add(f"{NS}_ace_{test}_log", f"[CHARACTER.GetShortUIName|U] {df}", f"[CHARACTER.GetShortUIName|U] {de}")

    # Hôte pendant les épreuves
    e.add(120, ("Un tricheur !", "A Cheat!"),
          {"ilm": ("On traîne [entrant.GetFirstName] devant moi. Dans sa manche, des versets et des cas de droit copiés en lettres minuscules. Tout le monde attend ma sentence.",
                   "[entrant.GetFirstName] is dragged before me. In the sleeve, verses and legal cases copied in tiny letters. Everyone awaits my sentence."),
           "furu": ("On traîne [entrant.GetFirstName] devant moi. La pointe de ses flèches a été plombée, sa cible rapprochée de dix pas. Tout le monde attend ma sentence.",
                    "[entrant.GetFirstName] is dragged before me. The arrowheads were weighted, the target moved ten paces closer. Everyone awaits my sentence.")},
          ("root", "personality_rational"), [
              (("Dehors. Et que son nom soit crié à la porte.", "Out. And cry the name at the gate."),
               "add_legitimacy = miniscule_legitimacy_gain\nscope:entrant = {\n\toumma_exam_expel_effect = yes\n\tadd_prestige = medium_prestige_loss\n}\n", 80, "ai_value_modifier = { ai_honor = 0.5 }"),
              (("Vingt coups de bâton, puis dehors.", "Twenty strokes, then out."),
               "add_dread = medium_dread_gain\nscope:entrant = {\n\toumma_exam_expel_effect = yes\n\tadd_opinion = { target = root modifier = hate_opinion opinion = -50 }\n}\nstress_and_fulfillment_impact = {\n\tcompassionate = major_stress_impact_gain\n\tsadistic = medium_stress_impact_loss\n}\n",
               30, "ai_value_modifier = { ai_vengefulness = 1 ai_compassion = -1 }"),
              (("Je fermerai les yeux... et tu t'en souviendras.", "I will close my eyes... and you will remember it."),
               "add_hook = { type = favor_hook target = scope:entrant }\nadd_prestige = minor_prestige_loss\nstress_and_fulfillment_impact = { just = medium_stress_impact_gain }\n",
               30, "ai_value_modifier = { ai_honor = -1 }", "NOT = { has_hook = scope:entrant }"),
          ], right=("scope:examiner", "disapproval"), lower=("scope:entrant", "shame"),
          trigger=f"{HOST}\n{ANY_EXAMINER}\nscope:activity = {{ any_guest_subset = {{ name = entrants is_ai = yes has_character_flag = exam_cheat_intent }} }}",
          immediate=FETCH_EX + """scope:activity = {
	random_guest_subset = {
		name = entrants
		limit = { is_ai = yes has_character_flag = exam_cheat_intent }
		save_scope_as = entrant
	}
}
""")
    e.add(121, ("L'honneur de la maison", "The Honor of the House"),
          ("[relative.GetFirstName] a tout raté. Je vois les maîtres se pencher sur leurs feuilles et les invités se pencher vers moi. Il suffirait d'un mot de ma part.",
           "[relative.GetFirstName] has failed everything. I see the masters lean over their sheets and the guests lean towards me. One word from me would be enough."),
          ("root", "worry"), [
              (("Les maîtres ont mal entendu, j'en suis certain.", "The masters misheard, I am certain."),
               "custom_tooltip = oumma_exam.0121.a.tt\nscope:relative = {\n\thidden_effect = { oumma_exam_add_score_effect = { TEST = law VALUE = imperial_examination_cheat_value } }\n\tadd_character_flag = oumma_exam_cheated\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 30 }\n}\nadd_legitimacy = minor_legitimacy_loss\nstress_and_fulfillment_impact = {\n\tjust = major_stress_impact_gain\n\thonest = medium_stress_impact_gain\n}\n",
               30, "ai_value_modifier = { ai_honor = -1 }"),
              (("Il n'y a pas de famille devant les maîtres.", "There is no family before the masters."),
               "add_legitimacy = miniscule_legitimacy_gain\nadd_stress = minor_stress_gain\nscope:relative = { add_opinion = { target = root modifier = disappointed_opinion opinion = -15 } }\n", 70, "ai_value_modifier = { ai_honor = 0.5 }"),
          ], right=("scope:relative", "shame"),
          trigger=f"{HOST}\nscope:activity = {{ any_guest_subset = {{ name = entrants oumma_exam_is_mine_trigger = yes has_variable = imperial_examination_score var:imperial_examination_score <= imperial_examination_success_value }} }}",
          immediate="""scope:activity = {
	random_guest_subset = {
		name = entrants
		limit = {
			oumma_exam_is_mine_trigger = yes
			has_variable = imperial_examination_score
			var:imperial_examination_score <= imperial_examination_success_value
		}
		weight = {
			base = 1
			modifier = { add = 10 is_close_family_of = root }
		}
		save_scope_as = relative
	}
}
""")
    e.L.add("oumma_exam.0121.a.tt", "[relative.GetShortUIName|U] gagne 30 points, et un secret honteux s'il est reçu", "[relative.GetShortUIName|U] gains 30 points, and a shameful secret if they pass")
    e.add(122, {"ilm": ("Le maître s'est endormi", "The Master Has Fallen Asleep"), "furu": ("Le soleil au zénith", "The Sun at Its Zenith")},
          {"ilm": ("Au milieu d'une réponse, un ronflement. [examiner.GetFirstName] dort, le menton sur la poitrine. Le candidat ne sait plus s'il doit continuer. Les rires commencent.",
                   "In the middle of an answer, a snore. [examiner.GetFirstName] sleeps, chin on chest. The candidate no longer knows whether to go on. Laughter begins."),
           "furu": ("Le sable brûle à travers les bottes. [examiner.GetFirstName] vacille sur son siège, deux chevaux sont déjà tombés. On me demande s'il faut continuer.",
                    "The sand burns through boots. [examiner.GetFirstName] sways in the seat, two horses have already fallen. They ask me whether to go on.")},
          ("root", "laugh"), [
              (("Une pause. De l'eau et des dattes pour tous !", "A pause. Water and dates for all!"),
               "remove_short_term_gold = minor_gold_value\nscope:activity = {\n\tevery_guest_subset = {\n\t\tname = entrants\n\t\tcustom = oumma_exam_every_entrant\n\t\tadd_stress = minor_stress_loss\n\t\tadd_opinion = { target = root modifier = grateful_opinion opinion = 10 }\n\t}\n}\n",
               60, "modifier = { factor = 0 short_term_gold < medium_gold_value }"),
              (("Je prends sa place.", "I take the seat."),
               """duel = {
	skills = { learning martial }
	value = decent_skill_rating
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0122.b.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0122.b.success
			left_icon = root
			add_prestige = medium_prestige_gain
			add_legitimacy = miniscule_legitimacy_gain
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0122.b.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0122.b.failure
			left_icon = root
			add_prestige = medium_prestige_loss
		}
	}
}
""", 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
              (("On continue. La guerre ne fait pas de pause.", "We go on. War takes no pause."),
               "add_dread = minor_dread_gain\nscope:examiner = { add_opinion = { target = root modifier = annoyed_opinion opinion = -20 } }\n", 30),
          ], right=("scope:examiner", ("boredom", "sick")), trigger=f"{HOST}\n{ANY_EXAMINER}", immediate=FETCH_EX)
    e.L.add("oumma_exam.0122.b.success", "Vos jugements valent ceux des maîtres", "Your judgments are worth the masters'")
    e.L.add("oumma_exam.0122.b.failure", "Un candidat corrige votre erreur", "A candidate corrects your mistake")
    e.add(123, ("Ma propre question", "My Own Question"),
          ("[entrant.GetFirstName] vient de répondre avec une aisance rare. L'assemblée se tourne vers moi : l'hôte a le droit de poser la dernière question.",
           "[entrant.GetFirstName] has just answered with rare ease. The assembly turns to me: the host has the right to ask the last question."),
          ("root", "personality_rational"), [
              (("« Que doit faire un juge quand son prince a tort ? »", "\"What must a judge do when his prince is wrong?\""),
               """duel = {
	skill = learning
	target = scope:entrant
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0123.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0123.success
			left_icon = root
			right_icon = scope:entrant
			add_piety = medium_piety_gain
			add_legitimacy = miniscule_legitimacy_gain
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0123.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0123.failure
			left_icon = root
			right_icon = scope:entrant
			scope:entrant = {
				add_prestige = medium_prestige_gain
				oumma_exam_add_score_effect = { TEST = law VALUE = imperial_examination_success_value }
			}
		}
	}
}
""", 60),
              (("« Comment tient-on une ville qu'on vient de prendre ? »", "\"How does one hold a city just taken?\""),
               """duel = {
	skills = { martial stewardship }
	target = scope:entrant
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0123.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0123.success
			left_icon = root
			right_icon = scope:entrant
			add_prestige = medium_prestige_gain
			add_legitimacy = miniscule_legitimacy_gain
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0123.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0123.failure
			left_icon = root
			right_icon = scope:entrant
			scope:entrant = {
				add_prestige = medium_prestige_gain
				oumma_exam_add_score_effect = { TEST = command VALUE = imperial_examination_success_value }
			}
		}
	}
}
""", 60),
              (("Je n'ai rien à ajouter à une telle réponse.", "I have nothing to add to such an answer."),
               "scope:entrant = { add_opinion = { target = root modifier = pleased_opinion opinion = 20 } }\n", 40),
          ], right=("scope:entrant", "storyteller"), trigger=f"{HOST}\nhas_activity_intent = oumma_examiner_intent\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.L.add("oumma_exam.0123.success", "Votre question est plus fine que sa réponse", "Your question is sharper than the answer")
    e.L.add("oumma_exam.0123.failure", "Sa réponse vous laisse sans voix, et la salle avec vous", "The answer leaves you speechless, and the hall with you")
    # Maître et public pendant les épreuves
    e.add(130, ("Une note qui changerait une vie", "A Mark That Would Change a Life"),
          ("Il manque très peu à [entrant.GetFirstName] pour réussir. Une hésitation, un mot de travers. Les autres maîtres me laissent décider.",
           "[entrant.GetFirstName] is very close to passing. A hesitation, a slip of the tongue. The other masters leave the decision to me."),
          ("root", "thinking"), [
              (("J'ai entendu une bonne réponse.", "I heard a good answer."),
               "custom_tooltip = oumma_exam.0130.a.tt\nscope:entrant = {\n\thidden_effect = { oumma_exam_add_score_effect = { TEST = law VALUE = imperial_examination_success_value } }\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 40 }\n}\nstress_and_fulfillment_impact = { compassionate = minor_stress_impact_loss }\n",
               50, "ai_value_modifier = { ai_compassion = 1 }"),
              (("Une règle pour tous.", "One rule for all."), "add_prestige = minor_prestige_gain\nadd_piety = minor_piety_gain\nstress_and_fulfillment_impact = { compassionate = minor_stress_impact_gain }\n", 60),
          ], right=("scope:entrant", "worry"), trigger=f"{EXAMINER}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    e.L.add("oumma_exam.0130.a.tt", "[entrant.GetShortUIName|U] gagne 10 points", "[entrant.GetShortUIName|U] gains 10 points")
    e.add(131, {"ilm": ("Ce que j'entends ici", "What I Hear Here"), "furu": ("Ce que je vois ici", "What I See Here")},
          {"ilm": ("Un candidat vient de défendre une idée que je n'avais jamais entendue. Autour de moi, on proteste, on applaudit, on prend des notes sur ses genoux.",
                   "A candidate has just defended an idea I had never heard. Around me, people protest, applaud, take notes on their knees."),
           "furu": ("Un cavalier vient de feindre la fuite avant de se retourner d'un bloc. Autour de moi, d'anciens soldats refont la manœuvre avec leurs mains.",
                    "A rider has just feigned flight before wheeling round. Around me, old soldiers replay the maneuver with their hands.")},
          ("root", "admiration"), [
              (("Il faut que je retienne cela.", "I must remember this."),
               "if = {\n\tlimit = { " + IS_ILM + " }\n\tadd_learning_lifestyle_xp = 200\n}\nelse = { add_martial_lifestyle_xp = 200 }\n", 70),
              (("Je veux savoir à qui parler pour l'engager.", "I want to know whom to ask to hire this one."),
               "scope:entrant = { add_opinion = { target = root modifier = pleased_opinion opinion = 25 } }\nadd_prestige = minor_prestige_gain\n", 40),
          ], right=("scope:entrant", ("debating", "personality_bold")), trigger=f"{GUEST}\n{ANY_ENTRANT}", immediate=FETCH_EN)
    # Pris en faute
    e.add(140, ("Pris sur le fait", "Caught in the Act"),
          ("La main de [examiner.GetFirstName] se referme sur mon poignet. La salle se tait. « Explique-toi », dit-il très doucement. Je sens la sueur couler dans mon dos.",
           "The hand of [examiner.GetFirstName] closes around my wrist. The hall falls silent. \"Explain yourself,\" comes the voice, very softly. I feel sweat run down my back."),
          ("root", "fear"), [
              (("« On m'a tendu un piège ! »", "\"I have been set up!\""),
               """duel = {
	skill = intrigue
	target = scope:examiner
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = 3.5 min = -49 }
		desc = oumma_exam.0140.a.success
		send_interface_toast = {
			type = event_toast_effect_good
			title = oumma_exam.0140.a.success
			left_icon = root
			right_icon = scope:examiner
			imperial_examination_cheat_washing_effect = yes
		}
	}
	50 = {
		compare_modifier = { value = scope:duel_value multiplier = -3.5 min = -49 }
		desc = oumma_exam.0140.a.failure
		send_interface_toast = {
			type = event_toast_effect_bad
			title = oumma_exam.0140.a.failure
			left_icon = root
			right_icon = scope:examiner
			add_prestige = medium_prestige_loss
			oumma_exam_expel_effect = yes
		}
	}
}
""", 60),
              (("« Parlons-en dehors, maître, avec ma bourse. »", "\"Let us talk outside, master, with my purse.\""),
               "pay_short_term_gold = {\n\ttarget = scope:examiner\n\tgold = major_gold_value\n}\nimperial_examination_cheat_washing_effect = yes\n",
               60, "modifier = { factor = 0 short_term_gold < major_gold_value }", "short_term_gold >= major_gold_value\nscope:activity = { oumma_exam_is_severe_trigger = no }"),
              (("« C'est [scapegoat.GetFirstName] qui m'a donné cela ! »", "\"[scapegoat.GetFirstName] gave me this!\""),
               "imperial_examination_cheat_washing_effect = yes\nscope:scapegoat = { oumma_exam_expel_effect = yes }\nset_relation_rival_effect = {\n\tTARGET = scope:scapegoat\n\tREASON = rival_accused_cheater\n}\nstress_and_fulfillment_impact = {\n\thonest = major_stress_impact_gain\n\tjust = major_stress_impact_gain\n\tcompassionate = medium_stress_impact_gain\n}\n",
               30, "ai_value_modifier = { ai_honor = -1 }", "exists = scope:scapegoat"),
              (("J'avoue. Que l'on me chasse.", "I confess. Drive me out."),
               "add_piety = minor_piety_gain\noumma_exam_expel_effect = yes\nstress_and_fulfillment_impact = { honest = medium_stress_impact_loss }\n", 40, "ai_value_modifier = { ai_honor = 1 }"),
          ], right=("scope:examiner", "disapproval"), cooldown=False,
          immediate=FETCH_EX + """scope:activity = {
	random_guest_subset = {
		name = entrants
		limit = {
			is_ai = yes
			this != root
			can_set_relation_rival_trigger = { CHARACTER = root }
		}
		save_scope_as = scapegoat
	}
}
""")
    e.L.add("oumma_exam.0140.a.success", "Le maître vous relâche en s'excusant", "The master releases you with an apology")
    e.L.add("oumma_exam.0140.a.failure", "Le maître sort la preuve de votre manche", "The master pulls the proof from your sleeve")


def final(e):
    e.add(200, {"ilm": ("La dispute devant le trône", "The Disputation before the Throne"), "furu": ("La bataille devant le trône", "The Battle before the Throne")},
          {"ilm": ("Il ne reste que les meilleurs. Les maîtres se sont levés pour leur céder leurs tapis : ce soir, ce sont eux que l'on écoute. C'est à moi de donner le sujet.",
                   "Only the best remain. The masters have risen to give up their rugs: tonight, it is they who are heard. It is for me to name the subject."),
           "furu": ("Il ne reste que les meilleurs. On partage les cavaliers en deux troupes, on compte les lances mouchetées. C'est à moi de dire comment ils se battront.",
                    "Only the best remain. The riders are split into two troops, the blunted lances are counted. It is for me to say how they will fight.")},
          ("root", "throne_room_ruler"), [
              (("La raison et la révélation : qu'ils osent !", "Reason and revelation: let them dare!"),
               "custom_tooltip = oumma_exam.0200.hard.tt\nscope:activity = { set_variable = { name = oumma_exam_final_kind value = flag:hard } }\nadd_prestige = medium_prestige_gain\n", 50, "ai_value_modifier = { ai_boldness = 0.5 }", IS_ILM),
              (("Le juste impôt : je veux des réponses utiles.", "The just tax: I want useful answers."),
               "custom_tooltip = oumma_exam.0200.useful.tt\nscope:activity = { set_variable = { name = oumma_exam_final_kind value = flag:useful } }\nadd_stewardship_lifestyle_xp = 300\n", 60, "", IS_ILM),
              (("Une vraie mêlée, sans pitié !", "A real melee, without mercy!"),
               "custom_tooltip = oumma_exam.0200.hard.tt\nscope:activity = { set_variable = { name = oumma_exam_final_kind value = flag:hard } }\nadd_prestige = medium_prestige_gain\n", 50, "ai_value_modifier = { ai_boldness = 0.5 }", IS_FURU),
              (("Un siège, avec des vivres comptés.", "A siege, with counted supplies."),
               "custom_tooltip = oumma_exam.0200.useful.tt\nscope:activity = { set_variable = { name = oumma_exam_final_kind value = flag:useful } }\nadd_stewardship_lifestyle_xp = 300\n", 60, "", IS_FURU),
              (("Que [favourite.GetFirstName] commence, j'ai parié sur son nom.", "Let [favourite.GetFirstName] begin; my hopes are there."),
               "scope:favourite = {\n\timperial_examination_adjust_advantage_variable_effect = yes\n\tadd_opinion = { target = root modifier = grateful_opinion opinion = 25 }\n}\ncustom_tooltip = oumma_exam.0200.fav.tt\nadd_legitimacy = miniscule_legitimacy_loss\n",
               20, "", "exists = scope:favourite"),
          ], right=("scope:favourite", "personality_bold"), cooldown=False,
          immediate="""scope:activity = {
	ordered_guest_subset = {
		name = oumma_scoreboard
		limit = { is_ai = yes }
		order_by = oumma_exam_score_value
		check_range_bounds = no
		save_scope_as = favourite
	}
}
""")
    L = e.L
    L.add("oumma_exam.0200.hard.tt", "La finale récompense l'audace", "The final rewards boldness")
    L.add("oumma_exam.0200.useful.tt", "La finale récompense la prudence", "The final rewards caution")
    L.add("oumma_exam.0200.fav.tt", "[favourite.GetShortUIName|U] gagne un avantage, et cela se voit", "[favourite.GetShortUIName|U] gains an advantage, and it shows")
    e.add(201, {"ilm": ("Seul face à tous", "Alone against All"), "furu": ("La dernière charge", "The Last Charge")},
          {"ilm": ("[entrant.GetFirstName] a parlé avant moi et la salle a murmuré d'admiration. Mon tour est venu. De ma réponse dépend le titre que l'on donnera à mon nom jusqu'à ma mort.",
                   "[entrant.GetFirstName] spoke before me and the hall murmured in admiration. My turn has come. On my answer hangs the title that will be joined to my name until I die."),
           "furu": ("En face, [entrant.GetFirstName] ajuste son casque. Autour de moi, trente cavaliers que je connais à peine attendent mon signal. De cette charge dépend le titre que l'on donnera à mon nom jusqu'à ma mort.",
                    "Opposite, [entrant.GetFirstName] adjusts a helmet. Around me, thirty riders I hardly know await my signal. On this charge hangs the title that will be joined to my name until I die.")},
          ("root", ("debating", "marshal")), [
              (("Je m'appuie sur mes maîtres et sur mes compagnons.", "I lean on my masters and companions."), f"{NS}_duel_final_safe_effect = yes\n", 60, "ai_value_modifier = { ai_boldness = -0.5 }"),
              (("Je réponds comme je l'ai toujours fait.", "I answer as I always have."), f"{NS}_duel_final_plain_effect = yes\n", 100),
              (("Tout, maintenant, sur un seul coup !", "Everything, now, on a single stroke!"), f"{NS}_duel_final_bold_effect = yes\n", 40, "ai_value_modifier = { ai_boldness = 0.5 }"),
          ], right=("scope:entrant", "personality_bold"), cooldown=False,
          trigger=f"{ENTRANT}\nhas_variable = oumma_exam_finalist\nNOT = {{ has_variable = oumma_exam_final_done }}", immediate="set_variable = oumma_exam_final_done\n" + FETCH_EN)
    e.add(202, ("Du côté des spectateurs", "On the Spectators' Side"),
          ("On lit les noms des cinq meilleurs. J'attends jusqu'au dernier. Le mien n'y est pas. Je garderai ce que j'ai gagné aux trois épreuves, mais pas plus.",
           "The names of the best five are read out. I wait until the last. Mine is not there. I will keep what I earned in the three trials, but no more."),
          ("root", "disappointed"), [
              (("Je regarde, et j'apprends.", "I watch, and I learn."),
               "if = {\n\tlimit = { " + IS_ILM + " }\n\tadd_learning_lifestyle_xp = 200\n}\nelse = { add_martial_lifestyle_xp = 200 }\n", 70),
              (("Ces maîtres sont aveugles !", "These masters are blind!"),
               "add_stress = minor_stress_loss\nadd_prestige = minor_prestige_loss\n", 30, "ai_value_modifier = { ai_rationality = -0.5 }"),
          ], cooldown=False)


RESULT = """scope:activity = {
	var:first_place_entrant ?= { save_scope_as = first_place_entrant }
}
if = {
	limit = { this = scope:host }
	scope:activity = {
		ordered_guest_subset = {
			name = entrants
			limit = {
				is_ai = yes
				is_alive = yes
				is_ruler = no
				has_variable = oumma_exam_result
				var:oumma_exam_result >= 1
				NOT = { is_courtier_of = scope:host }
				OR = {
					is_pool_character = yes
					scope:host = { has_activity_intent = oumma_exam_recruit_intent }
				}
			}
			order_by = oumma_exam_score_value
			check_range_bounds = no
			save_scope_as = recruit
		}
	}
}
"""


def results(e):
    deg = "has_variable = oumma_exam_result var:oumma_exam_result"
    e.add(300, {"ilm": ("Les ijâzas sont remises", "The Ijazas Are Granted"), "furu": ("Les cavaliers sont proclamés", "The Riders Are Proclaimed")},
          {"ilm": ("L'encre est encore fraîche. Un à un, les noms sont lus à voix haute, et chaque nouveau diplômé reçoit la feuille où son maître a signé, sous le nom de son propre maître.",
                   "The ink is still wet. One by one, the names are read aloud, and each new graduate receives the sheet their master has signed, beneath the name of the master's own master."),
           "furu": ("La poussière retombe. Un à un, les noms sont criés sur le maydân, et chaque nouveau diplômé reçoit une lance des mains de son maître.",
                    "The dust settles. One by one, the names are cried across the maydan, and each new graduate receives a lance from their master's hands.")},
          ("root", "war_over_tie"), [
              (("[recruit.GetFirstName] servira à ma cour.", "[recruit.GetFirstName] will serve at my court."),
               "add_courtier = scope:recruit\nscope:recruit = { add_opinion = { target = root modifier = grateful_opinion opinion = 25 } }\nif = {\n\tlimit = { NOT = { has_activity_intent = oumma_exam_recruit_intent } }\n\tremove_short_term_gold = minor_gold_value\n}\n",
               100, "", f"{HOST}\nexists = scope:recruit"),
              (("C'était un grand jour.", "It was a great day."), "", 60),
          ], right=("scope:first_place_entrant", "war_over_win"), cooldown=False, immediate=RESULT,
          extra_desc=[
              (HOST, ("\n\nLe calme revient dans ma ville. On parlera de ces journées, et de celui qui les a rendues possibles.", "\n\nCalm returns to my city. People will speak of these days, and of the one who made them possible.")),
              (f"{deg} >= 3", ("\n\nMon nom n'est pas lu. On m'a exclu, et tout le monde s'en souviendra.", "\n\nMy name is not read. I was expelled, and everyone will remember it.")),
              (f"{deg} = 2", ("\n\nMon nom est lu parmi les premiers, avec une mention. Je n'entends plus rien d'autre.", "\n\nMy name is read among the first, with a distinction. I hear nothing else.")),
              (f"{deg} = 1", ("\n\nMon nom est lu ! Je suis reçu.", "\n\nMy name is read! I have passed.")),
              (f"{deg} = 0", ("\n\nLa lecture s'achève. Mon nom n'a pas été prononcé. Je devrai revenir dans trois ans.", "\n\nThe reading ends. My name was not spoken. I shall have to come back in three years.")),
              ("always = yes", ("\n\nLa foule se disperse en discutant des résultats.", "\n\nThe crowd disperses, arguing over the results.")),
          ],
          after="trigger_event = { id = oumma_exam.0301 days = 30 }\n")
    # Les points restent au tableau tant que la fenêtre est ouverte ; on les efface un mois plus tard.
    # Un nouvel examen commencé entre-temps les a déjà remis à zéro (oumma_exam_add_entrant_effect).
    e.out.append(f"""{NS}.0301 = {{
	hidden = yes
	trigger = {{
		NOT = {{
			involved_activity ?= {{
				OR = {{
					has_activity_type = activity_oumma_majlis
					has_activity_type = activity_oumma_furusiyya
				}}
			}}
		}}
	}}
	immediate = {{
		imperial_examination_clean_up_variables_effect = yes
		oumma_exam_clean_character_effect = yes
	}}
}}

""")
    # Un évènement ordinaire : le secret peut être révélé des années plus tard, loin de toute activité
    rem = "\n".join(f"if = {{ limit = {{ has_trait = {t} }} remove_trait = {t} }}" for t in
                    ("oumma_mujtahid", "oumma_faqih", "oumma_talib", "oumma_ustadh", "oumma_muallim", "oumma_faris"))
    e.add(900, ("Un diplôme volé", "A Stolen Diploma"),
          ("On murmure dans les mosquées et dans les casernes que mon diplôme est une fraude. Les maîtres l'ont annulé. Ceux qui m'appelaient « maître » hier changent de trottoir.",
           "Word goes round the mosques and barracks that my diploma is a fraud. The masters have revoked it. Those who called me \"master\" yesterday cross the street."),
          ("root", "shame"), [
              (("La honte me suivra longtemps.", "The shame will follow me for long."),
               f"add_prestige = major_prestige_loss\n{rem}\nremove_variable ?= oumma_exam_master\noumma_ijaza_merit_effect = yes\n", 100),
          ], cooldown=False, bg="corridor_day", kind="character_event")


def on_actions():
    def pool(name, ids):
        return f"{name} = {{\n\ttrigger = {{ involved_activity ?= scope:activity }}\n\trandom_events = {{\n" + "".join(
            f"\t\t100 = {NS}.{i:04d}\n" for i in ids) + "\t}\n}\n\n"
    return (f"""
# D'après imperial_examination_on_actions.txt : un évènement au plus par semaine et par présent.
oumma_exam_opening = {{
	effect = {{
		scope:activity = {{
			every_attending_character = {{
				limit = {{
					location = scope:activity.activity_location
					OR = {{
						is_ai = no
						is_in_guest_subset = {{ name = entrants }}
						is_in_guest_subset = {{ name = imperial_examiners }}
						this = scope:host
					}}
				}}
				if = {{
					limit = {{ this = scope:host }}
					trigger_event = {NS}.0002
				}}
				else_if = {{
					limit = {{ is_in_guest_subset = {{ name = entrants }} }}
					trigger_event = {NS}.0001
				}}
				else_if = {{
					limit = {{ is_in_guest_subset = {{ name = imperial_examiners }} }}
					trigger_event = {NS}.0003
				}}
				else = {{ trigger_event = {NS}.0004 }}
			}}
		}}
	}}
}}

# Le grand examen des califes et des empereurs IA (E-137)
yearly_playable_pulse = {{ on_actions = {{ oumma_exam_grand_host_yearly }} }}

oumma_exam_grand_host_yearly = {{
	trigger = {{
		is_ai = yes
		highest_held_title_tier > tier_barony
		oumma_exam_ai_grand_host_trigger = yes
		oumma_is_muslim_trigger = yes
		NOT = {{ has_variable = oumma_exam_grand_wait }}
		is_available_quick = {{
			adult = yes
			alive = yes
			travel = no
			imprisoned = no
			incapable = no
		}}
		is_in_activity = no
	}}
	effect = {{ oumma_exam_ai_host_grand_effect = yes }}
}}

""" + pool("oumma_exam_assembly_pulse", [10, 11, 20, 21, 22, 30, 31, 40, 41])
            + pool("oumma_exam_preparation_pulse", [50, 51, 60, 61, 62, 63, 64, 65, 66, 67, 70, 71, 80, 81])
            + pool("oumma_exam_trial_candidate_pulse", [100, 101, 102, 110, 111, 112])
            + pool("oumma_exam_trial_other_pulse", [120, 121, 122, 123, 130, 131]))


def build(L):
    e = Ev(L)
    duels = "".join(duel(t, m, sk, BONUS[t]) for t, (_, sk, _) in TESTS.items() for m in MODES)
    fb = [("scope:activity = { exists = var:oumma_exam_final_kind var:oumma_exam_final_kind = flag:%s }", 12)]
    for m, kind in (("plain", None), ("safe", "useful"), ("bold", "hard")):
        duels += duel("final", m, "learning diplomacy martial", [(fb[0][0] % kind, 12)] if kind else [])
    opening(e)
    assembly(e)
    preparation(e)
    trials(e)
    final(e)
    results(e)
    return "".join(e.out), on_actions(), HELPERS + duels
