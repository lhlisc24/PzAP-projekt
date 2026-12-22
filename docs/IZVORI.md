# Izvori podataka

Pregledano u službenoj dokumentaciji 22. 12. 2026. Sami pozivi još nisu isprobani, pa sve označeno s (provjeriti) treba potvrditi u fazi 1.

## 1. Open Food Facts API (JSON)

- `GET https://world.openfoodfacts.org/api/v2/search`
- Parametri: `countries_tags_en=croatia`, `fields=...`, `sort_by=unique_scans_n`, `page`, `page_size=100` (najveći dopušteni `page_size` nije dokumentiran, provjeriti u odgovoru)
- Polja (provjeriti): `code`, `product_name`, `brands`, `categories_tags`, `nutriscore_grade`, `nova_group`, `nutriments`, `additives_tags`, `images`
- Odgovor: `count`, `page`, `page_count`, `page_size`, `products`
- **Ograničenje:** 10 zahtjeva u minuti za pretraživanje, 15 u minuti za pojedinačne proizvode. Između zahtjeva čekati barem 7 sekundi. Prekoračenje može dovesti do blokade IP adrese. HTTP 503 znači globalno ograničenje: pričekati, ne ponavljati u petlji.
- **User-Agent** je obavezan, oblik `PzAP-projekt/1.0 (e-mail)`. E-mail čitati iz `kontakt.txt`.
- **Količina:** dokumentacija za više od nekoliko stotina proizvoda traži preuzimanje cijelog izvoza umjesto API-ja. Zato je uzorak 500 proizvoda, a ne svih oko 8.000 iz Hrvatske.
- Barkodovi koji počinju s 200 mogu biti interne oznake i neće se spojiti s cijenama.
- Licenca baze: ODbL.

## 2. Fotografije ambalaže (JPEG, binarni format)

- Dio iste baze, licenca CC BY-SA.
- `images.openfoodfacts.org` je namijenjen pojedinačnim slikama (otprilike do 10). Za više slika dokumentacija upućuje na njihovo javno S3 spremište s istim fotografijama:
  `https://openfoodfacts-images.s3.eu-west-3.amazonaws.com/data/401/235/911/4303/1.400.jpg`
- Putanja: barkod od 13 znamenki podijeljen na 3/3/3/4. Datoteka: `<id slike>.400.jpg` (visina 400 px).
- Id prednje fotografije: u polju `images`, ključ `front_<jezik>`, podatak `imgid` (provjeriti).
- Spremište se sinkronizira mjesečno, pa najnovije slike mogu nedostajati. Nedostajuću sliku preskočiti i zabilježiti.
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
- Čitati izravno iz ZIP-a, lanac po lanac, uz `usecols` i `dtype=str` za oznake.

## 4. E-brojevi, Wikipedija (HTML)

- `https://en.wikipedia.org/wiki/E_number`, tablice po skupinama (E100 do E1599)
- Stupci: `Code | Name(s) | Purpose | Status`. Tablica bojila umjesto `Purpose` ima `Colour`, pa se namjena upisuje kao "bojilo".
- Oznake su oblika `E100`, `E101a`. Podvrste (i), (ii) su u stupcu s nazivom. `Status` je često prazan.
- Status je podatak s Wikipedije, a ne pravni izvor. Tako ga i navesti.
- Zapisati trajnu poveznicu na verziju stranice. Licenca: CC BY-SA.

## Zašto baza i podaci nisu na GitHubu

ODbL traži da se javno objavljena izvedena baza dijeli pod istom licencom, a za podatke o cijenama licenca nije navedena. Zato se objavljuje samo kod. Bazu po potrebi priložiti izravno profesoru.

## Ako je podudaranja premalo (odluka u fazi 1)

1. Koristiti barkodove iz iste arhive, ali uključiti sve lance ako neki nisu bili uključeni, i provjeriti normalizaciju barkoda.
2. Povećati uzorak na 1.000 proizvoda uz prethodni upit Open Food Factsu, jer je to iznad njihove preporuke za API.
3. Koristiti službeni OFF izvoz (oko 0,9 GB komprimirano, čitanje u dijelovima). To mijenja prijavljeni izvor, pa prvo pitati profesora.
4. Pitanje o cijenama obraditi na manjem uzorku i ograničenje jasno navesti.
