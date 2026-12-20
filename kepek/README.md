# Fényképszerű képek a játékhoz

A játék járművei, épületei, tája, emberei és országúti autói a **„Vonyat” képcsomag** (Google Drive mappa) képeiből készülnek.
A forrásképek nincsenek a tárolóban; a `kepek/` mappa a játékhoz átalakított változatokat tartalmazza.

```
python3 tools/kepek.py <a letöltött Vonyat mappa>
```

A [`tools/kepek.py`](../tools/kepek.py):

1. kivágja a képet az átlátszatlan részek befoglaló téglalapjára (alfa > 40), vagy a megadott kivágásra;
2. szükség esetén tükrözi (a jármű a játék menetirányába nézzen);
3. átméretezi (Lanczos), és **WebP**-be menti **82-es minőséggel**;
4. beírja a méreteket és a mérési adatokat az `index.html` `PHOTO` (járművek) és `FOTO` (minden más) táblájába, a képek listáját pedig az `sw.js` gyorsítótár-listájába (offline működés).

Amíg egy kép nem töltődött be, a játék a régi, rajzolt változatot mutatja (leírásuk: [`../jarmuvek`](../jarmuvek), [`../epuletek`](../epuletek)).

## Járművek

Felbontás: **56 px / méter**, mint a rajzolt járműveknél (`VK=56`). A hossz a jármű valós hossza, a magasság a kép arányából adódik (a Bhv-nél 4,35 m-re rögzítve).

A kerekeket a játék a képből vágja ki és forgatja (`photoWheels`, `drawPhotoWheel`):

- a kerék alsó fele és annak 180°-kal elforgatott másolata adja a teljes kereket;
- csak az alsó félgyűrű (a sugár 40–97%-a) forog, a felső rész (keret, rugók) áll;
- nagy sebességnél elmosott változat jelenik meg (16 elforgatott másolat, egyenként 1/6 átlátszósággal).

A gőzmozdonyok (`eu`, `m424`, `br52`) hajtóműve mozog (`STEAM` a `tools/kepek.py`-ban):
- a képről a rudak sávját kiretusáljuk (OpenCV inpaint), a játék rajzolja rá a csatló- és hajtórudat, a keresztfejet, a dugattyúrudat és az excenterrudat a kerekek szögével együtt;
- a hajtókerekek tiszta, rudak nélküli képe (`*_kerek.webp`) a fotó összes hajtókerekének és küllőszámnyi elforgatásuknak a mediánja; a sáv fölött teljes kerékként forog, rajta ellensúllyal.

A mozdonyok és motorkocsik homlokfényei a képen látható lámpáknál világítanak (`HEAD` a `tools/kepek.py`-ban: távolság a jármű elejétől és magasság, méterben).

A metró és a személykocsik ablaka félig átlátszó (alfa ≤ 70), mögötte a játék rajzolja a kivilágított utasteret és az utasokat.

