# Projekt iz kolegija Programiranje za analizu podataka (FOI)

Studentski projekt. Radi ga jedan student (Lovro), samostalno, i brani ga usmeno.
Cilj nije samo gotov projekt, nego projekt koji Lovro može objasniti redak po redak.

**Prijavljena tema:** Nutritivna kvaliteta, aditivi i cijene prehrambenih proizvoda u hrvatskim trgovinama

## Pročitaj prije rada

- `docs/PLAN.md`: faze, redoslijed, kriteriji završetka. Tu se vodi i što je gotovo.
- `docs/IZVORI.md`: činjenice o izvorima podataka, ograničenja i licence. Pročitaj prije svakog koda koji preuzima podatke.
- `docs/UPUTE_KOLEGIJA.md`: tekst uputa za projekt i prijava teme. To je mjerodavno ako se nešto kosi.

## Kako radimo

1. Komuniciraj na hrvatskom. Prvo rezultat, zatim objašnjenje.
2. Radi jednu po jednu fazu iz `docs/PLAN.md`. Na početku faze ukratko reci što ćeš napraviti, a na kraju stani i čekaj Lovrinu potvrdu. Ne počinji sljedeću fazu sam.
3. Radi u malim koracima. Nakon svake nove ćelije ili funkcije objasni jednostavnim riječima što radi, zašto baš tako i koja je alternativa.
4. Na kraju faze postavi Lovri 3 do 5 pitanja kakva bi mogla doći na obrani. Ako na neko ne zna odgovoriti, objasni taj dio ponovno ili pojednostavi kod.
5. Ako podaci ne odgovaraju planu (premalo podudaranja, drugačiji stupci, izvor ne radi), stani, pokaži brojke i predloži opcije. Ne mijenjaj izvore, temu ni analitička pitanja bez dogovora.
6. Ne izmišljaj. Svaka brojka u tekstu mora doći iz izvršene ćelije. Ako nešto nisi provjerio, napiši da nisi.
7. Na kraju faze označi gotove stavke u `docs/PLAN.md` i dopuni `docs/AI_DNEVNIK.md`.

## Struktura

```
projekt.ipynb          prikupljanje, čišćenje, integracija, pohrana, analiza i dokumentacija
api.py                 Flask REST API (jedina zasebna Python datoteka)
data/raw/              preuzeti podaci (nije na GitHubu)
data/proizvodi.db      SQLite baza (nije na GitHubu)
docs/                  plan, izvori, upute, AI dnevnik
ai_razgovori/          izvezeni razgovori s UI-jem
requirements.txt  README.md  LICENSE (GPL-3.0)  .gitignore
```

Sav kod osim API-ja ide u bilježnicu. Ne stvaraj dodatne .py skripte: upute za projekte sa skriptama traže zasebnu LaTeX dokumentaciju, a prijavljeno je da je dokumentacija u bilježnici.

## Tehnologije

Koristi samo ono što je rađeno na kolegiju:

- pandas, matplotlib
- requests, BeautifulSoup (`html.parser`)
- Pillow
- `re`
- SQLAlchemy Core sa SQLiteom (`Table`, `Column`, `insert`, `select`, `update`, `delete`), bez ORM klasa
- Flask (`@app.route`, `jsonify`, `request.json`), argparse, subprocess
- Git i GitHub

Iz standardne biblioteke smiješ dodati `zipfile`, `json`, `time`, `pathlib` i `os`. Od novoga je dogovoren samo pandasov `explode`. Za svaku drugu biblioteku prvo pitaj. Bez strojnog učenja, Dockera, asinkronog koda, klasa i naprednih obrazaca.

Obrasci iz pandasa koji su rađeni: `isna`, `duplicated`, `drop_duplicates`, `to_numeric(errors="coerce")`, `fillna`, `str.strip`, `str.lower`, `replace`, `map`, `value_counts`, `isin`, `groupby` s imenovanim agregacijama, `transform`, `pivot_table`, `merge`, `nlargest`, `sort_values`, `pd.cut`.

## Stil koda

