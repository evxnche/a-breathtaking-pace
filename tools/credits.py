"""Writes CREDITS.md and pictures.json: where every picture, film and sound in the film came from, who made it, and its licence.
credits.py src lists/pictures_meta.json ."""
import collections, glob, json, os, re, sys
SRC, META, OUT = sys.argv[1:4]
M = json.load(open(META, encoding="utf8")); code = "".join(open(f, encoding="utf8").read() for f in glob.glob(SRC + "/*.py"))
used = sorted(set(re.findall(r'["\s@/]([a-z][a-z0-9_]*~\d+)', code)))
WHO = {  # authors their records leave out, read from the pages themselves
    "c_galileo~2": "Galileo Galilei; Wellcome Collection", "c_phenak~4": "Eadweard Muybridge; animation by trialsanderrors", "c_radial~1": "Stahlkocher", "g_core~5": "H.J. Sommer III, Professor of Mechanical Engineering, Penn State University",
    "g_vacuum~3": "Marcin Wichary; crop by Arnold Reinhold", "n076~0": "Maull & Polyblank; Wellcome Collection", "y_stonehenge~0": "Andrew Dunn",
    # and records that wrap the name in other words
    "c_copern~0": "Nicolaus Copernicus; adapted by Professor marginalia", "c_lotf~2": "Phillip Maiwald (Nikopol)", "c_sno~2": "Courtesy of SNO (Sudbury Neutrino Observatory)", "g_cityg~2": "ISS Expedition 34 crew; NASA Johnson Space Center", "g_core~6": "Bubba73 (Jud McCranie)", "g_eniac~0": "TexasDex",
    "g_enigma~2": "Matt Crypto; adapted by OS", "g_mac~1": "Grm wnr", "g_punch~0": "Gwern; adapted by agr", "g_typewriter~2": "Cbaile19", "h_adam~2": "Michelangelo; photo by gnuckx", "h_board~1": "Joseph A. Carr, JoeTourist.net", "h_rosie~2": "Alfred T. Palmer; restored by Mbz1", "l_fiber~4": "Daniel Photos; adapted by Memphisto",
    "l_guide~0": "ESO/Yuri Beletsky", "l_teslacoil~0": "OneTesla; adapted by Chetvorno", "n005~0": "Orren Jack Turner, Princeton, N.J.", "n018~0": "Event Horizon Telescope", "n030~0": "Levin C. Handy", "n032~0": "Lucien Chavan", "n119~0": "Arto Jousi, Finnish Museum of Photography, Alma Media, Uusi Suomi collection; restored by Adam Cuerden",
    "t_bigben~0": "Julian Herzog", "t_chrysler~4": "David Shankbone; retouched by Overand", "t_cologne~2": "Max Hasak; adapted by MathKnight", "t_pharos~0": "Sidney Barclay", "t_strasbourg~0": "El bizarro (Wikivoyage); adapted by MathKnight", "t_vostok~2": "Dmitry Ivanov", "t_woolworth~1": "The Pictorial News Co., N.Y.",
    "w_comet~0": "Ministry of Information official photographer; adapted by Altair78", "w_ingen~0": "NASA/JPL-Caltech/ASU/Simeon Schmauß (semeion.photo)", "y_dna~1": "Daabomb101"}
