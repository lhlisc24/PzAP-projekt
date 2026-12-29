# Plan rada

Faze se rade redom. Nakon svake faze: provjera kriterija, pitanja za obranu, dopuna AI dnevnika, izvoz razgovora, commit.

## Faza 0: Postavljanje

- [x] Javni GitHub repozitorij s README-om, `.gitignore` predloškom za Python i licencom GPL-3.0; kloniran na Mac
- [x] Datoteke iz ovog paketa kopirane u korijen repozitorija
- [x] U `.gitignore` dodano: `data/`, `kontakt.txt`, `.venv/`, `docs/UPUTE_KOLEGIJA.md`, `.DS_Store`
- [x] `.venv`, `requirements.txt` (pandas, matplotlib, requests, beautifulsoup4, pillow, sqlalchemy, flask, jupyterlab)
- [x] `kontakt.txt` s e-mail adresom za User-Agent (samo lokalno)
- [x] `projekt.ipynb` s praznim naslovima svih poglavlja

**Gotovo kad:** svi importi rade u bilježnici, a `git status` ne pokazuje ništa iz `data/` ni `kontakt.txt`.

## Faza 1: Probno prikupljanje i provjera izvedivosti

Najvažnija faza. Cijela tema ovisi o tome koliko se proizvoda iz Open Food Factsa može spojiti s cijenama, a to još nije provjereno na stvarnim podacima.

- [x] Jedan zahtjev na OFF API (100 proizvoda): provjeriti filtar za Hrvatsku, stvarni `page_size`, `count` i sadrže li proizvodi tražena polja
- [x] Popis arhiva s cijene.dev, preuzeta jedna arhiva završenog dana, pregledani stupci i sadržaj `unit` i `unit_price`
- [x] Probno spajanje po `ean`: koliko od 100 OFF proizvoda ima cijenu
- [x] Pet fotografija sa S3 spremišta
- [x] Wikipedija: jedna tablica u DataFrame

**Gotovo kad:** imamo procjenu broja proizvoda koji imaju i Nutri-Score i cijenu za puni uzorak.
**Odluka:** radni cilj je barem 200 takvih proizvoda i barem 20 u svakoj ocjeni Nutri-Scorea koju uspoređujemo. Ako to ne izgleda dostižno, stani i s Lovrom prođi opcije iz `docs/IZVORI.md`.

**Rezultat (22. 12. 2026., arhiva cijena od 18. 12. 2026.):** od 100 najskeniranijih proizvoda 77 ima cijenu, a 76 cijenu i Nutri-Score (a 20, b 9, c 12, d 15, e 20). Za cilj od 200 proizvoda dovoljno je da se od preostalih 400 podudara 31 %. Najslabija je ocjena b. Odluku o nastavku donosi Lovro.

## Faza 2: Potpuno prikupljanje

- [x] OFF: 5 stranica po 100 proizvoda, sortirano po broju skeniranja; sirovi JSON po stranici u `data/raw/off/`
- [x] Cijene: ista arhiva iz faze 1, datum zapisan u bilježnicu
- [x] Fotografije: verzija od 400 px za proizvode koji imaju Nutri-Score, najviše 300, jedna po jedna uz pauzu
- [x] Wikipedija: sve tablice E-brojeva, spremljen i HTML stranice

**Gotovo kad:** ponovno pokretanje bilježnice ništa ne preuzima, a svaki skup ima ispisan broj zapisa.

**Rezultat (29. 12. 2026.):** 500 preuzetih, 478 različitih proizvoda. U cjeniku ih je 338, a 311 ima i Nutri-Score (a 60, b 26, c 80, d 69, e 76), pa je radni cilj ispunjen. Fotografija: 298 za prvih 300 takvih proizvoda. E-brojeva: 597. "U cjeniku" znači da barkod postoji u popisu proizvoda lanca; same cijene spajaju se u fazi 4.

## Faza 3: Čišćenje

Redoslijed s predavanja: pregled, nedostajuće vrijednosti, duplikati, tipovi, tekst i kategorije, nelogične vrijednosti.

- [x] Proizvodi: `ean`, naziv, marka, kategorija, Nutri-Score (samo a do e, ostalo kao nedostajuće), NOVA, šećeri, sol, masti, energija
- [x] Samo hrana za ljude: provjeriti ima li među OFF proizvodima hrane za životinje (npr. kategorija `en:pet-foods`) i izbaciti je. Oprez: `en:animal-fats` je maslac, to ostaje
- [x] Nelogične vrijednosti: negativne ili više od 100 g na 100 g
- [x] Kategorije svedene na 8 do 12 razumljivih skupina; pravila dodjele vidljiva u bilježnici, ostatak ide u "ostalo"
- [x] Aditivi: regex `e\d{3,4}[a-f]?` nakon uklanjanja razmaka i crtica (`en:e322i` u `e322`, `en:e150a` ostaje `e150a`)
- [x] Cijene: samo retci s pravim barkodom (bez oblika `lanac:sifra`), pretvorba u broj, izbacivanje nula
- [x] Cijena po jedinici: pronaći retke u kojima je prepisana cijena pakiranja i odrediti je li jedinica kg ili L
- [x] Tablica odluka o čišćenju: korak, broj zahvaćenih redaka, razlog

