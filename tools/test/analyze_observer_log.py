#!/usr/bin/env python3
"""Analyse du journal de la campagne 2 (observateur) du mod « Le Destin de l'Oumma ».

Usage :
    python3 tools/test/analyze_observer_log.py chemin/vers/debug.log [--start 867] [--accords on|off]
                                               [--campagne mecaniques|equilibre] [--md rapport.md]

Le mod écrit des lignes « OUMMA|v=0.4.10|clé=valeur » dans logs/debug.log quand la règle
« Journal de test » est active. Ce script lit ces lignes, reconstruit une photo par an
(événement YEAR) et vérifie les cibles d'équilibre du plan (EQU-01).
Code de sortie : 0 si tout passe, 1 si au moins un critère échoue, 2 si le journal est vide.
"""
import argparse
import pathlib
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "gen"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # copie autonome : fronts.py à côté
from fronts import FRONTS as _TABLE  # noqa: E402

# Fronts de base : toujours éveillés, donc toujours journalisés. Les fronts réveillés sont listés à part.
FRONTS = [f["key"] for f in _TABLE if f["core"]]
ALL_FRONTS = [f["key"] for f in _TABLE]
PHASES = ["caliphate", "coexistence", "fragmentation", "sultans", "crisis", "renewal"]
LINE = re.compile(r"OUMMA\|v=([\d.]+)\|(.*)$")
DATE = re.compile(r"\b(\d{3,4})\.(\d{1,2})\.(\d{1,2})\b")

# Cibles (plan, EQU-01)
CAMPAIGN_YEARS = 100
MIN_PHASES_PER_FRONT = 3
MAX_PHASE_YEARS = 80
MIN_AVG_PHASE_YEARS = 8  # 0.8.8 : une phase doit durer, pas basculer chaque année
UNITED_MIN, UNITED_MAX = 0, 2
# L06 : couches L01–L05 (règle « Accords négociés »), lignes « OUMMA|v=…|l06|… »
L06_MIN_ORDER_YEARS = 2   # hystérésis L03-1 : 2 bilans concordants
# Grand Dar : traces attendues dans la campagne « mécaniques ». Une trace d'envoi ou d'acceptation
# d'offre ne prouve pas l'entrée ; seules les traces écrites après l'effet réel comptent ici.
COVERAGE = [
    ("parcours négocié", "grand_dar_diplomatic"),
    ("parcours califal", "grand_dar_religious"),
    ("parcours dynastique", "grand_dar_dynastic"),
    ("parcours militaire", "grand_dar_military"),
    ("succession", "grand_dar_succession"),
    ("confirmation des chartes", "grand_dar_charters_confirmed"),
    ("proclamation", "grand_dar_proclaimed"),
    ("perte du socle", "grand_dar_fractured"),
    ("rétablissement", "grand_dar_reunited"),
    ("mandat des Localités", "caliphal_localities_mandate_ratified"),
    ("inscription du Diyar Rabia", "caliphal_localities_pilot_registration_completed"),
    ("première réforme, Localités", "caliphal_localities_pilot_reform_ratified"),
    ("deuxième réforme, civil et commandement", "caliphal_separation_ratified"),
    ("nomination d'un commandant", "caliphal_military_commander_appointed"),
    ("troisième réforme, Justice et cultes", "caliphal_justice_ratified"),
    ("nomination d'un cadi", "caliphal_justice_qadi_appointed"),
    ("quatrième réforme, Administration califale", "caliphal_constitution_ratified"),
    ("adoption du gouvernement califal", "caliphal_government_adopted"),
    ("investiture du successeur", "caliphal_investiture_confirmed"),
]
# Lots de la 0.9.1 : l'IA choisit seule ces actions, leur absence est un avertissement, pas un échec.
COVERAGE_091 = [
    ("mission confiée", "caliphal_mission_given"),
    ("mission réussie", "caliphal_mission_succeeded"),
    ("mission échouée", "caliphal_mission_failed"),
    ("promotion", "caliphal_officer_promoted"),
    ("mérite natif des officiers", "caliphal_service_merit_active"),
    ("révocation", "caliphal_officer_dismissed"),
    ("compétence étendue", "caliphal_jurisdiction_extended"),
    ("vote rejeté", "caliphal_vote_rejected"),
    ("maison courtisée", "caliphal_house_courted"),
    ("intrigue de maison", "caliphal_house_scheme_resolved"),
    ("intrigue contre un officier", "caliphal_officer_scheme_resolved"),
    ("extension des Localités", "caliphal_localities_extended"),
    ("refus d'aide mémorisé", "grand_dar_help_refused"),
    ("proclamation perdue", "grand_dar_proclamation_lost"),
    ("socle perdu", "grand_dar_foundation_lost"),
    ("dissolution par abandon de la foi", "grand_dar_faith_left"),
    ("couronne transmise au prétendant", "grand_dar_crown_transferred"),
    ("guerre pour la couronne", "grand_dar_crown_war"),
]
QA_LINE = re.compile(r"OUMMA_QA_AI\|interaction=(\w+)\|stage=(\w+)")
TIMELINE_LINE = re.compile(r"OUMMA_QA\|timeline=(\w+)\|status=(\w+)")
L06_MIN_CIV_YEARS = 3     # hystérésis L04-1 : 3 bilans (la crise peut entrer tout de suite)


