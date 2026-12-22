"""Régressions de campagne et de reprise du Dar, sans moteur CK3."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from analyze_observer_log import COVERAGE, FRONTS, analyse, parse


class ObserverLogTests(unittest.TestCase):
    def report(self, years=range(867, 968), *, accords=None, l06=True,
               omit_l06=(), omit_dates=(), dar_initial="no", transitions=None,
               omit_tallies=(), omit_base_front=(), version="0.9.0", start=867,
               campagne=None, extra=()):
        transitions = transitions or {}
        prefix = f"OUMMA|v={version}|"
        lines = [prefix + "event=RUN_START", f"{start}.1.1", *extra]
        state = dar_initial
        for year in years:
            phase = ("caliphate" if year < start + 34 else
                     "coexistence" if year < start + 67 else "sultans")
            lines.append(prefix + "event=YEAR")
            if year not in omit_dates:
                lines.append(f"{year}.1.1")
            lines.extend(prefix + f"front={front}|phase={phase}"
                         for front in FRONTS
                         if year not in omit_base_front or front != FRONTS[0])
            for event, state in transitions.get(year, []):
                lines.append(prefix + f"event={event}")
            if not l06 or year in omit_l06:
                continue
            lines.extend((prefix + "event=L06_YEAR", f"{year}.1.1",
                          prefix + f"l06|dar={state}", prefix + "l06|signers=3+"))
            if state == "yes":
                lines.append(prefix + "l06|dar_members=3+")
            for kind in ("recognition", "protection", "support", "dar_member"):
                if year not in omit_tallies or kind != "support":
                    lines.append(prefix + f"l06|kind={kind}|titles=0")
            for front in FRONTS:
                lines.append(prefix + f"l06|front={front}|order=caliphal")
                lines.append(prefix + f"l06|front={front}|civ=apogee")
                lines.append(prefix + f"l06|front={front}|links=0")
        with TemporaryDirectory() as folder:
            log = Path(folder) / "debug.log"
            log.write_text("\n".join(lines) + "\n", encoding="utf-8")
            runs, _ = parse(log)
        self.assertEqual(len(runs), 1)
        return analyse(runs[0], start, accords, campagne)

    def assert_failure(self, report, phrase):
        self.assertFalse(report["ok"], report["lines"])
        self.assertTrue(any(line.startswith("[FAIL]") and phrase in line for line in report["lines"]),
                        report["lines"])

    QA_TRACE = "OUMMA_QA_AI|interaction=oumma_dar_offer_entry_interaction|stage=sent"

    def test_mechanics_campaign_requires_every_path_and_refoundation(self):
        events = [f"OUMMA|v=0.9.0|event={event}" for _, event in COVERAGE]
        cycle = {900: [("dar_founded", "yes")], 910: [("dar_dissolved", "no")], 920: [("dar_founded", "yes")]}
        full = self.report(accords="on", campagne="mecaniques", extra=[self.QA_TRACE, *events], transitions=cycle)
        self.assertTrue(full["ok"], full["lines"])
        for i, (label, _) in enumerate(COVERAGE):
            with self.subTest(missing=label):
                self.assert_failure(self.report(accords="on", campagne="mecaniques", transitions=cycle,
                                                extra=[self.QA_TRACE, *events[:i], *events[i + 1:]]), label)
        once = {900: [("dar_founded", "yes")]}
        self.assert_failure(self.report(accords="on", campagne="mecaniques", transitions=once,
                                        extra=[self.QA_TRACE, *events]), "refondation")

    def test_balance_campaign_rejects_boosted_initiative(self):
        self.assertTrue(self.report(accords="on", campagne="equilibre")["ok"])
        self.assert_failure(self.report(accords="on", campagne="equilibre", extra=[self.QA_TRACE]), "initiative")

    def test_scenario_steps_are_reported_and_excluded_from_balance(self):
        events = [f"OUMMA|v=0.9.0|event={event}" for _, event in COVERAGE]
        cycle = {900: [("dar_founded", "yes")], 910: [("dar_dissolved", "no")], 920: [("dar_founded", "yes")]}
        retry, done, missed = (f"OUMMA_QA|timeline=foundation|status={s}" for s in ("RETRY", "OK", "KO"))
        base = {"accords": "on", "campagne": "mecaniques", "transitions": cycle}
        self.assertTrue(self.report(**base, extra=[self.QA_TRACE, retry, done, *events])["ok"])
        self.assert_failure(self.report(**base, extra=[self.QA_TRACE, retry, *events]), "foundation")
        self.assert_failure(self.report(**base, extra=[self.QA_TRACE, missed, *events]), "foundation")
        self.assert_failure(self.report(accords="on", campagne="equilibre", extra=[done]), "scénario")

    def test_complete_negotiated_campaign_passes(self):
        for accords in (None, "on"):
            with self.subTest(accords=accords):
                self.assertTrue(self.report(accords=accords)["ok"])

    def test_first_annual_pulse_can_be_year_after_start(self):
        self.assertTrue(self.report(years=range(868, 968))["ok"])

    def test_three_snapshots_cannot_pass(self):
        self.assert_failure(self.report(years=[867, 901, 934]), "couverture YEAR incomplète")

    def test_missing_or_duplicate_annual_snapshot_cannot_pass(self):
        for years in ([y for y in range(867, 968) if y != 905],
                      [*range(867, 906), 905, *range(906, 968)]):
            with self.subTest(count=len(years)):
                self.assert_failure(self.report(years=years), "couverture YEAR incomplète")

    def test_missing_date_or_core_phase_cannot_pass(self):
        self.assert_failure(self.report(omit_dates={901}), "couverture YEAR incomplète")
        self.assert_failure(self.report(omit_base_front={901}), "phases de tous les fronts")

    def test_missing_or_partial_negotiated_telemetry_cannot_pass(self):
        self.assert_failure(self.report(l06=False), "aucun relevé L06")
        self.assert_failure(self.report(l06=False, accords="on"), "aucun relevé L06")
        self.assert_failure(self.report(omit_l06={901}), "couverture L06 incomplète")
        self.assert_failure(self.report(omit_tallies={901}), "relevé L06 est incomplet")

    def test_historical_campaign_and_explicitly_disabled_rule_pass(self):
        self.assertTrue(self.report(l06=False, version="0.8.8")["ok"])
        self.assertTrue(self.report(l06=False, accords="off")["ok"])
        self.assert_failure(self.report(accords="off"), "malgré --accords off")

    def test_resumed_dar_can_dissolve_without_a_foundation_in_the_log(self):
        for year in (867, 901):
            with self.subTest(first_dissolution=year):
                report = self.report(dar_initial="yes", transitions={
                    year: [("dar_dissolved", "no")],
                    917: [("dar_founded", "yes")],
                    930: [("dar_dissolved", "no")],
                })
                self.assertTrue(report["ok"], report["lines"])

    def test_dissolution_of_known_inactive_dar_fails(self):
        self.assert_failure(self.report(transitions={901: [("dar_dissolved", "no")]}),
                            "dissolution alors qu'aucun Dar n'est actif")

    def test_duplicate_transitions_fail_even_when_counts_balance(self):
        report = self.report(transitions={
            891: [("dar_founded", "yes"), ("dar_founded", "yes")],
            901: [("dar_dissolved", "no"), ("dar_dissolved", "no")],
        })
        self.assert_failure(report, "fondation alors que le Dar existe déjà")
        self.assert_failure(report, "dissolution alors qu'aucun Dar n'est actif")


if __name__ == "__main__":
    unittest.main()
