# Izvori podataka

Pregledano u službenoj dokumentaciji 22. 12. 2026. Pozivi su isprobani 22. 12. 2026. u fazi 1, na malom uzorku. Što je tada utvrđeno, piše u odlomcima "Provjereno u fazi 1".

## 1. Open Food Facts API (JSON)

- `GET https://world.openfoodfacts.org/api/v2/search`
- Parametri: `countries_tags_en=croatia`, `fields=...`, `sort_by=unique_scans_n`, `page`, `page_size=100` (najveći dopušteni `page_size` nije dokumentiran; 100 je prihvaćeno)
- Polja: `code`, `product_name`, `brands`, `categories_tags`, `nutriscore_grade`, `nova_group`, `nutriments`, `additives_tags`, `images`
- Odgovor: `count`, `page`, `page_count`, `page_size`, `products`
- **Ograničenje:** 10 zahtjeva u minuti za pretraživanje, 15 u minuti za pojedinačne proizvode. Između zahtjeva čekati barem 7 sekundi. Prekoračenje može dovesti do blokade IP adrese. HTTP 503 znači globalno ograničenje: pričekati, ne ponavljati u petlji.
- **User-Agent** je obavezan, oblik `PzAP-projekt/1.0 (e-mail)`. E-mail čitati iz `kontakt.txt`.
- **Količina:** dokumentacija za više od nekoliko stotina proizvoda traži preuzimanje cijelog izvoza umjesto API-ja. Zato je uzorak 500 proizvoda, a ne svih oko 8.000 iz Hrvatske.
- Barkodovi koji počinju s 200 mogu biti interne oznake i neće se spojiti s cijenama.
- Licenca baze: ODbL.
- **Provjereno u fazi 3:** među proizvodima ima i kozmetike (`en:Soap`, `en:body-creams`). Prazna lista aditiva može značiti i da sastojci nisu uneseni, a ne samo da aditiva nema (nije provjereno).
- **Provjereno u fazi 2:** stranica 1 preuzeta je 22. 12., a stranice 2 do 5 29. 12. 2026. Poredak se u međuvremenu pomaknuo: 22 ponovljena proizvoda, a neki su mogli i ispasti iz uzorka. Poslužitelj je više puta vratio 503; pomoglo je čekanje od desetak minuta. Nutri-Score može biti i `not-applicable`. Na kasnijim stranicama nekim proizvodima nedostaju polja (`nutriments`, `additives_tags`, `nova_group`, naziv).
- **Provjereno u fazi 1:** filtar vraća samo hrvatske proizvode (`count` 8274), sva polja postoje. `page_count` u odgovoru je broj proizvoda na stranici, a ne broj stranica. Prazan naziv ili marka dolaze kao prazan tekst, a ne kao nedostajuća vrijednost. Nutri-Score može biti `unknown`. Dio barkodova ima 8 znamenki.

## 2. Fotografije ambalaže (JPEG, binarni format)

- Dio iste baze, licenca CC BY-SA.
- `images.openfoodfacts.org` je namijenjen pojedinačnim slikama (otprilike do 10). Za više slika dokumentacija upućuje na njihovo javno S3 spremište s istim fotografijama:
  `https://openfoodfacts-images.s3.eu-west-3.amazonaws.com/data/401/235/911/4303/1.400.jpg`
- Putanja: barkod od 13 znamenki podijeljen na 3/3/3/4. Datoteka: `<id slike>.400.jpg` (visina 400 px).
- Id prednje fotografije: u polju `images`, ključ `front_<jezik>`, podatak `imgid`.
- Spremište se sinkronizira mjesečno, pa najnovije slike mogu nedostajati. Nedostajuću sliku preskočiti i zabilježiti.
- **Provjereno u fazi 2:** 298 od 300 fotografija preuzeto, sve se otvaraju, ukupno oko 7 MB.
- **Provjereno u fazi 1:** 5 od 5 fotografija preuzeto. Svih 100 proizvoda ima neku prednju fotografiju, `front_hr` njih 51. Prednost: `front_hr`, `front_en`, pa bilo koja `front_`.
- To su izvorne, neobrezane fotografije korisnika. Pozadina utječe na boju, zato se uzima sredina slike.

## 3. Cijene, cijene.dev (ZIP s CSV datotekama)