| kulcs | forráskép | tükrözve | hossz × magasság (m) | kép (px) | kerekek | méret |
|---|---|---|---|---|---|---|
| `metro` | 01_81-717_metrokocsi.png | – | 19.6 × 4.039 | 1098 × 226 | 4 | 54 KB |
| `bhv` | 06_Bhv_szemelykocsi.png | – | 24.5 × 4.35 | 1372 × 244 | 4 | 59 KB |
| `bzmot` | 07_Bzmot_motorkocsi.png | – | 14 × 4.047 | 784 × 227 | 2 | 41 KB |
| `btx` | 08_Bzx_potkocsi.png | – | 14 × 3.975 | 784 × 223 | 2 | 40 KB |
| `v43` | 05_V43_Szili_villamosmozdony.png | – | 15.7 × 6.467 | 879 × 362 | 4 | 68 KB |
| `m41` | 02_M41_Csorgo_dizelmozdony.png | – | 15.5 × 4.797 | 868 × 269 | 4 | 50 KB |
| `m44` | 09_M44_Bobo_tolatomozdony.png | – | 11.3 × 4.174 | 633 × 234 | 4 | 39 KB |
| `eas1` | 10_Fas_teherkocsi_szen.png | – | 14 × 4.102 | 784 × 230 | 4 | 42 KB |
| `eas2` | 11_Fas_teherkocsi_ures.png | – | 14 × 3.714 | 784 × 208 | 4 | 31 KB |
| `zaes1` | 12_Zaes_tartalykocsi_fekete.png | – | 12.6 × 4.904 | 706 × 275 | 4 | 39 KB |
| `zaes2` | 13_Zaes_tartalykocsi_szurke.png | – | 12.6 × 5.057 | 706 × 283 | 4 | 37 KB |
| `gbs1` | 14_Gbs_fedett_teherkocsi.png | – | 14 × 4.547 | 784 × 255 | 2 | 34 KB |
| `eu` | 25_Eu_gozmozdony.png | igen | 11.6 × 4.672 | 650 × 262 | 5 | 50 KB |
| `eu_t` | 26_Eu_szerkocsi.png | – | 8.4 × 3.713 | 470 × 208 | 4 | 23 KB |
| `tep` | 27_Tyeplushka_vagon.png | – | 7.6 × 3.452 | 426 × 193 | 2 | 20 KB |
| `sovo` | 28_Szovjet_nyitott_kocsi.png | – | 7.4 × 2.528 | 414 × 142 | 2 | 18 KB |
| `m424` | 29_MAV_424_Bivaly_gozmozdony.png | igen | 13.6 × 4.954 | 762 × 277 | 6 | 57 KB |
| `m424_t` | 30_424_szerkocsi.png | – | 8.8 × 4.303 | 493 × 241 | 4 | 28 KB |
| `mavg` | 31_MAV_G_fedett_kocsi.png | – | 8.6 × 3.701 | 482 × 207 | 2 | 22 KB |
| `mavo` | 32_MAV_O_nyitott_kocsi.png | – | 8.4 × 2.865 | 470 × 160 | 2 | 19 KB |
| `br52` | 33_DR_52_Kriegslok.png | – | 13.4 × 4.401 | 750 × 246 | 6 | 51 KB |
| `br52_t` | 34_DR_52_kadas_szerkocsi.png | igen | 9 × 4.189 | 504 × 235 | 4 | 24 KB |

A `tep2` (második tyepluska) ugyanazt a képet használja, mint a `tep`. A DR G 10 (`g10`) és a DR Om (`om`) kocsihoz nincs kép a csomagban, ezek rajzolva maradtak.

## Épületek, táj, emberek, autók

A `FOTO` táblában minden méret a kimeneti képen, pixelben értendő; a játék a jelenet méretarányára skálázza a képeket.
Az „egység” a táj középső sávjának mértéke (`ms = 0,42 · px/m`).
Éjjel a tájképekre ugyanaz a sötétítés kerül, mint a rajzolt tájra: a kép alakja `rgb(16,22,26)` színnel, `0,85 · sötétség` átlátszósággal.

