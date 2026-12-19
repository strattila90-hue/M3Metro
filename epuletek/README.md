# Épületek rajzai

> **Megjegyzés:** a játék mostantól fényképszerű képeket használ az épületekhez és a tájhoz (lásd [`../kepek`](../kepek/README.md)). Az itt látható rajzok a játék saját, rajzolt változatai; ezek tartalékként maradtak meg, amíg a kép betöltődik.

Az M3Metro játék összes épülete és építménye, külön PNG-ben, valamint egy összesítő lap: [`osszes.png`](osszes.png).

![Az összes épület](osszes.png)

A járművekkel ellentétben az épületekről **nem készül előre kép**: a játék minden képkockánál vektorosan, közvetlenül a jelenetbe rajzolja őket, a kamera aktuális méretarányával (`ppm`, px/m). Ezért **nincs rögzített felbontásuk**, bármekkora méretben élesek.

A kimentéshez a [`tools/rajzok.js`](../tools/rajzok.js) a játék saját rajzolókódját futtatja, változtatás nélkül, egy külön vászonra:

- `drawRailStation`, `drawStation`, `drawBridge`: maguk a függvények;
- a táj és a garázs épületei: a `railBG`, `drawWarMid` és `garScene` függvényekből kivágott kódrészletek.

Minden kép **nappali** fénnyel készült; éjjel a színek a `[16,22,26]` szín felé sötétülnek. A tájelemek **őszi** évszakkal készültek (így látszik a kéményfüst; nyáron nincs füst, télen havas a háztető).

```
node tools/rajzok.js
```

## Felbontás képenként

| Kép | Méretarány a kimentett képen | Kép (px) | A játékban |
|---|---|---|---|
| [Felvételi épület – személyállomás](allomas_szemely.png) | 56 px/m | 1344 × 728 | `ppm` (vasúton képernyőszélesség / 100 m × nagyítás) |
| [Felvételi épület – teherállomás](allomas_teher.png) | 56 px/m | 1344 × 728 | ugyanaz |
| [Metróállomás, teljes hossz](metro_allomas.png) | 20 px/m | 3260 × 144 | `ppm` (metrón képernyőszélesség / 72 m × nagyítás) |
| [Metróállomás, részlet](metro_allomas_reszlet.png) | 56 px/m | 2576 × 403 | ugyanaz |
| [Falusi ház](falusi_haz.png), [templom](falusi_templom.png), [városi ház](varosi_haz.png), [városi ház csarnokkal](varosi_haz_csarnokkal.png) | 1 egység (`ms`) = 56 px | 336 × 481, 515 × 817, 414 × 302, 716 × 302 | `ms = 0,42 · ppm` (a középső, távolabbi sáv kisebb méretarányú) |
| [Leégett falu](leegett_falu.png), [belarusz faház](belarusz_fahaz.png) | 1 egység (`ms`) = 56 px | 526 × 168, 291 × 246 | `ms = 0,42 · ppm` |
| [Pesti látkép](pesti_latkep.png) | képernyőarányos (1000 px magas képernyőre), a rendező 10 px/m | 1600 × 600 | a képernyő magasságához mérve |
| [Fűtőház (remíz)](futohaz_remiz.png) | képernyőarányos (1000 × 560 px-es jelenetből kivágva) | 600 × 260 | a garázs menü vásznához mérve |
| [Déli összekötő vasúti híd](deli_osszekoto_hid.png) | 8 px/m, 200 m-es híd | 1760 × 176 | `ppm` |

## Rajzolási paraméterek

### Vasúti felvételi épület (`drawRailStation`)
- **Méret:**
  - homlokzat 17 m széles, 6,4 m magas, a pálya fölött 1,3 m-rel (peronszint);
  - tető 2,6 m magas trapéz, oldalt 0,8 m túlnyúlással, a tetején 2,4 m-rel beljebb;
  - a tetőn 0,35 m-enként cserépsor;
  - kémény 0,7 × 1,4 m.
- **Színek:**
  - fal `#d8b86e` (személyállomás) vagy `#a9a59a` (teherállomás);
  - párkány és ablakkeret `#efe4c6`;
  - tető `#9c4a33`, kémény `#7d3a28`.
- **Ablakok:** 6 oszlop 2,6 m-enként, 1,1 m szélesek. Két szinten 1,6 m magasak; a középső két oszlopban földszinti, 2,4 m magas ajtóablak van. Nappal `#33403f`, éjjel `#ffd896` (véletlenszerűen, kb. 75%-uk ég).
- **Névtábla és óra:**
  - névtábla `#0f3a78`, fehér Saira Condensed 700 betű, 0,62 m betűmérettel; csak akkor jelenik meg, ha a betű legalább 4 px;
  - állomásóra 0,5 m sugárral, a játékidőt mutatja.
- **Elhelyezés:** a peronlámpák 24 m-enként állnak 5,2 m magasan, a peron két végén névtábla oszlopon. Ezek a képen nem szerepelnek, mert a peron mentén, az épülettől messze vannak.