- Popis arhiva: `GET https://api.cijene.dev/v0/list` vraća `archives` s poljima `date`, `url`, `size`, `updated`. Bez ključa.
- ZIP: mapa po lancu, u njoj `stores.csv`, `products.csv`, `prices.csv`. UTF-8, zarez, zaglavlje u prvom retku.
  - `products.csv`: `product_id, barcode, name, brand, category, unit, quantity`
  - `prices.csv`: `store_id, product_id, price, unit_price, best_price_30, anchor_price, special_price, available, special_sale_type, anchor_price_date`
- `barcode` je EAN ili `<lanac>:<product_id>` ako EAN ne postoji.
- `product_id` vrijedi samo unutar jednog lanca. Nikad ne spajati preko svih lanaca bez stupca `lanac`.
- Arhiva se tijekom dana mijenja. Uzeti završen dan, zapisati datum i do kraja projekta koristiti istu.
- Besplatno za nekomercijalnu upotrebu. Točnost nije zajamčena. Licenca samih podataka nije navedena.
- **Provjereno u fazi 3:** `barcode` kraći od 8 znamenki interna je šifra i ista šifra može značiti različite proizvode. Količina iz cijene po jedinici razlikuje se i kod konzervi, jer neki lanci računaju ukupnu, a neki ocijeđenu masu.
- **Provjereno u fazi 1** (arhiva 18. 12. 2026., 390 MB, 41 lanac; koristimo ih 39, bez `petcentar` i `zoocity`, jer prodaju proizvode za životinje):
  - `unit` nije pouzdan: svaki lanac ima svoje oznake, a `ko` ili `KOM` stoji i uz proizvode s cijenom po kilogramu. Jedinicu (kg ili L) treba odrediti u čišćenju.
  - `unit_price` je dosljedan u 796 od 841 usporedivog para proizvod i lanac. U 41 od 45 odstupanja prepisana je cijena pakiranja (uglavnom `stanic`, `boskovic`, `zabac`). To je izračunato na probnih 100 proizvoda; za sve proizvode ispravak je u poglavlju 2.3.4 bilježnice.
  - Od 77 spojenih proizvoda 31 se prodaje samo u Lidlu.
- Čitati izravno iz ZIP-a, lanac po lanac, uz `usecols` i `dtype=str` za oznake.

## 4. E-brojevi, Wikipedija (HTML)

- `https://en.wikipedia.org/wiki/E_number`, tablice po skupinama (E100 do E1599)
- Stupci: `Code | Name(s) | Purpose | Status`. Tablica bojila umjesto `Purpose` ima `Colour`, pa se namjena upisuje kao "bojilo".
- Oznake su oblika `E100`, `E101a`. Podvrste (i), (ii) su u stupcu s nazivom. `Status` je često prazan.
- Status je podatak s Wikipedije, a ne pravni izvor. Tako ga i navesti.
- **Provjereno u fazi 2:** 597 E-brojeva bez duplikata. Dvije oznake imaju dodatak u zagradi: `E1604 (also E1601)` i `E1639 (also 1600)`. Namjena je kod dijela prazna.
- **Provjereno u fazi 1:** 15 tablica sa stupcem `Code`; u tekstu ostaju oznake bilješki poput `[ 14 ]`. Verzija: https://en.wikipedia.org/w/index.php?title=E_number&oldid=1391552282
- Zapisati trajnu poveznicu na verziju stranice. Licenca: CC BY-SA.

## Zašto baza i podaci nisu na GitHubu

ODbL traži da se javno objavljena izvedena baza dijeli pod istom licencom, a za podatke o cijenama licenca nije navedena. Zato se objavljuje samo kod. Bazu po potrebi priložiti izravno profesoru.

## Ako je podudaranja premalo (odluka u fazi 1)

1. Koristiti barkodove iz iste arhive, ali uključiti sve lance ako neki nisu bili uključeni, i provjeriti normalizaciju barkoda.
2. Povećati uzorak na 1.000 proizvoda uz prethodni upit Open Food Factsu, jer je to iznad njihove preporuke za API.
3. Koristiti službeni OFF izvoz (oko 0,9 GB komprimirano, čitanje u dijelovima). To mijenja prijavljeni izvor, pa prvo pitati profesora.
4. Pitanje o cijenama obraditi na manjem uzorku i ograničenje jasno navesti.
