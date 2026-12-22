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

## Simulator IoT uređaja

SenseGuard IoT simulator generira sintetičke senzorske
podatke za pet virtualnih industrijskih uređaja.

### Virtualni uređaji

| ID uređaja | Naziv uređaja |
|------------|---------------|
| DEV-001 | Elektromotor |
| DEV-002 | Industrijska pumpa |
| DEV-003 | Industrijski ventilator |
| DEV-004 | Kompresor |
| DEV-005 | Transportna traka |

Svaki uređaj sadrži tri virtualna senzora:

- Temperatura (°C)
- Vibracije (mm/s)
- Električna snaga (W)

Simulator generira telemetrijske podatke svakih pet sekundi i šalje poruke u JSON formatu MQTT brokeru.

### Struktura MQTT topica

senseguard/devices/{device_id}/telemetry

### Pokretanje simulatora

```bash
docker compose -p senseguard-iot up -d --build
```

### Praćenje logova simulatora

```bash
docker compose -p senseguard-iot logs -f simulator
```

### Pretplata na sve telemetrijske poruke

```bash
docker exec -it senseguard-mqtt mosquitto_sub -h localhost -t "senseguard/devices/+/telemetry" -v
```

### Konfiguracija simulatora

Interval simulacije moguće je konfigurirati pomoću varijable okruženja SIMULATION_INTERVAL.

Simulator podržava automatsko ponovno povezivanje s MQTT brokerom i koristi razinu kvalitete usluge QoS 1 (At least once) za isporuku poruka.

Rasponi senzorskih vrijednosti sintetički su definirani i namijenjeni su u edukacijske svrhe.



## Autor

Domagoj Zagorjan

Kolegij: Razvoj IT rješenja