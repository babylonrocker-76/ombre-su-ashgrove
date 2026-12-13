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
