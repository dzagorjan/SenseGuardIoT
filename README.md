# SenseGuard IoT

## IoT sustav za nadzor senzorskih podataka i detekciju anomalija

Projekt iz kolegija Razvoj IT rješenja.

## Opis projekta

SenseGuard IoT je sustav namijenjen praćenju rada virtualnih industrijskih uređaja i detekciji nepravilnosti u njihovu radu. Sustav koristi simulirane senzore temperature, vibracija i potrošnje električne energije, čiji se podaci prenose putem MQTT protokola, pohranjuju u bazu podataka i prikazuju u web aplikaciji.

## Predviđene funkcionalnosti

- Simulacija rada virtualnih IoT uređaja i senzora.
- Prikupljanje, obrada i pohrana mjerenja.
- Vizualizacija senzorskih podataka.
- Ručno i automatsko simuliranje anomalija.
- Detekcija anomalija na temelju definiranih pravila.
- Generiranje upozorenja i pregled povijesti anomalija.

## Tehnologije

- Python
- MQTT
- Eclipse Mosquitto
- Paho MQTT
- FastAPI
- PostgreSQL
- Vue.js
- Tailwind CSS
- Chart.js
- Docker i Docker Compose

## Pokretanje projekta

Potrebno je imati instaliran i pokrenut Docker Desktop.

Kopirati datoteku .env.example u .env.

Pokrenuti Docker Compose naredbom:

`docker compose up -d`

Provjeriti status kontejnera:

`docker compose ps`

## Autor

Domagoj Zagorjan

Kolegij: Razvoj IT rješenja