### Metróállomás (`drawStation`)
- **Méret:** 159 m hosszú (`ST_A` = 145 m a megálló előtt, 14 m utána), a fal 6,3 m magas.
- **Fal:**
  - a fal színe állomásonként más (a `LINES` táblából; a képen a Deák Ferenc tér az M3-on);
  - 0,5 × 0,25 m-es csempeháló, csak akkor rajzolódik ki, ha egy csempe legalább 5 px széles, és nincs takarékos mód;
  - 0,12 m-es csík a vonal színében, 4,95 m magasan;
  - alul 1,3 m-es sötét sáv;
  - fölötte a mennyezet (`#15151a`) és egy 0,12 m-es fénycsík (`#fff3d2`); a végfalak 0,4 m vastagok.
- **Névtábla és óra:**
  - két névtábla (a megállóhely előtt 100 m-re és 32 m-re): `#0d2a52`, 0,72 m magas, 0,5 m-es betűvel, a vonal jelével;
  - digitális óra 66 m-re: 2,2 × 0,6 m, narancs (`#ff9a3c`) IBM Plex Mono betűvel;
  - mindkettő csak akkor jelenik meg, ha a betű legalább 6 px.

### Táj a felszíni útvonalakon (`railBG`, középső sáv)
- **Elhelyezés:**
  - a sáv 7 egységnyi szakaszokra oszlik, 0,4-es parallaxissal, és `ms = 0,42 · ppm` méretaránnyal rajzolódik;
  - hogy egy szakaszra mi kerül, azt egy determinisztikus hash dönti el: fa < 0,42 ≤ ház < 0,56 ≤ templom < 0,60 ≤ jegenyesor < 0,68 ≤ tehenek < 0,74;
  - városi útvonalon 0,56 és 0,80 között városi ház áll, 0,76 fölött csarnokkal.
- **Falusi ház:**
  - méret: 5 × 3,4 egység, tetőgerinc a falmagasság 1,7-szeresénél;
  - színek: fal `[226,214,186]`, tető `[168,70,46]` (télen `[236,238,242]`), kémény `[120,60,44]` 0,5 egység széles;
  - nyáron kívül füstöl a kémény; két ablak van rajta.
- **Templom:**
  - hajó 7 × 4 egység `[236,228,206]`, tető `[140,60,40]`;
  - torony 1,6 egység széles és a hajó 2,2-szerese magas, zöld sisakkal (`[70,80,70]`, a hajó 3,3-szereséig);
  - arany kereszt `[200,170,60]`, toronyóra.
- **Városi ház:** 7 × 5 egység, `[140,136,128]`, 4 ablak. A csarnokos változatnál mellette 4,4 egység széles, 3 egység magas csarnok áll (1,5 egység fal, rajta félkörív) (`[190,190,186]`).

### Háborús táj (`drawWarMid`)
- **Leégett falu (Leningrád):** 3 álló kémény (0,7 × 2,6 egység, `[90,70,60]`), 3 egységenként, alatta 9 egység hosszú romsáv. A hash 0,55 és 0,60 közé eső szakaszain jelenik meg.
- **Belarusz faház:** 4,4 × 2,6 egység, `[110,84,60]`, 4 gerendasor, a tető a falmagasság 1,6-szereséig ér. A hash 0,60 és 0,68 közé eső szakaszain jelenik meg.
- **Pesti látkép:**
  - a Gellért-hegy vonulata a Citadellával: a képernyőmagasság 5%-a, ±30% hullámzással, kiugró résszel;
  - 14 gyárkémény a képernyőmagasság 6–13%-ával, füsttel;
  - előtte a rendező 4 vágánya, rajtuk 12 × 3 m-es kocsik, soronként növekvő méretaránnyal (0,5 + 0,1 · sor).

### Fűtőház (remíz) a garázs menüben (`garScene`)
- **Méret:** a vászon szélességének 5–55%-án, a magasság 36%-án áll, a tető gerince a magasság 50%-áig ér.
- **Színek:** fal `[150,92,70]`, tető `[110,60,46]`.
- **Kapuk:** 3 íves kapu (0,12 · szélesség, 0,22 · magasság + félkörív), éjjel kivilágítva. A színek a valós napszak szerint sötétülnek.

### Déli összekötő vasúti híd (`drawBridge`)
- **Elhelyezés:** csak a budapesti háborús útvonalon van, az első két állomás közti szakasz 42–53%-án (a képen 200 m).
- **Szerkezet:**
  - 4 rácsos mező, 6 m magas tartóval, mezőnként 8 átlóval;
  - a rács vonalvastagsága 0,12 m (hátsó réteg) és 0,16 m (első réteg, a vonat előtt).
- **Pillérek, pálya, víz:**
  - pillérek 2,4 m szélesek, `[150,140,128]` színűek;
  - a pálya 0,5 m vastag, `#3a3a38`;
  - alatta a Duna `[96,120,128]`, csillogó hullámokkal.

A képek pontos kimentési paraméterei (vászonméret, méretarány, állomásnév, falszín) a [`parameterek.json`](parameterek.json) fájlban vannak.