| kulcs | forráskép | kivágás (forrás px) | kép (px) | használat | méret |
|---|---|---|---|---|---|
| `allomas` | 35_Felveteli_epulet_v2.png | alfa szerint | 1100 × 571 | vasúti személyállomás felvételi épülete (`drawRailStation`), 17 m széles fal | 137 KB |
| `teher` | 15_Teherallomas_felveteli_epulet.png | alfa szerint | 1100 × 571 | teherállomás felvételi épülete (`drawRailStation`, tehervonatoknál), 17 m | 138 KB |
| `metrofal` | 36_Metroallomas_falreszlet_v2.png | 0,91 – 1344,740 | 1344 × 649 | metróállomás fala (`drawStation`): 6,3 m magasra skálázva, ismételve (minden második tükrözve) | 191 KB |
| `haz` | 16_Falusi_haz.png | alfa szerint | 560 × 313 | falusi ház (`railBG`), 6,5 egység széles | 43 KB |
| `templom` | 17_Falusi_templom.png | alfa szerint | 420 × 544 | falusi templom (`railBG`), 10 egység | 31 KB |
| `berhaz` | 18_Varosi_berhaz.png | alfa szerint | 560 × 414 | városi bérház (`railBG`, városi táj), 8 egység | 53 KB |
| `csarnok` | 19_Varosi_haz_csarnokkal.png | alfa szerint | 760 × 376 | városi ház csarnokkal (`railBG`), 13 egység | 49 KB |
| `remiz` | 20_Futohaz_remiz.png | alfa szerint | 900 × 426 | fűtőház a járműválasztó (garázs) jelenetben (`garScene`) | 82 KB |
| `fahaz` | 21_Belarusz_fahaz.png | alfa szerint | 520 × 293 | belarusz faház (`drawWarMid`, blr), 6 egység | 37 KB |
| `kemenyek` | 22_Leegett_falu_kemenyei.png | alfa szerint | 640 × 260 | leégett falu kéményei (`drawWarMid`, len), 9 egység | 35 KB |
| `hid` | 23_Deli_osszekoto_vasuti_hid.png | 105,140 – 1392,378 | 1287 × 238 | a Déli összekötő híd rácsos tartója (`drawBridge`): 6 m magas, nyílásonként ismételve, elöl a vonat előtt is | 79 KB |
| `piller` | 23_Deli_osszekoto_vasuti_hid.png | 708,378 – 790,526 | 82 × 148 | a híd pillére (`drawBridge`), 2,4 m széles | 4 KB |
| `latkep` | 24_Pesti_ipari_latkep.png | 0,222 – 1493,390 | 1493 × 168 | pesti ipari látkép a horizonton (`drawWarMid`, bud), a képernyő 13%-a magasan, ismételve | 45 KB |
| `rendezo` | 24_Pesti_ipari_latkep.png | 0,400 – 1493,560 | 1493 × 160 | a ferencvárosi rendező kocsisorai (`drawWarMid`, bud), ismételve | 80 KB |
| `skoda` | 39_Skoda_Felicia_kombi.png | alfa szerint | 300 × 128 | országúti autó (`railBG`), menetirány szerint tükrözve | 10 KB |
| `lada` | 40_Lada_2105.png | alfa szerint | 300 × 97 | országúti autó (`railBG`); tükrözve mentve, hogy jobbra nézzen | 9 KB |
| `allo` | 37_Emberek_allo.png | alfa szerint | 600 × 216 | álló emberek: 8 alak (utasok, kalauz, pályamunkás) | 47 KB |
| `jaras` | 42_Karakter_jaras_fazisok.png | 0,0 – 1344,756 | 1344 × 756 | járó emberek: 6 alak × 4 járásfázis | 79 KB |

- **Állomásépületek:** a fal szélei és alja ki van mérve (`wall`), így a fal pontosan 17 m széles a játékban; a névtábla és az óra a régi helyén marad. Éjjel az ablakok egy része kivilágít (`wins`).
- **Metrófal:** szürkeárnyalatos, a csempe átlaga 215-re normálva. A játék az állomás színével szorozza (`multiply`), a vonalcsíkot (`stripe`) a vonal színével festi, az alsó betonsávot (`base`) semleges szürkével.
- **Emberek:** az álló és a járó alak párban van (pl. a zöld kabátos nő áll és jár is). A kalauz a sapkás, a pályamunkás a narancs mellényes alak. A háborús (1939–45) menetekben is a fényképes alakok jelennek meg.
- **Autók:** a vasúti átjárón áthaladó autók szemből vagy hátulról látszanak; ehhez nincs kép, ezek rajzolva maradtak. Az országúton haladó autók oldalnézetből Škoda és Lada képet kaptak.

Nem használt forrásképek: `03` és `04` (helyettük a v2 változatok), `38` és `41` (egyfázisú járó alakok; helyettük a `42` járásfázisai), `43` (kerékrugózás, csak minta).