**Rezultat (29. 12. 2026.):** 476 proizvoda (izbačene 2 kozmetike, hrane za životinje nema), 767 parova proizvod i aditiv, 336 proizvoda s cijenom, od toga 334 s cijenom po jedinici. I ocjenu i cijenu po jedinici ima 310 proizvoda (a 60, b 26, c 80, d 68, e 76).

**Kategorije (odluka: Lovro):** 8 kategorija i "ostalo". Žitarice za doručak idu u "ostalo", pa ono čini 58 proizvoda, od toga 42 žitarice. Umaci, ulja i začini imaju samo 16 proizvoda s ocjenom i cijenom, pa ih u pitanju o cijenama ne tumačiti.

**Skraćivanje bilježnice:** proba iz faze 1 izbačena je jer je isti posao napravljen za sve proizvode; njezini rezultati ostaju zapisani u fazi 1 ovog plana.

**Za fazu 4:** učitavanje cijena i `explode` već su napravljeni u fazi 3. Neke su cijene u cjenicima očito krive (npr. Nutella 30,99 u lancu `pivac`), zato medijan.

## Faza 4: Integracija i značajke fotografija

- [x] Cijene: filtrirati na `ean` iz OFF-a prije spajanja `prices` i `products` (unutar lanca po `product_id`), zatim medijan po proizvodu i lancu
- [x] `merge` proizvoda i cijena po `ean`
- [x] `explode` aditiva u tablicu parova proizvod i aditiv, pa `merge` s Wikipedijom po E-broju
- [x] Aditivi kojih nema na Wikipediji ostaju u tablici `aditivi` bez naziva i namjene (inače strani ključ ne vrijedi); ispisati koliko ih je
- [x] Pillow: srednjih 60 % slike (manje pozadine), RGB, smanjenje, prosječna svjetlina, dominantna boja (`quantize`) svrstana u nekoliko naziva boja
- [x] Ručna provjera: 10 nasumičnih proizvoda (barkod, naziv i cijena se slažu) i 10 fotografija (boja odgovara onome što se vidi)

**Rezultat (29. 12. 2026.):** cijenu ima 336 od 476 proizvoda (71 %), 117 od 123 aditiva ima podatke s Wikipedije, značajke fotografije ima 298 proizvoda. Boje: smeđa i bež 97, siva i crna 61, bijela 40, crvena 31, žuta i narančasta 30, plava i ljubičasta 29, zelena 10 (premala skupina, ne tumačiti).

**Ručna provjera (Lovro):** 10 od 10 proizvoda odgovara nazivom i cijenom, 8 od 10 boja je točno. Pogrešne su tuna Rio Mare (uzeta boja limenke umjesto omota) i Red Bull (dvije nijanse plave brojene odvojeno, pa je prevladala bijela).

**Isprobano i odbačeno:** zbrajanje nijansi iste skupine popravlja Red Bull, ali kvari druge fotografije, pa ukupno nije jasno bolje.

**Za fazu 5:** tablice su `integrirani` (proizvodi), `cijene_lanaca`, `popis_aditiva` i `proizvod_aditiv`.

## Faza 5: Baza podataka

Četiri tablice, SQLAlchemy Core:

| Tablica | Ključ | Stupci |
|---|---|---|
| `proizvodi` | `ean` | naziv, marka, kategorija, nutriscore, nova, energija, masti, seceri, sol, svjetlina, boja |
| `cijene` | `ean` + `lanac` | cijena, cijena_po_jedinici, jedinica, datum |
| `aditivi` | `e_broj` | naziv, namjena, status |
| `proizvod_aditiv` | `ean` + `e_broj` | samo ključevi (veza M:N) |

- [x] Primarni i strani ključevi definirani; SQLite strane ključeve ne provjerava sam, pa pisati i provjeru u bilježnici
- [x] Broj redaka u bazi jednak broju u DataFrameovima
- [x] ER dijagram ili tablica s opisom sheme u dokumentaciji

**Rezultat (29. 12. 2026.):** `data/proizvodi.db` (oko 0,5 MB): proizvodi 476, cijene 3618, aditivi 123, proizvod_aditiv 767 redaka, jednako kao u DataFrameovima. `PRAGMA foreign_key_check` ne nalazi neispravne veze. Baza se pri svakom pokretanju bilježnice gradi ispočetka.

**Za fazu 6:** SQLite strane ključeve ne provjerava pri upisu, pa API pri brisanju proizvoda mora sam obrisati i povezane retke. Promjene napravljene preko API-ja nestaju kad se bilježnica ponovno pokrene.

## Faza 6: REST API (`api.py`)

Obavezan argument `--db`, port 5050 (neobavezni argument `--port`), odgovori u JSON-u.

| Metoda i ruta | Radi |
|---|---|
| GET `/proizvodi?kategorija=&nutriscore=&limit=` | popis s filtrima |
| GET `/proizvodi/<ean>` | jedan proizvod s cijenama i aditivima |
| POST `/proizvodi` | dodavanje (201; 400 ako nedostaje `ean` ili `naziv`; 409 ako postoji) |
| PUT `/proizvodi/<ean>` | izmjena |
| DELETE `/proizvodi/<ean>` | brisanje zajedno s povezanim retcima (204) |
| GET `/aditivi/<e_broj>` | aditiv i proizvodi koji ga sadrže |