def parse(path):
    runs, cur, last_event = [], None, None
    version = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            q = QA_LINE.search(raw)
            if q:
                if cur is not None:
                    cur["qa_ai"][q.groups()] += 1
                continue
            t = TIMELINE_LINE.search(raw)
            if t:
                if cur is not None:
                    cur["timeline"].append(t.groups())
                continue
            m = LINE.search(raw.rstrip("\n"))
            if not m:
                # Ligne de date écrite par debug_log_date juste après un événement.
                d = DATE.search(raw)
                if d and last_event in ("YEAR", "RUN_START", "L06_YEAR") and cur is not None:
                    y = int(d.group(1))
                    if last_event == "YEAR" and cur["years"]:
                        cur["years"][-1]["date"] = y
                    elif last_event == "L06_YEAR" and cur["l06"]:
                        cur["l06"][-1]["date"] = y
                    elif last_event == "RUN_START":
                        cur["start_date"] = y
                    last_event = None
                continue
            version = m.group(1)
            kv = dict(p.split("=", 1) for p in m.group(2).split("|") if "=" in p)
            ev = kv.get("event")
            # Des événements peuvent précéder RUN_START dans le même journal.
            if cur is None or (ev == "RUN_START" and (cur["checks"] or cur["years"] or cur["l06"])):
                cur = {"version": version, "checks": [], "years": [], "events": Counter(),
                       "start_date": None, "fails": [], "l06": [], "dar_timeline": [], "qa_ai": Counter(), "timeline": []}
                runs.append(cur)
            if ev == "RUN_START":
                last_event = ev
                continue
            if ev == "L06_YEAR":
                cur["l06"].append({"date": None, "front": {}, "vals": {}})
                last_event = ev
                continue
            if m.group(2).startswith("l06|"):
                if any("FAIL" in v for v in kv.values()):
                    cur["fails"].append(m.group(2))
                if cur["l06"]:
                    snap6 = cur["l06"][-1]
                    if "front" in kv:
                        snap6["front"].setdefault(kv["front"], {}).update({k: v for k, v in kv.items() if k != "front"})
                    elif "kind" in kv:
                        snap6["vals"]["kind_" + kv["kind"]] = kv.get("titles", "?")
                    else:
                        snap6["vals"].update(kv)
                        if kv.get("dar") in ("yes", "no"):
                            cur["dar_timeline"].append(kv["dar"])
                continue
            if ev == "YEAR":
                cur["years"].append({"phase": {}, "stability": {}, "vals": {}, "date": None})
                last_event = ev
                continue
            if ev:
                cur["events"][ev] += 1
                if ev in ("dar_founded", "dar_dissolved"):
                    cur["dar_timeline"].append(ev)
                last_event = ev
                continue
            if "check" in kv:
                cur["checks"].append((kv["check"], kv.get("status", "?")))
                continue
            if any("FAIL" in v for v in kv.values()):
                cur["fails"].append(m.group(2))
            if not cur["years"]:
                continue
            snap = cur["years"][-1]
            if "front" in kv and "phase" in kv:
                snap["phase"][kv["front"]] = kv["phase"]
            elif "front" in kv and any(i in kv for i in ("cohesion", "authority", "prosperity", "pressure")):
                for i in ("cohesion", "authority", "prosperity", "pressure"):
                    if i in kv:
                        snap.setdefault("ind", {}).setdefault(kv["front"], {})[i] = kv[i]
            elif "front" in kv and "stability" in kv:
                snap["stability"][kv["front"]] = kv["stability"]
            else:
                snap["vals"].update(kv)
    return runs, version


