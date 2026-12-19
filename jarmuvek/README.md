# Járművek rajzai

> **Megjegyzés:** a játék mostantól fényképszerű képeket használ a járművekhez (lásd [`../kepek`](../kepek/README.md)). Az itt látható rajzok a játék saját, rajzolt változatai; ezek tartalékként maradtak meg (amíg a kép betöltődik, illetve a DR G 10 és az Om kocsinál, amelyekhez nincs kép).

Mind a 25 jármű, amely az M3Metro játékban szerepel, külön PNG-ben, valamint egy összesítő lap: [`osszes.png`](osszes.png).

![Az összes jármű](osszes.png)

A képeket a [`tools/rajzok.js`](../tools/rajzok.js) készíti a játék saját rajzolókódjával (`index.html`), fej nélküli Chromiumban:

```
node tools/rajzok.js
```

## Felbontás

| | |
|---|---|
| Belső felbontás | **56 px / méter** (`VK=56`), minden jármű közös méretarányban |
| Vászonméret | `ceil(hossz · 56) × ceil(magasság · 56)` px (`vCanvas(L,H)`) |
| Rajzolási egység | méter: a vászon `scale(56,56)`-tal van skálázva, minden koordináta méterben értendő |
| Kimentett PNG | a belső vászon 1:1-ben, körben **8 px átlátszó margóval** (ebbe férnek bele a kerekek) |
| Metrókocsi | kivétel: kész kép (`CAR_IMG`, beágyazott WebP), 1100 × 269 px 19,6 m-re, vagyis 56,12 px/m |
| Kerekek | külön, egyszer elkészített kerékképek (`wheelImg`), szintén 56 px/m felbontással (`ceil(2r·56)+6` px), és egy 16 lépésben körbeforgatott, elmosott változat a gyors forgáshoz |
| Összesítő lap | a belső felbontás fele (1 m = 28 px) |

A játékban a kész képet a kamera aktuális méretarányára (`ppm`, px/m) nagyítják vagy kicsinyítik (`camPPM()`):

- vasúton: képernyőszélesség / 100 m;
- metrón: képernyőszélesség / 72 m;
- szerelvénynézetben: képernyőszélesség / (vonathossz + 14 m);
- mindezt még szorozza a nagyítás (0,35–10×), és az eredményt 2 px/m és a képernyőmagasság 60%-a közé szorítja.

Egy 1920 px széles képernyőn például a vasúti nézet 19,2 px/m, a metró 26,7 px/m. Ennél jóval kisebb, mint a belső 56 px/m, ezért a képek élesek maradnak. Csak a fülkenézetben (3,2× nagyítás) és erős ránagyításnál nagyítja őket a játék a belső felbontásnál nagyobbra.

## Közös rajzolási paraméterek

- **Festés** (`vPaint`): függőleges színátmenet az alapszínből. A tetején 22%-kal világosabb, 18%-nál 6%-kal világosabb, 75%-nál az alapszín, az alján 32%-kal sötétebb. Körvonal: `#15181a`, 0,045 m vastag.
- **Kopás, rozsda, kosz** (`vWeather`): minden jármű saját **seed**-del (kezdőérték) rajzolódik. A véletlenszám-generátor determinisztikus (Park–Miller, `s·16807 mod 2³¹−1`), ezért minden futáskor pontosan ugyanaz a kép jön ki. A kosz mennyiségét az `amt` paraméter adja. Ebből jön ki, hány elem kerül a járműre:
  - koromcsík: hossz·amt·4 db;
  - folt: hossz·amt·0,8 db;
  - rozsdapötty: hossz·amt·5 db, ezek 55%-ánál lefolyással;
  - karc: a rozsdapöttyök számának 0,6-szorosa.
- **Sötét változat** (`vFinish`): alagúthoz és éjszakához minden képből készül egy sötétített másolat is, `rgba(6,10,14,.42)` ráfestéssel.
- **Kerekek:** a tárcsás kerekek a forgóváz *mögé* kerülnek, a gőzmozdonyok küllős kerekei a keret *elé*. Menet közben a kerekek forognak, gyors forgásnál elmosódnak.

## Járművenkénti paraméterek

Méret: hossz × magasság méterben. Vászon: a belső kép pixelben (a PNG ennél körben 8 px-lel nagyobb). A kerekeknél a látható oldali kerekek száma és átmérője szerepel.

