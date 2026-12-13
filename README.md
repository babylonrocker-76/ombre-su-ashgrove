# Ombre su Ashgrove

Survival horror in prima persona, ispirato al cosmic horror, giocabile da browser.
Three.js (incluso in `game/vendor/`, nessuna dipendenza esterna obbligatoria) servito da Nginx in un container Docker.

## Avvio

```bash
docker compose up --build -d
```

Poi apri http://localhost:8080 nel browser (Chrome, Firefox o Edge desktop).

Per fermarlo: `docker compose down`.

Senza compose:

```bash
docker build -t ombre-su-ashgrove .
docker run -d -p 8080:80 --name ombre-su-ashgrove ombre-su-ashgrove
```

## Comandi

| Tasto | Azione |
|---|---|
| W A S D | muoversi |
| Mouse | guardarsi intorno |
| Shift | correre (fa rumore) |
| C | accovacciarsi (silenzioso) |
| Clic sinistro | attacco / sparo |
| Clic destro | calcio di karate (respinge) |
| E | interagire, raccogliere, leggere |
| F | torcia |
| Tab / I | zaino, ferite, documenti |
| Q | cura rapida (usa l'oggetto giusto per la ferita peggiore) |
| V | accarezzare Pepe (recupera sanità) |
| G | lanciare un razzo |
| M | mappa |
| 1-4 | cambiare arma |
| Invio | saltare il prologo |
| Invio / E | continuare nei pannelli della storia |

## Storia

Ashgrove, 14 novembre. Leo, 16 anni, esce dalla lezione di karate e aspetta il padre, l'agente Daniele Marchi, che ha promesso di passarlo a prendere alle 20:45. Non arriverà.

- **Prologo con calma**: si parte dentro il dojo. Si recupera la borsa (stranamente pesante), si guardano la foto dell'esame di cintura e l'avviso del sensei, si esce a chiamare papà (segreteria) e ci si siede sulla panchina del solito appuntamento. Intanto arrivano i presagi: il cane che smette di abbaiare, il lampione che sfarfalla, il ronzio, una stella verde che scende. Il meteorite cade solo quando ci si siede (o dopo qualche minuto). **Invio** salta il prologo.
- **Pannelli della storia**: i momenti chiave si aprono in un pannello che mette in pausa il gioco e mostra il testo un paragrafo alla volta. Si continua con **Invio**, **E** o il pulsante.
- **Obiettivo sempre chiaro**: in alto a sinistra c'è l'obiettivo corrente, la bussola indica dove andare (prima la porta dell'edificio, poi il punto esatto). Nello zaino (**Tab**) il **Diario di Leo** riassume cosa ha scoperto, e **Documenti** conserva tutto ciò che ha letto. Gli indizi trovati in anticipo contano: l'obiettivo salta i passi già fatti.
- **La traccia di papà**: stazione di polizia (registro di turno, la scrivania di papà con un cassetto a combinazione e il suo taccuino, l'armadietto dei reperti) → auto 3 al parco (biglietto, radio, berretto) → caserma dei pompieri (generatore, bende insanguinate, radio d'emergenza) → farmacia → casa del professor Halden in via dei Tigli, dietro la scuola (porta sfondata, telescopio, appunti).
- **La lore**: il meteorite è un seme che "canta" sotto la soglia dell'udito. Chi lo ascolta troppo, o viene morso, è "chiamato": cammina verso il cratere e, quando tocca il seme, diventa un Sussurrante. I mostri erano gente di Ashgrove. Ma di giorno il seme dorme: chi resiste fino all'alba senza toccarlo torna sé stesso. Papà è stato morso.
- **Il finale**: papà cammina verso il cratere. Pepe sente la sua voce e ti fa strada. Una volta trovato, papà ti segue, ma ogni tanto il Canto lo riprende e torna verso il parco: va richiamato con **E**. Va portato nella luce della caserma e tenuto lì fino all'alba. Alle 04:00 l'onda del cratere spegne il generatore: va riacceso in fretta.
- **Più finali**: papà salvato, papà perso nel cratere, papà mai trovato, oppure la morte.
- La notte dura di più (circa 16 minuti reali dalle 21:00 alle 06:00) per dare tempo di esplorare.

## Grafica e dinamiche

- **Materiali fotografici PBR** (colore, normal map, rugosità, occlusione) da scansioni reali: asfalto bagnato con pozzanghere, marciapiedi, mattoni, assi di legno, tegole, pavimenti, erba, corteccia, metallo arrugginito, terra bruciata.
- **Oggetti fotorealistici**: lampioni in ghisa, idranti, bidoni e sacchi della spazzatura, barili, panchine, barriere stradali, un'auto coperta da un telo, tronchi caduti e massi bruciati attorno al cratere.
- **Mostri lovecraftiani**: i Sussurranti sono figure scheletriche troppo alte, ingobbite, senza occhi, con braccia che arrivano alle ginocchia, dita ad artiglio, ginocchia rovesciate, costole e vertebre in vista, pelle viscida attraversata da vene di icore verde che pulsano. La testa si apre come un fiore di carne con file di denti e una gola luminosa; tentacoli con ventose pendono dal mento e dalla schiena. Muovono la testa a scatti, come se ascoltassero. Le Larve di Luce hanno un guscio gelatinoso pieno di occhi.
- **Mano in prima persona** modellata: pugno chiuso con nocche, falangi, unghie e pollice, pelle con riflesso sottocutaneo e manica del karategi.
- **Illuminazione d'ambiente da HDRI notturna**: riflessi realistici su asfalto, vetri, carrozzerie e pelle viscida dei mostri.
- **Ombre della luna** che seguono il giocatore, torcia con fascio realistico (anello della parabola) e alone nella pioggia.
- **Nebbia volumetrica**: più densa al suolo e a chiazze, sfuma con l'altezza.
- **Modelli nuovi**: case con tetto a capanna e rivestimento in legno, edifici pubblici con parapetto e zoccolo, finestre con cornici, montanti e davanzali, interni illuminati con tende, marciapiedi rialzati con cordolo, strisce pedonali, lampioni in ghisa con coni di luce, alberi con rami e chiome di foglie, erba alta, auto con carrozzeria smussata, vetri, ruote e fari.
- Post-processing: antialiasing MSAA, occlusione ambientale GTAO (qualità alta), bloom, color grading cinematografico (ombre fredde, luci calde), grana da pellicola, vignettatura e aberrazione cromatica che cresce quando la sanità mentale cala.
- **Qualità grafica** selezionabile nella schermata iniziale: Alta, Media, Bassa (per PC lenti). La scelta viene ricordata dal browser; si può forzare anche con `?q=bassa` nell'indirizzo.
- Ombre dinamiche della torcia, pioggia, nebbia bassa, strade bagnate e finestre illuminate che si spengono col blackout.
- Bussola in alto con il rombo ◆ verso l'obiettivo e la distanza. Un cerchio al centro mostra quanto rumore fai. Le icone **?** e **!** sopra i mostri indicano se ti stanno cercando o inseguendo.
- Suggerimenti contestuali la prima volta che servono. Colpi con schizzi di icore, hit-marker, scossone e indicatore della direzione del danno.
- Eventi: la telefonata di papà, lo spavento nella scuola, un'ombra che attraversa la strada, l'allarme di un'auto, la radio della polizia. Alle 00:00, 02:00 e 04:00 il cratere pulsa e libera nuove creature.

## Struttura

```
Dockerfile, nginx.conf, docker-compose.yml
game/index.html            tutto il gioco (logica, grafica procedurale, audio sintetizzato)
game/vendor/three.module.min.js   Three.js r160
game/vendor/addons/               addon di Three.js r160 (post-processing, GTAO, EXRLoader, RoundedBox)
game/assets/textures/ph/          texture fotografiche PBR (Poly Haven)
game/assets/textures/             fogliame, erba e mappe procedurali originali
game/assets/models/               modelli glTF (Poly Haven)
game/assets/hdri/night.exr        HDRI notturna per l'illuminazione d'ambiente
tools/gen_textures.py             rigenera le texture (Python 3, numpy, Pillow)
```

## Crediti delle risorse

- **Texture fotografiche** (Poly Haven, CC0): asphalt_02, concrete_pavement, brick_wall_02, weathered_plank_siding, grey_roof_tiles_02, laminate_floor_02, sparse_grass, bark_brown_02, rusty_metal_02, burned_ground_01. In `game/assets/textures/ph/`.
- **Modelli 3D** (Poly Haven, CC0): street_lamp_01, fire_hydrant, metal_trash_can, painted_wooden_bench, trashbag, Barrel_01, concrete_road_barrier, covered_car, boulder_01, dead_tree_trunk. In `game/assets/models/`.
- HDRI `night.exr`: "Dikhololo Night" di [Poly Haven](https://polyhaven.com), CC0, nella versione ridotta del pacchetto npm `@pmndrs/assets` (CC0).
- Mostri, mano, alberi, case, auto, fogliame, erba e mappa del bagnato dell'asfalto: originali, generati dal codice del gioco e da `tools/gen_textures.py`.
- Three.js e i suoi addon: licenza MIT.
