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
| Invio | saltare l'intro |

## Grafica e dinamiche

- **Materiali PBR** (colore, normal map, rugosità, occlusione) per asfalto bagnato con pozzanghere e crepe, marciapiedi in lastre, mattoni, assi di legno verniciate, tegole, pavimenti, terreno, corteccia e metallo arrugginito. Sono texture originali generate da `tools/gen_textures.py`.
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
game/assets/textures/             texture PBR procedurali originali
game/assets/hdri/night.exr        HDRI notturna per l'illuminazione d'ambiente
tools/gen_textures.py             rigenera le texture (Python 3, numpy, Pillow)
```

## Crediti delle risorse

- Texture e modelli: tutti originali, generati dal codice del gioco e da `tools/gen_textures.py`.
- HDRI `night.exr`: "Dikhololo Night" di [Poly Haven](https://polyhaven.com), licenza CC0, nella versione ridotta del pacchetto npm `@pmndrs/assets` (CC0).
- Three.js e i suoi addon: licenza MIT.

## Audio

Tutto l'audio è generato in tempo reale con Web Audio, senza file esterni:

- **Colonna sonora adattiva:** pad e campane malinconiche nel prologo, armonie frigie inquietanti di notte, accordi più caldi nel rifugio dei pompieri. Si aggiungono archi dissonanti, sub-basso e un battito cardiaco quando i mostri si avvicinano o la sanità mentale crolla.
- **Audio 3D (HRTF):** sussurri e ringhi dei mostri, Pepe che soffia, miagola e fa le fusa, il ronzio del cratere, il generatore, l'allarme. Le cuffie sono consigliate.
- **Ambiente:** vento, grilli e cani lontani prima dell'impatto (poi il silenzio), rombi lontani, passi che cambiano con corsa e accovacciamento, riverbero.