def analyse(run, start, accords=None, campagne=None):
    res = {"ok": True, "lines": []}

    def out(status, text):
        if status == "FAIL":
            res["ok"] = False
        res["lines"].append(f"[{status}] {text}")

    for name, status in run["checks"]:
        out("PASS" if status == "PASS" else ("INFO" if status.startswith("SKIP") else "FAIL"),
            f"contrôle de départ {name} : {status}")
    for f in run["fails"]:
        out("FAIL", f"valeur hors plage dans le journal : {f}")

    def tune(status, text):
        """Cible d'équilibre : sans valeur de verdict quand l'initiative de l'IA est renforcée."""
        out("WARN" if status == "FAIL" and campagne == "mecaniques" else status, text)

    analyse_campaign(run, campagne, out)
    if not run["years"]:
        out("FAIL", "aucune photo annuelle (YEAR) : la situation a-t-elle démarré ? la règle « Journal de test » est-elle active ?")
        return res
    first = run["start_date"] or start
    dates = [y["date"] for y in run["years"]]
    if (None in dates or dates[0] not in (first, first + 1)
            or dates[-1] < first + CAMPAIGN_YEARS
            or any(b != a + 1 for a, b in zip(dates, dates[1:]))):
        out("FAIL", f"couverture YEAR incomplète : relevés datés et consécutifs attendus de {first} (ou {first + 1}) à {first + CAMPAIGN_YEARS} au moins")
    if any(not set(FRONTS).issubset(y["phase"]) for y in run["years"]):
        out("FAIL", "au moins un relevé YEAR ne contient pas les phases de tous les fronts de base")
    # Les dates estimées servent à afficher les tendances d'un journal incomplet.
    years = [dict(y, date=y["date"] if y["date"] is not None else first + i)
             for i, y in enumerate(run["years"])]
    res["lines"].append(f"[INFO] {len(years)} photos annuelles, de {years[0]['date']} à {years[-1]['date']}")

    # Indicateurs : plage observée par front de base (tranches de 20)
    for fr in FRONTS:
        rng = []
        for i in ("cohesion", "authority", "prosperity", "pressure"):
            vals = [int(y["ind"][fr][i]) for y in years if y.get("ind", {}).get(fr, {}).get(i, "").isdigit()]
            rng.append(f"{i} {min(vals)}-{max(vals)}" if vals else f"{i} absent")
        res["lines"].append(f"[INFO] front {fr} : " + ", ".join(rng))

    # Fronts réveillés en cours de partie (fronts en sommeil)
    woken = sorted({k for y in years for k in y["phase"] if k not in FRONTS})
    res["lines"].append(f"[INFO] fronts réveillés pendant la partie : {', '.join(woken) if woken else 'aucun'}")

    # Phases par front
    for fr in FRONTS:
        seq = [(y["date"], y["phase"].get(fr)) for y in years if y["phase"].get(fr)]
        if not seq:
            out("FAIL", f"front {fr} : aucune phase journalisée")
            continue
        visited, spans = [], []
        start_y, prev = seq[0]
        for d, p in seq[1:]:
            if p != prev:
                spans.append((prev, start_y, d))
                start_y, prev = d, p
        spans.append((prev, start_y, seq[-1][0]))
        for p, a, b in spans:
            if p not in visited:
                visited.append(p)
        longest = max(spans, key=lambda s: s[2] - s[1])
        txt = " → ".join(f"{p} ({b - a} a)" for p, a, b in spans)
        tune("PASS" if len(set(visited)) >= MIN_PHASES_PER_FRONT else "FAIL",
             f"front {fr} : {len(set(visited))} phases distinctes (cible ≥ {MIN_PHASES_PER_FRONT}) : {txt}")
        dur = longest[2] - longest[1]
        # La dernière période peut être tronquée par la fin du test : on ne la compte que si elle dépasse déjà la limite.
        tune("PASS" if dur <= MAX_PHASE_YEARS else "FAIL",
             f"front {fr} : phase la plus longue {longest[0]} = {dur} ans (cible ≤ {MAX_PHASE_YEARS})")
        done = spans[:-1]  # la dernière phase est encore en cours
        if done:
            avg = sum(b - a for _, a, b in done) / len(done)
            tune("PASS" if avg >= MIN_AVG_PHASE_YEARS else "FAIL",
                 f"front {fr} : durée moyenne d'une phase terminée = {avg:.1f} ans (cible ≥ {MIN_AVG_PHASE_YEARS})")
        bad = [p for _, p in seq if p not in PHASES]
        if bad:
            out("FAIL", f"front {fr} : phases inconnues {sorted(set(bad))}")

    # Unité
    united = [y["vals"].get("united") for y in years]
    transitions = sum(1 for a, b in zip(united, united[1:]) if a == "no" and b == "yes")
    if united and united[0] == "yes":
        transitions += 1
    tune("PASS" if UNITED_MIN <= transitions <= UNITED_MAX else "FAIL",
         f"Oumma unie : {transitions} fois (cible {UNITED_MIN} à {UNITED_MAX})")
    unity = Counter(y["vals"].get("unity") for y in years if y["vals"].get("unity"))
    res["lines"].append(f"[INFO] répartition de l'unité (années par tranche) : {dict(sorted(unity.items()))}")
    leg = Counter(y["vals"].get("caliph_legitimacy") for y in years if y["vals"].get("caliph_legitimacy"))
    res["lines"].append(f"[INFO] légitimité du calife (années par tranche) : {dict(sorted(leg.items()))}")

    # Dar al-Islam
    dai = [(y["date"], y["vals"].get("dar_al_islam")) for y in years]
    founded = next((d for d, v in dai if v == "held"), None)
    res["lines"].append(f"[INFO] Dar al-Islam : {'fondé vers ' + str(founded) if founded else 'jamais fondé dans cette partie'}"
                        " (cible : fondé dans 30 à 60 % des parties, à agréger sur plusieurs essais)")

    # Usage des mécaniques par l'IA (dernière photo)
    last = years[-1]["vals"]
    for k in sorted(k for k in last if k.startswith("rulers_with_") or k.endswith("_total") or k in
                    ("invasions_count", "mamluk_revolts", "dhimmi_unrests", "phase_changes")):
        res["lines"].append(f"[INFO] fin de partie {k} = {last[k]}")
    usage = {k: v for k, v in last.items() if k.startswith("rulers_with_")}
    for k, v in usage.items():
        if v.startswith("0"):
            out("WARN", f"l'IA n'utilise pas {k.replace('rulers_with_', '')} (dernière photo : {v})")
    for ev, n in sorted(run["events"].items()):
        res["lines"].append(f"[INFO] événements {ev} : {n}")
    analyse_l06(run, first, dates, accords, out, res)
    return res


