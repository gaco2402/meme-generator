# Meme Generator

Spletna aplikacija v Pythonu (Flask + Pillow), ki iz naložene slike in dveh besedil (zgoraj in spodaj) ustvari klasičen meme. Aplikacija je pripravljena za zagon v Dockerju.

## Funkcionalnosti

- nalaganje slike prek HTML obrazca (JPEG, PNG, GIF, WEBP, BMP; do 10 MB),
- vnos zgornjega in spodnjega teksta,
- generiranje mema (beli napis s črnim robom, samodejna velikost in prelom besedila),
- prikaz mema v brskalniku in povezava za prenos.

## Tehnologije

- Python 3.12
- Flask (spletni okvir)
- Pillow (obdelava slik)
- Docker / Docker Compose

## Zagon z Dockerjem

```bash
docker build -t meme-generator .
docker run -p 5000:5000 meme-generator
```

Aplikacija je nato na <http://localhost:5000>.

Preverjanje, da kontejner teče:

```bash
docker ps
```

### Docker Compose

```bash
docker compose up --build
```

## Struktura projekta

```
app.py                 # Flask aplikacija (prejem datoteke -> obdelava -> vrnitev slike)
templates/index.html   # HTML obrazec in prikaz mema
requirements.txt       # Python odvisnosti
Dockerfile
docker-compose.yml
.github/workflows/     # GitHub Actions: build ob pushu
```

## GitHub Actions

Workflow `docker-build.yml` ob vsakem pushu zgradi Docker sliko in preveri, da aplikacija odgovarja na `/health`.