URL = {"CC BY 2.0": "by/2.0", "CC BY 2.5": "by/2.5", "CC BY 3.0": "by/3.0", "CC BY 4.0": "by/4.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY-SA 2.5": "by-sa/2.5", "CC BY-SA 3.0": "by-sa/3.0", "CC BY-SA 3.0 de": "by-sa/3.0/de", "CC BY-SA 3.0 igo": "by-sa/3.0/igo", "CC BY-SA 4.0": "by-sa/4.0"}
FILMS = [  # short name in the code, title, year, maker, page
    ("mh", "Master Hands", "1936", "Jam Handy Organization for Chevrolet; Prelinger Archives", "https://archive.org/details/masterhandscomplete4kh264"),
    ("steel", "Steel: A Symphony of Industry", "1936", "Audio Productions for the American Iron and Steel Institute; Prelinger Archives", "https://archive.org/details/0525_Steel_A_Symphony_of_Industry_00_11_34_12"),
    ("mechprin", "Mechanical Principles", "1930", "Ralph Steiner", "https://archive.org/details/1930RALPHSTEINERMECHANICALPRINCIPLESOK"),
    ("melies_bw", "Le Voyage dans la Lune (A Trip to the Moon)", "1902", "Georges Méliès", "https://archive.org/details/le-voyage-dans-la-lune-1902-georges-melies"),
    ("wright1909", "Wright Brothers' Flight, 1909 (Fort Myer, Virginia)", "1909", "US government film; US National Archives", "https://archive.org/details/WrightBrothersFlight1909"),
    ("atom", "A Is for Atom", "1953", "John Sutherland Productions for General Electric; Prelinger Archives", "https://archive.org/details/0159_A_is_for_Atom_01_00_48_00"),
    ("light", "The Conquest of Light", "1960s", "Owen Murphy Productions for AT&T; Prelinger Archives", "https://archive.org/details/6043_Conquest_of_Light_The_00_19_56_00"),
    ("century21", "Century 21 Calling", "1964", "Jerry Fairbanks Productions for AT&T; Prelinger Archives", "https://archive.org/details/Century21964"),
    ("apollo11", "Apollo 11 (255-S-4655)", "1969", "NASA; US National Archives", "https://archive.org/details/255-s-4655"),
    ("apollo11_25th", "Apollo 11 25th anniversary historical footage", "1969", "NASA Kennedy Space Center", "https://images.nasa.gov/details/KSC-19940705-MH-NAS01-0001-Apollo_11_25th_Historical_Footage_and_Broll-B_0905"),
    ("sts133", "STS-133 launch", "2011", "NASA Kennedy Space Center", "https://images.nasa.gov/details/ksc_022411_sts133_launch"),
    ("percy_joy", "Perseverance landing", "2021", "NASA/JPL-Caltech", "https://images.nasa.gov/details/JPL-20210218-M2020f-0003-Perseverance%20Landing%20Wrap%20v2"),
    ("artemis_slomo", "Artemis II launch, slow motion", "2026", "NASA Kennedy Space Center", "https://images.nasa.gov/details/KSC-04012026-C4829"),
    ("artemis_low", "Artemis II launch, low angle from the causeway", "2026", "NASA Kennedy Space Center", "https://images.nasa.gov/details/KSC%20ART%20II%20Cause%20Way%20Launch%20low%20angle"),
]
gone = [f[0] for f in FILMS if not re.search(rf'["@]{f[0]}[:"/]', code)]; assert not gone, gone
esc = lambda s: re.sub(r"\s+", " ", str(s)).replace("|", "/").replace("[", "(").replace("]", ")").strip()
def row(k):
    m = M[k]; nasa = "lic" not in m or not m["lic"]; t = re.sub(r"^File:|\.(jpe?g|png|tiff?|gif|webp|svg)$", "", m["title"], flags=re.I); t = re.sub(r"\.(jpe?g|png|tiff?|gif|webp)$", "", t, flags=re.I)
    page = f"https://images.nasa.gov/details/{m['id'].replace(' ', '%20')}" if nasa else m["page"].replace(" ", "_").replace("(", "%28").replace(")", "%29")
    lic = "NASA, public domain" if nasa else {"CC0 The Met": "CC0", "PD": "Public domain", "CC-BY-SA-4.0": "CC BY-SA 4.0"}.get(m["lic"], m["lic"]); who = WHO.get(k) or m.get("artist") or m.get("who") or ("The Metropolitan Museum of Art" if m.get("src") == "met" else "NASA" if nasa else "unknown")
    who = re.sub(r"\b(Unknown (author|artist)) \1\b", r"\1", esc(who)); return dict(name=k, title=esc(t)[:150], page=page, who=who[:150], lic=lic, url=m.get("url") or m.get("thumb", ""))
R = [row(k) for k in used]; by = [r for r in R if re.search(r"BY|GODL|^Attribution", r["lic"])]; free = [r for r in R if r not in by]
def table(rs): return "| Picture | Made by | Licence |\n|---|---|---|\n" + "\n".join(f"| [{r['title']}]({r['page']}) | {r['who']} | " + (f"[{r['lic']}](https://creativecommons.org/licenses/{URL[r['lic']]}/)" if r["lic"] in URL else r["lic"]) + " |" for r in sorted(rs, key=lambda r: (r["title"].lower()))) + "\n"
sa = sum("SA" in r["lic"] for r in by)
T = f"""# Credits

Every picture, film clip and voice in *A Breathtaking Pace* is real. This page says where each one came from.

**If you publish the film, publish this list with it (or link to it).** {len(by)} of the {len(R)} pictures ask to be credited. {sa} of those are "share-alike": a film that uses them has to be shared under the same terms, so the finished film is offered under [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

**What was changed.** Pictures were cropped, recoloured, made brighter or darker, and set in motion; some were cut out from their backgrounds. Film grain, dust, glow, motion blur, captions and the red pencil marks were added by code. Nobody in the film was generated by a computer; faces and bodies were only cropped, tinted and lined up.

None of the people or organisations below had any part in this film or endorse it.

## Voices and sound

| Recording | Made by | Licence |
|---|---|---|
| [Address at Rice University on the space effort, 12 September 1962](https://commons.wikimedia.org/wiki/File:President_Kennedys_Speech_at_Rice_University.wav) | President John F. Kennedy | Public domain |
| [Artemis II live launch coverage, 1 April 2026](https://images.nasa.gov/details/KSC-20260401-AU-LMM01-0001-Artemis_II_Live_Launch_Coverage_Program_LOS): the countdown, the engines and the crowd | NASA Kennedy Space Center | NASA, public domain |

Everything else you hear was made from scratch by the code in `src/synth.py` and `src/music.py`.

## Film clips

| Film | Year | Made by | Licence |
|---|---|---|---|
""" + "\n".join(f"| [{t}]({u}) | {y} | {w} | {'NASA, public domain' if 'NASA' in w else 'Public domain'} |" for _, t, y, w, u in FILMS) + f"""

## Pictures that ask to be credited ({len(by)})

{table(by)}
## Pictures free of copyright ({len(free)})

{table(free)}
## Lettering

[EB Garamond](https://github.com/georgd/EB-Garamond) by Georg Duffner, SIL Open Font License 1.1.
"""
open(OUT + "/CREDITS.md", "w", encoding="utf8", newline="\n").write(T); json.dump(R, open(OUT + "/pictures.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(len(R), "pictures;", len(by), "need a credit;", sa, "share-alike;", len(free), "free;", "no author:", [r["name"] for r in by if r["who"] == "unknown"]); print(collections.Counter(r["lic"] for r in R).most_common())