def analyse_campaign(run, campagne, out):
    """Couverture de la campagne « mécaniques », neutralité de la campagne « équilibre »."""
    for name in sorted({n for n, _ in run["qa_ai"]}):
        out("INFO", f"IA {name} : " + ", ".join(
            f"{run['qa_ai'][name, stage]} {label}" for stage, label in
            (("sent", "envois"), ("accepted", "acceptations"), ("declined", "refus"))))
    if campagne == "equilibre" and run["qa_ai"]:
        out("FAIL", "initiative d'observation renforcée active : cette partie ne mesure pas l'équilibre")
    if campagne == "equilibre" and run["timeline"]:
        out("FAIL", "scénario observateur actif : cette partie ne mesure pas l'équilibre")
    if campagne != "mecaniques":
        return
    if not run["qa_ai"]:
        out("WARN", "aucune trace OUMMA_QA_AI : la règle d'initiative renforcée est-elle active ?")
    if not run["timeline"]:
        out("WARN", "aucune étape du scénario observateur : la règle est-elle active ?")
    for step in dict.fromkeys(s for s, _ in run["timeline"]):
        states = [state for s, state in run["timeline"] if s == step]
        out("FAIL" if "KO" in states or "OK" not in states else "PASS",
            f"scénario {step} : " + ("étape exécutée" if "OK" in states and "KO" not in states else "étape manquée, voir debug.log"))
    for label, event in COVERAGE:
        n = run["events"].get(event, 0)
        out("PASS" if n else "FAIL", f"couverture {label} : " + (f"{n} trace(s)" if n else "non couvert, à jouer à la main"))
    for label, event in COVERAGE_091:
        n = run["events"].get(event, 0)
        out("PASS" if n else "WARN", f"couverture 0.9.1 {label} : " + (f"{n} trace(s)" if n else "non couvert, à jouer à la main"))
    dissolved = refounded = False
    for item in run["dar_timeline"]:
        if item == "dar_dissolved":
            dissolved = True
        elif item == "dar_founded" and dissolved:
            refounded = True
    out("PASS" if refounded else "FAIL",
        "couverture refondation : " + ("fondation relevée après une dissolution" if refounded else "non couvert, à jouer à la main"))