- [x] Nepostojeći zapis vraća 404 s porukom
- [x] U bilježnici: pokretanje preko `subprocess.Popen`, poziv svake rute preko `requests`, gašenje procesa na kraju
- [x] POST, PUT i DELETE pokazati na izmišljenom proizvodu `ean` = `0000000000000`, da stvarni podaci ostanu isti

**Rezultat (29. 12. 2026.):** `api.py` ima svih šest ruta. Ispitan je na kopiji baze: uspješni zahtjevi i greške 400, 404 i 409, a brisanje proizvoda briše i njegove cijene i veze s aditivima. Prikaz u 3. poglavlju bilježnice ne mijenja stvarne podatke. Planirani port 5001 na ovom je Macu zauzet drugim programom.

## Faza 7: Analiza i vizualizacija

Podaci za analizu čitaju se iz baze.

1. **Kvaliteta po kategorijama:** udjeli ocjena Nutri-Scorea i NOVA skupina po kategoriji (`pivot_table`), medijan šećera i soli. Složeni stupčasti graf.
2. **Aditivi:** 10 najčešćih, njihova namjena, prosječan broj aditiva po kategoriji i NOVA skupini. Vodoravni stupčasti graf.
3. **Jesu li proizvodi s boljom ocjenom skuplji:** uspoređivati cijenu po jedinici (kg ili L), ne cijenu pakiranja, i to unutar iste kategorije i jedinice (`transform`: odstupanje od medijana kategorije). Kutijasti dijagram.
4. **Ambalaža:** svjetlina i dominantna boja prema Nutri-Scoreu. Kutijasti dijagram i tablica udjela.

- [x] Uz svaki rezultat veličina skupina i dvije do tri rečenice tumačenja koje Lovro potvrdi
- [x] Ako nema povezanosti, to je također rezultat i tako se piše

**Rezultat (29. 12. 2026.); Lovro je pregledao tumačenja:**
1. Najbolje ocjene imaju voće, povrće i orašasti plodovi (48 % A), najlošije slatkiši, keksi i slatki namazi (84 % D ili E).
2. Najčešći aditivi: E330 (60), E322 (57), E500 (50). NOVA 4 ima prosječno 2,94 aditiva.
3. Bolja ocjena nije skuplja: odstupanje od medijana kategorije je -31 % za A, +26 % za D i 0 % za E. Bez proizvoda koji se prodaju samo u Lidlu ostaju 3 proizvoda s ocjenom A, pa se utjecaj ocjene i trgovine ne može razdvojiti.
4. Ambalaža se prema ocjeni gotovo ne razlikuje.

**Za fazu 8 pronaći i citirati izvore:** kako se računa Nutri-Score (šećeri i sol) i kako se određuje NOVA 4 (aditivi). Te su tvrdnje u bilježnici zasad bez reference.

**Statistička provjera (izvan bilježnice, bootstrap i permutacijski testovi):**
- A je jeftiniji od ostalih unutar svojih kategorija (p = 0,004), D skuplji (p < 0,001). 95 % interval medijana: A od -45 do -6 %, D od 11 do 34 %.
- Svjetlina (p = 0,13) i boja (p = 0,37) ne razlikuju se značajno prema ocjeni.
- NOVA 4: prosječno 2,9 aditiva (2,6 do 3,3), jasno više od ostalih skupina.
- Voće i povrće te kruh i tjestenina ne razlikuju se pouzdano po udjelu ocjene A (33 do 62 % i 29 do 54 %).
- Ispravljena pogreška: usporedba bez Lidla prvo je koristila medijan koji je i dalje sadržavao Lidlove cijene.

## Faza 8: Dokumentacija

- [ ] Uvod s motivacijom i izjavom o korištenju UI-ja, opis implementacije, prikaz rada, zaključak
- [ ] Kritički osvrt: ručno uneseni podaci u OFF-u, uzorak najskeniranijih proizvoda nije slučajan, cijene jednog dana, amaterske fotografije s pozadinom, procjena što UI radi dobro, a što loše, moguća primjena
- [ ] Literatura u IEEE stilu, provjera citata u oba smjera
- [ ] Reference i oznake uz sve dijelove nastale uz pomoć UI-ja; `docs/AI_DNEVNIK.md` i `ai_razgovori/` potpuni

## Faza 9: Predaja i obrana

- [ ] Restart i Run All bez greške; bilježnica predana s vidljivim rezultatima
- [ ] README: opis, pokretanje korak po korak, izvori i licence
- [ ] Kloniranje repozitorija u praznu mapu i pokretanje prema README-u
- [ ] Prolazak kroz `docs/UPUTE_KOLEGIJA.md` točku po točku
- [ ] Predaja na Moodle
- [ ] Probna obrana: Lovro objašnjava svaku fazu bez gledanja u bilješke, a ti postavljaš pitanja
