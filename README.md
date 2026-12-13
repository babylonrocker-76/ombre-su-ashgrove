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
| V | accarezzare Pepe (recupera sanità) |
| G | lanciare un razzo |
| M | mappa |
| 1-4 | cambiare arma |
| Invio | saltare l'intro |

## Struttura

```
Dockerfile, nginx.conf, docker-compose.yml
game/index.html            tutto il gioco (logica, grafica procedurale, audio sintetizzato)
game/vendor/three.module.min.js   Three.js r160
```

## Audio

Tutto l'audio è generato in tempo reale con Web Audio, senza file esterni:

- **Colonna sonora adattiva:** pad e campane malinconiche nel prologo, armonie frigie inquietanti di notte, accordi più caldi nel rifugio dei pompieri. Si aggiungono archi dissonanti, sub-basso e un battito cardiaco quando i mostri si avvicinano o la sanità mentale crolla.
- **Audio 3D (HRTF):** sussurri e ringhi dei mostri, Pepe che soffia, miagola e fa le fusa, il ronzio del cratere, il generatore, l'allarme. Le cuffie sono consigliate.
- **Ambiente:** vento, grilli e cani lontani prima dell'impatto (poi il silenzio), rombi lontani, passi che cambiano con corsa e accovacciamento, riverbero.
