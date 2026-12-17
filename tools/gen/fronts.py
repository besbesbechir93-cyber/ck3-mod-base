"""Table unique des fronts du Destin de l'Oumma.

Tous les générateurs (situation, régions, effets, événements, textes, tests) lisent cette table.
Ajouter un front = ajouter une ligne ici puis relancer les générateurs : aucun autre code à écrire.

Champs d'un front :
  coa       titre dont le blason illustre le front dans la fenêtre
  key       clé courte (sous-région oumma_front_<key>, flag:<key>, région oumma_region_<key>)
  fr, en    nom affiché
  dfr, den  description courte
  kingdoms  royaumes de jure qui composent le front (les régions ne doivent pas se chevaucher)
  core      True : front de base, toujours éveillé. False : front en sommeil, réveillé par la bannière
  color     couleur sur la carte (0-255)
  history   phases de départ (avant 900, avant 1100, avant 1250) ; None = selon la stabilité
  steppe    front exposé aux invasions des steppes
  raids     fenêtres d'invasions historiques : (début, fin, multiplicateur)
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

CORE = [
    dict(key="iberia", coa="k_andalusia", fr="Al-Andalus", en="Al-Andalus",
         dfr="Toute l'Hispanie : Al-Andalus et les royaumes chrétiens du Nord",
         den="All of Hispania: Al-Andalus and the Christian kingdoms of the north",
         kingdoms=["k_andalusia", "k_badajoz", "k_valencia", "k_castille", "k_aragon", "k_navarra", "k_asturias",
                   "k_leon", "k_spanish_galicia", "k_portugal"],
         color=(230, 120, 30), history=("coexistence", "fragmentation", "sultans"), steppe=False, raids=[]),
    dict(key="maghreb", coa="k_maghreb", fr="Maghreb et Sicile", en="Maghreb and Sicily",
         dfr="Du Maroc à la Cyrénaïque, avec le Sahara, les Canaries et la Sicile",
         den="From Morocco to Cyrenaica, with the Sahara, the Canaries and Sicily",
         kingdoms=["k_maghreb", "k_canarias", "k_tahert", "k_africa", "k_anbiya", "k_sahara", "k_trinacria", "k_sicily"],
         color=(240, 210, 60), history=("fragmentation", "sultans", "sultans"), steppe=True, raids=[(1045, 1070, 3)]),
    dict(key="levant", coa="k_egypt", fr="Égypte et Levant", en="Egypt and the Levant",
         dfr="Le Nil, la Syrie et la Palestine", den="The Nile, Syria and Palestine",
         kingdoms=["k_israel", "k_egypt", "k_jerusalem", "k_syria"],
         color=(60, 170, 80), history=("fragmentation", "crisis", "sultans"), steppe=False, raids=[]),
    dict(key="anatolia", coa="k_rum", fr="Anatolie, Arménie et Caucase", en="Anatolia, Armenia and the Caucasus",
         dfr="L'Asie byzantine, l'Arménie, la Géorgie, la Crète et Chypre",
         den="Byzantine Asia, Armenia, Georgia, Crete and Cyprus",
         kingdoms=["k_saruhan", "k_tekke", "k_trebizond", "k_ottoman", "k_rum", "k_mentese", "k_karaman", "k_germiyan",
                   "k_eretnid", "k_aydin", "k_candar", "k_krete", "k_cyprus", "k_nikaea", "k_anatolia", "k_pontus",
                   "k_armenia", "k_georgia", "k_armenian_principality", "k_old_armenia"],
         color=(150, 60, 170), history=("sultans", "sultans", "sultans"), steppe=True, raids=[(1060, 1100, 3)]),
    dict(key="iraq", coa="k_mesopotamia", fr="Irak et Arabie", en="Iraq and Arabia",
         dfr="Bagdad, la Djézireh, les villes saintes et le Yémen", den="Baghdad, the Jazira, the holy cities and Yemen",
         kingdoms=["k_mesopotamia", "k_jazira", "k_arabia", "k_yemen"],
         color=(200, 40, 40), history=("fragmentation", "sultans", "renewal"), steppe=True, raids=[(1215, 1260, 4)]),
    dict(key="iran", coa="k_persia", fr="Iran", en="Iran",
         dfr="La Perse, le Khorassan, le Daylam, le Makran et Kaboul", den="Persia, Khorasan, Daylam, Makran and Kabul",
         kingdoms=["k_persia", "k_khorasan", "k_daylam", "k_makran", "k_kabulistan"],
         color=(40, 110, 210), history=("fragmentation", "sultans", "fragmentation"), steppe=True,
         raids=[(1030, 1060, 3), (1215, 1260, 4)]),
    dict(key="transoxiana", coa="k_transoxiana", fr="Transoxiane", en="Transoxiana",
         dfr="Boukhara, Samarcande, le Khwarezm et le pays oghouz", den="Bukhara, Samarkand, Khwarazm and the Oghuz lands",
         kingdoms=["k_khotan", "k_oghuz_il", "k_syr_darya", "k_transoxiana"],
         color=(30, 190, 190), history=("renewal", "sultans", "sultans"), steppe=True,
         raids=[(1030, 1060, 3), (1215, 1260, 4)]),
]

BALKANS = dict(key="balkans", coa="e_byzantium", fr="Balkans", en="Balkans", dfr="Grèce, Bulgarie, Serbie, Croatie et Venise",
               den="Greece, Bulgaria, Serbia, Croatia and Venice",
               kingdoms=["k_thessalonika", "k_epirus", "k_hellas", "k_croatia", "k_serbia", "k_bosnia", "k_albania",
                         "k_bulgaria", "k_venice"], steppe=False)

# Empires découpés entre les fronts de base (le reste devient un front en sommeil)
SPLIT = {"e_spain", "e_maghreb", "e_arabia", "e_byzantium", "e_persia", "e_turan"}
STEPPE_EMPIRES = {"e_caspian-pontic_steppe", "e_volga-ural", "e_tartaria", "e_rajastan", "e_russia", "e_carpathia"}
NAME_FIX = {"e_brunei": ("Brunei", "Brunei")}


def _dormant():
    data = json.loads((HERE / "empires.json").read_text(encoding="utf-8"))
    out = [BALKANS]
    for e, v in data.items():
        if e in SPLIT:
            continue
        fr, en = NAME_FIX.get(e, (v["name"], v["en"]))
        out.append(dict(key=e[2:].replace("-", "_"), coa=e, fr=fr, en=en,
                        dfr="Empire de jure : " + ", ".join(n for _, n in v["k"]),
                        den="De jure empire: " + ", ".join(n for _, n in v["k_en"]),
                        kingdoms=[k for k, _ in v["k"]], steppe=e in STEPPE_EMPIRES))
    for i, f in enumerate(out):
        # Gris neutre presque uniforme : hors du cycle, le reste du monde ne doit pas ressembler à des fronts
        g = 78 if i % 2 else 70
        f.update(core=False, color=(g, g, g), history=None, raids=[])
    return out


FRONTS = [dict(f, core=True) for f in CORE] + _dormant()


def check():
    seen = {}
    for f in FRONTS:
        for k in f["kingdoms"]:
            assert k not in seen, f"{k} dans {seen[k]} et {f['key']}"
            seen[k] = f["key"]
    keys = [f["key"] for f in FRONTS]
    assert len(keys) == len(set(keys))
    assert len(FRONTS) <= 255
    return len(FRONTS)


if __name__ == "__main__":
    print(check(), "fronts dont", sum(f["core"] for f in FRONTS), "de base")