- Imena varijabli, funkcija, tablica, stupaca i komentari na hrvatskom, bez dijakritika u identifikatorima (`cijena_po_jedinici`).
- Kratke ćelije, jedna ćelija jedan korak. Kratke funkcije samo kad se kod ponavlja.
- Bez dugih lančanih izraza, ugniježđenih lambdi i pametnih trikova. Čitljivo je važnije od kratkog.
- Komentar objašnjava zašto, a ne što.
- Barkod je uvijek tekst: čitaj s `dtype=str`, nikad kao broj. Zajednički ključ je stupac `ean`, 13 znamenki (`str.zfill(13)`).
- Lovro ima pandas 3 (tekstualni stupci su tipa `str`, ne `object`) i Python 3.14. Prije korištenja starijih primjera provjeri rade li na toj verziji.

## Pravila za podatke

- Bilježnica mora proći od početka do kraja (Restart i Run All). Preuzimanje se preskače ako datoteka već postoji u `data/raw/`.
- Poštuj ograničenja iz `docs/IZVORI.md`: pauze između zahtjeva i vlastiti User-Agent. Nikad ne preuzimaj paralelno.
- Prvo isprobaj na malom uzorku (1 zahtjev, 5 fotografija), pa tek onda sve.
- Svaku odluku o čišćenju zapiši u Markdown ćeliju: što, koliko redaka je zahvaćeno i zašto. Ne briši automatski sve retke s nedostajućim vrijednostima.
- Prije i poslije svakog `merge` ispiši broj redaka i udio podudaranja. Koristi `validate=`.
- Uz svaki prosjek prikaži i veličinu skupine. Skupine manje od 20 proizvoda ne tumači, samo ih označi kao premale.
- Povezanost nije uzročnost. Tako i piši zaključke.

## Dokumentacija u bilježnici

Redoslijed poglavlja: naslov, 1. Uvod (motivacija i opseg korištenja UI-ja), 2. Opis implementacije (podpoglavlja prate faze, s kodom), 3. Prikaz rada aplikacije, 4. Analiza i vizualizacija, 5. Kritički osvrt, 6. Zaključak, 7. Literatura.

- Literatura je u IEEE stilu. Svaka referenca [n] iz popisa mora biti citirana u tekstu i obrnuto. Citiraju se i skupovi podataka, i biblioteke, i UI alat.
- Graf ima naslov, nazive osi s mjernim jedinicama i rečenicu tumačenja ispod.
- Motivaciju, kritički osvrt i zaključak prvo u natuknicama piše Lovro. Ti pitaj, predloži što nedostaje i uredi jezik, ali ne piši ih umjesto njega.
- Ne izmišljaj reference, DOI-je ni datume pristupa.

## Korištenje umjetne inteligencije (razina 4)

Na projektu je dopuštena razina 4: UI smije generirati veće dijelove, ali se sve mora dokumentirati, provjeriti i razumjeti. Skrivanje korištenja UI-ja i preuzimanje bez provjere je zabranjeno.

- Uz svaki dio nastao uz pomoć UI-ja (kod, graf, tablica, tekst) kod prvog spominjanja napiši alat, svrhu, kako je provjeren i referencu na razgovor.
- U `docs/AI_DNEVNIK.md` nakon svake faze dodaj redak: datum, alat i verzija modela, što je traženo, što je nastalo, kako je provjereno, što je Lovro promijenio, datoteka s razgovorom. Polja o tome što je Lovro provjerio ili promijenio ispuni samo prema onome što ti on kaže.
- Na kraju sesije podsjeti Lovru na `/export` u mapu `ai_razgovori/`, prije `/clear`.
- U razgovore, kod i repozitorij ne smiju ući osobni podaci, lozinke ni tokeni. Prije commita provjeri izvezene razgovore (e-mail adrese, putanje s korisničkim imenom).

## Git

- Commit na kraju svake logične cjeline, s kratkom porukom na hrvatskom. Prije commita pokaži što ulazi i pričekaj potvrdu. Push samo kad Lovro kaže.
- Nikad ne commitaj `data/`, `kontakt.txt`, `.venv/` ni `docs/UPUTE_KOLEGIJA.md`.
- Baza se ne objavljuje na GitHubu (razlog je u `docs/IZVORI.md`). Repozitorij sadrži kod kojim se baza ponovno izgradi.

## Naredbe

```bash
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab projekt.ipynb
python api.py --db data/proizvodi.db     # http://127.0.0.1:5050 (portovi 5000 i 5001 na ovom su Macu zauzeti; drugi port: --port)
```