| Jármű | Kulcs | Méret (m) | Vászon (px) | Seed | Kerekek |
|---|---|---|---|---|---|
| [81-717 metrókocsi](metro.png) | `metro` | 19,6 × 4,79 | 1100 × 269 | – | 4 tengely (a sprite része), x = 2,94, 5,35, 14,52, 17,02 m |
| [Bhv személykocsi](bhv.png) | `bhv` | 24,5 × 4,35 | 1372 × 244 | 11 | 4× tárcsás Ø0,92 m |
| [V43 „Szili” villamos mozdony](v43.png) | `v43` | 15,7 × 5,75 | 880 × 322 | 43 | 4× tárcsás Ø1,18 m |
| [M41 „Csörgő” dízelmozdony](m41.png) | `m41` | 15,5 × 4,75 | 868 × 266 | 41 | 4× tárcsás Ø1,00 m |
| [M44 „Bobó” tolatómozdony](m44.png) | `m44` | 11,3 × 4,4 | 633 × 247 | 44 | 4× tárcsás Ø1,00 m |
| [Bzmot motorkocsi](bzmot.png) | `bzmot` | 14 × 4,1 | 784 × 230 | 7 | 2× tárcsás Ø0,90 m |
| [Btx pótkocsi](btx.png) | `btx` | 14 × 4,1 | 784 × 230 | 8 | 2× tárcsás Ø0,90 m |
| [Eas nyitott kocsi (1)](eas1.png) | `eas1` | 14 × 3,85 | 784 × 216 | 1 | 4× tárcsás Ø0,92 m |
| [Eas nyitott kocsi (2)](eas2.png) | `eas2` | 14 × 3,85 | 784 × 216 | 2 | 4× tárcsás Ø0,92 m |
| [Zaes tartálykocsi (1)](zaes1.png) | `zaes1` | 12,6 × 4,25 | 706 × 238 | 3 | 4× tárcsás Ø0,92 m |
| [Zaes tartálykocsi (2)](zaes2.png) | `zaes2` | 12,6 × 4,25 | 706 × 238 | 4 | 4× tárcsás Ø0,92 m |
| [Gbs fedett kocsi](gbs1.png) | `gbs1` | 14 × 4,15 | 784 × 233 | 5 | 2× tárcsás Ø0,92 m |
| [Эу (Eu) 708-64 gőzmozdony](eu.png) | `eu` | 11,6 × 5 | 650 × 280 | 708 | 5× küllős Ø1,32 m |
| [Eu szerkocsi](eu_t.png) | `eu_t` | 8,4 × 3,6 | 471 × 202 | 709 | 4× tárcsás Ø0,92 m |
| [MÁV 424 „Bivaly” gőzmozdony](m424.png) | `m424` | 13,6 × 5 | 762 × 280 | 424 | 2× küllős Ø1,00 m, 4× küllős Ø1,60 m |
| [424 szerkocsi](m424_t.png) | `m424_t` | 8,8 × 3,65 | 493 × 205 | 425 | 4× tárcsás Ø0,92 m |
| [DR 52 „Kriegslok” gőzmozdony](br52.png) | `br52` | 13,4 × 5 | 751 × 280 | 52 | 1× küllős Ø0,86 m, 5× küllős Ø1,40 m |
| [52 kádas szerkocsi](br52_t.png) | `br52_t` | 9 × 3,7 | 504 × 208 | 53 | 4× tárcsás Ø0,92 m |
| [„Tyepluska” (Ленинграду!)](tep.png) | `tep` | 7,6 × 4 | 426 × 224 | 61 | 2× tárcsás Ø0,94 m |
| [„Tyepluska”](tep2.png) | `tep2` | 7,6 × 4 | 426 × 224 | 62 | 2× tárcsás Ø0,94 m |
| [Szovjet nyitott kocsi (zsákok)](sovo.png) | `sovo` | 7,4 × 4 | 415 × 224 | 63 | 2× tárcsás Ø0,94 m |
| [MÁV G fedett kocsi](mavg.png) | `mavg` | 8,6 × 4 | 482 × 224 | 64 | 2× tárcsás Ø0,94 m |
| [MÁV O nyitott kocsi (szén)](mavo.png) | `mavo` | 8,4 × 4 | 471 × 224 | 65 | 2× tárcsás Ø0,94 m |
| [DR G 10 fedett kocsi](g10.png) | `g10` | 9,1 × 4 | 510 × 224 | 66 | 2× tárcsás Ø0,94 m |
| [DR Om nyitott kocsi (szén)](om.png) | `om` | 9 × 4 | 504 × 224 | 67 | 2× tárcsás Ø0,94 m |

Minden jármű teljes paraméterlistája a [`parameterek.json`](parameterek.json) fájlban van. Ebben szerepel a rajzolófüggvény hívása és fő paraméterei (alapszínek, `bot`/`top` vonalak, gőzmozdonyoknál a kazán, a dómok, a kémény és a hajtókerekek helye), valamint minden kerék stílusa, sugara és helye méterben.

A rajzolófüggvények:

- egyedi függvény: `drawBhv`, `drawV43`, `drawM41`, `drawM44`, `drawBz`, `drawEas`, `drawZaes`, `drawGbs`;
- közös, paraméterezett függvény: `drawSteam` (gőzmozdonyok), `drawTender` (szerkocsik), `drawWagon` (kéttengelyes korabeli kocsik).