def spans_of(seq):
    """[(date, valeur)] → [(valeur, début, fin)] ; la dernière période est en cours."""
    if not seq:
        return []
    spans, (start_y, prev) = [], seq[0]
    for d, v in seq[1:]:
        if v != prev:
            spans.append((prev, start_y, d))
            start_y, prev = d, v
    spans.append((prev, start_y, seq[-1][0]))
    return spans


def analyse_l06(run, first, dates, accords, out, res):
    """L06 : ordre politique (L03), état civilisationnel (L04), liens (L05), Dar (L02), accords (L01)."""
    snapshots = run["l06"]
    if accords == "off":
        if snapshots or run["dar_timeline"]:
            out("FAIL", "traces d'Accords négociés présentes malgré --accords off")
        else:
            out("INFO", "L01–L05 : campagne déclarée sans Accords négociés")
        return
    if not snapshots:
        version = tuple(map(int, run["version"].split(".")))
        if accords == "on" or version >= (0, 9) or run["dar_timeline"]:
            out("FAIL", "aucun relevé L06 : vérifier la collecte avec Accords négociés, ou indiquer --accords off pour la campagne sans la règle")
        else:
            out("INFO", "L01–L05 : journal d'une version antérieure à la 0.9.0")
        return

    if [y["date"] for y in snapshots] != dates or None in dates:
        out("FAIL", "couverture L06 incomplète : un relevé daté est attendu pour chaque année YEAR")
    accord_keys = ("signers", "kind_recognition", "kind_protection", "kind_support", "kind_dar_member")
    if any(y["vals"].get("dar") not in ("yes", "no")
           or any(y["vals"].get(k) in (None, "?") for k in accord_keys)
           or (y["vals"].get("dar") == "yes" and "dar_members" not in y["vals"])
           for y in snapshots):
        out("FAIL", "au moins un relevé L06 est incomplet pour le Dar ou les accords")
    if any(not any(key in y["front"].get(front, {}) for y in snapshots)
           for front in FRONTS for key in ("order", "civ")):
        out("FAIL", "données L06 d'ordre ou de civilisation absentes pour au moins un front de base")
    years = [dict(y, date=y["date"] if y["date"] is not None else first + i)
             for i, y in enumerate(snapshots)]
    res["lines"].append(f"[INFO] L01–L05 : {len(years)} relevés, de {years[0]['date']} à {years[-1]['date']}")
    # Dar politique (L02)
    dar = [(y["date"], y["vals"].get("dar")) for y in years if y["vals"].get("dar")]
    dar_years = sum(1 for _, v in dar if v == "yes")
    founded, dissolved = run["events"].get("dar_founded", 0), run["events"].get("dar_dissolved", 0)
    res["lines"].append(f"[INFO] Dar politique : {dar_years} année(s) sur {len(dar)}, {founded} fondation(s), {dissolved} dissolution(s)")
    # Une reprise peut commencer après la fondation. Le premier relevé ou
    # événement établit l'état initial connu, puis les transitions sont ordonnées.
    state = None
    for item in run["dar_timeline"]:
        if item in ("yes", "no"):
            if state is not None and item != state:
                out("WARN", "Dar : un relevé change d'état sans transition journalisée")
            state = item
        else:
            next_state = "yes" if item == "dar_founded" else "no"
            if state == next_state:
                out("FAIL", "Dar : fondation alors que le Dar existe déjà" if next_state == "yes"
                    else "Dar : dissolution alors qu'aucun Dar n'est actif")
            state = next_state
    mem = Counter(y["vals"].get("dar_members") for y in years if y["vals"].get("dar_members"))
    if mem:
        res["lines"].append(f"[INFO] membres actifs du Dar (années par palier) : {dict(sorted(mem.items()))}")
    # Accords (L01)
    for k in accord_keys:
        c = Counter(y["vals"].get(k) for y in years if y["vals"].get(k))
        res["lines"].append(f"[INFO] accords {k} (années par palier) : {dict(sorted(c.items()))}")
    if all(y["vals"].get("signers") == "0" for y in years):
        out("WARN", "aucun accord L01 de toute la partie : l'IA n'utilise pas les interactions (réglage)")
    # Fronts : ordre, civilisation, liens
    fronts = sorted({f for y in years for f in y["front"]})
    for fr in fronts:
        parts = []
        for key, mini, label in (("order", L06_MIN_ORDER_YEARS, "ordre"), ("civ", L06_MIN_CIV_YEARS, "civilisation")):
            seq = [(y["date"], y["front"][fr][key]) for y in years if y["front"].get(fr, {}).get(key)]
            sp = spans_of(seq)
            if not sp:
                continue
            parts.append(f"{label} " + " → ".join(f"{v} ({b - a} a)" for v, a, b in sp))
            short = [(v, b - a) for v, a, b in sp[:-1] if b - a < mini and not (key == "civ" and v == "crisis")]
            if short:
                out("WARN", f"front {fr} : {label} tenu moins de {mini} ans hors fin de partie {short} (hystérésis ?)")
        links = Counter(y["front"][fr]["links"] for y in years if y["front"].get(fr, {}).get("links"))
        if links:
            parts.append(f"liens {dict(sorted(links.items()))}")
        if parts:
            res["lines"].append(f"[INFO] front {fr} : " + " ; ".join(parts))
    crisis = sum(1 for y in years for f in y["front"].values() if f.get("civ") == "crisis")
    total = sum(1 for y in years for f in y["front"].values() if f.get("civ"))
    if total:
        share = crisis / total
        res["lines"].append(f"[INFO] part des années-fronts en crise L04 : {share:.0%}")
        if share > 0.5:
            out("WARN", "plus de la moitié des années-fronts en crise L04 : seuils à régler (E-008)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--start", type=int, default=867, help="année de départ en l'absence d'une date RUN_START")
    ap.add_argument("--accords", choices=("on", "off"), help="état attendu de la règle Accords négociés")
    ap.add_argument("--campagne", choices=("mecaniques", "equilibre"),
                    help="mecaniques : couverture du Grand Dar ; equilibre : refuse l'initiative renforcée")
    ap.add_argument("--md", help="écrire aussi le rapport en Markdown")
    a = ap.parse_args()
    runs, version = parse(a.log)
    if not runs:
        print("Aucune ligne OUMMA| dans ce journal. Vérifier la règle « Journal de test » et le chemin du fichier.")
        return 2
    report, ok = [f"# Rapport campagne 2 (mod v{version})", ""], True
    for i, run in enumerate(runs, 1):
        r = analyse(run, a.start, a.accords, a.campagne)
        ok &= r["ok"]
        report += [f"## Partie {i} : {'RÉUSSIE' if r['ok'] else 'ÉCHEC'}", ""] + [f"- {l}" for l in r["lines"]] + [""]
    report.append(f"**Bilan : {'tous les critères passent' if ok else 'au moins un critère échoue'}.**")
    text = "\n".join(report)
    print(text)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
