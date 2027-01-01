# SenseGuard IoT

## Opis projekta

SenseGuard IoT je informacijski sustav za nadzor
senzorskih podataka i automatsku detekciju anomalija
u simuliranom industrijskom okruženju.

Projekt je izrađen za potrebe kolegija Razvoj IT rješenja.

Umjesto fizičkih IoT uređaja, sustav koristi Python
simulator koji generira sintetičke podatke temperature,
vibracija i električne snage.

Podaci se putem MQTT protokola šalju backend aplikaciji,
obrađuju, pohranjuju u PostgreSQL bazu podataka i
prikazuju u web aplikaciji u stvarnom vremenu.

## Funkcionalnosti

- Simulacija pet industrijskih IoT uređaja
- Generiranje podataka s ukupno 15 virtualnih senzora
- MQTT komunikacija između simulatora i backenda
- Pohrana senzorskih podataka u PostgreSQL bazu
- Automatska detekcija anomalija na temelju pravila
- Ručno i automatsko simuliranje anomalija
- Generiranje i upravljanje upozorenjima
- Prikaz povijesnih senzorskih podataka
- Vizualizacija podataka pomoću grafikona
- WebSocket komunikacija u stvarnom vremenu
- REST API za pristup podacima
- Pokretanje sustava pomoću Docker Composea

## Korištene tehnologije

| Komponenta | Tehnologija |
|---|---|
| IoT simulator | Python |
| Komunikacijski protokol | MQTT |
| MQTT broker | Eclipse Mosquitto |
| MQTT klijent | Paho MQTT |
| Backend | FastAPI |
| Validacija podataka | Pydantic |
| Baza podataka | PostgreSQL |
| ORM | SQLAlchemy |
| Migracije baze | Alembic |
| Frontend | Vue.js 3 |
| Upravljanje stanjem | Pinia |
| Navigacija | Vue Router |
| Korisničko sučelje | Tailwind CSS |
| Vizualizacija | Chart.js |
| Real-time komunikacija | WebSocket |
| Web poslužitelj | Nginx |
| Kontejnerizacija | Docker i Docker Compose |
| Testiranje | Python unittest |
| Verz ioniranje | Git i GitHub |

## Virtualni IoT uređaji

| ID | Uređaj |
|---|---|
| DEV-001 | Elektromotor |
| DEV-002 | Industrijska pumpa |
| DEV-003 | Ventilator |
| DEV-004 | Kompresor |
| DEV-005 | Transportna traka |

Svaki uređaj sadrži tri virtualna senzora:

- Temperatura (°C)
- Vibracije (mm/s)
- Električna snaga (W)

Zadani interval generiranja podataka iznosi 5 sekundi.

## Detekcija anomalija

Sustav koristi algoritme detekcije temeljene na
fiksno definiranim pravilima.

| Anomalija | Opis |
|---|---|
| Threshold | Prekoračenje graničnih vrijednosti |
| Spike | Nagla promjena vrijednosti |
| Drift | Postupna promjena vrijednosti |
| Flatline | Ponavljanje konstantne vrijednosti |
| Noise | Izražene oscilacije vrijednosti |
| Missing data | Izostanak senzorskih podataka |
| Level shift | Trajna promjena razine vrijednosti |

Simulator omogućuje generiranje šest vrsta anomalija,
dok backend dodatno detektira prekoračenje granica.

Pravila detekcije definirana su u datoteci:

backend/app/anomaly_rules.py

Algoritmi detekcije implementirani su u datoteci:

backend/app/anomaly_detector.py

Granične vrijednosti prilagođene su sintetičkim
podacima i ne predstavljaju industrijske standarde.

## Struktura projekta

```text
SenseGuardIoT/
├── backend/
├── frontend/
├── simulator/
├── mosquitto/
├── nginx/
├── tests/
│   └── test_backend.py
├── docs/
│   └── architecture.md
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Preduvjeti

Za pokretanje kompletnog sustava potrebno je imati:

- Docker Desktop ili Docker Engine
- Docker Compose
- Git (za kloniranje repozitorija)

Python i Node.js nisu potrebni za pokretanje
Dockerizirane verzije aplikacije.

## Instalacija i prvo pokretanje

Nakon kloniranja repozitorija otvoriti korijenski
direktorij projekta.

Kreirati lokalnu konfiguracijsku datoteku.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux:

```bash
cp .env.example .env
```

U datoteci .env postaviti odgovarajuću lozinku
PostgreSQL baze i ostale konfiguracijske vrijednosti.

Pokrenuti bazu podataka i MQTT broker:

```bash
docker compose -p senseguard-iot up -d db mosquitto
```

Pričekati da PostgreSQL bude spreman za rad.

Izgraditi backend:

```bash
docker compose -p senseguard-iot build backend
```

Izvršiti migracije baze podataka:

```bash
docker compose -p senseguard-iot run --rm --no-deps backend alembic upgrade head
```

Pokrenuti kompletan sustav:

```bash
docker compose -p senseguard-iot up -d --build
```

Provjeriti stanje kontejnera:

```bash
docker compose -p senseguard-iot ps
```

Simulator automatski generira podatke, a backend
registrira uređaje i senzore nakon primitka telemetrije.

## Pristup aplikaciji

| Servis | Adresa |
|---|---|
| Web aplikacija | http://localhost:8080 |
| REST API dokumentacija | http://localhost:8000/docs |
| Backend Health | http://localhost:8000/health |
| Health preko Nginxa | http://localhost:8080/api/health |

## Korisničko sučelje

Aplikacija sadrži pet glavnih stranica:

### Dashboard

Pregled stanja sustava, broja uređaja i senzora,
statistike anomalija i posljednjih upozorenja.

### Uređaji

Pregled virtualnih industrijskih uređaja,
njihovih senzora i dostupnosti očitanja.

### Senzori

Prikaz posljednjih očitanja i povijesnih
senzorskih podataka pomoću grafikona.

### Upozorenja

Pregled, filtriranje, detalji i označavanje
upozorenja kao riješenih.

### Simulacija

Ručno aktiviranje odabrane vrste anomalije
na odabranom uređaju i senzoru.

## Testiranje

Automatizirani testovi implementirani su pomoću
Python modula unittest.

Za lokalno pokretanje testova potreban je Python 3.12
ili kompatibilna verzija.

```bash
python -m unittest discover -s tests -v
```

Rezultati automatiziranog testiranja:

- Ukupan broj testova: 12
- Uspješni testovi: 12
- Neuspješni testovi: 0
- Izmjereno vrijeme izvršavanja: 0.004 s

Testovi obuhvaćaju fiksna pravila, normalne vrijednosti,
algoritme detekcije anomalija i nedostajuće podatke.

Provedene su i integracijske provjere komunikacije
između komponenti, REST API-ja, WebSocketa,
korisničkog sučelja i trajnosti podataka.

## Sigurnost

Implementirane sigurnosne mjere:

- Validacija ulaznih podataka pomoću Pydantica
- Parametrizirani SQL upiti
- Odvajanje konfiguracije od programskog koda
- Izuzimanje .env datoteke iz Git repozitorija
- Lokalno vezivanje objavljenih mrežnih portova
- Izolacija servisa unutar Docker kontejnera

Projekt je namijenjen lokalnom demonstracijskom radu.

Autentifikacija, autorizacija, HTTPS, MQTT
autentifikacija i ograničavanje broja zahtjeva
nisu dio trenutne implementacije.

Sustav nije namijenjen javnom produkcijskom
korištenju bez dodatnih sigurnosnih mjera.

## Zaustavljanje sustava

```bash
docker compose -p senseguard-iot down
```

Podaci ostaju pohranjeni u Docker volumenima.

Za ponovno pokretanje postojećeg sustava:

```bash
docker compose -p senseguard-iot up -d
```

## Dokumentacija arhitekture

Detaljan opis arhitekture, komunikacije između
komponenti i modela podataka dostupan je u:

[Arhitektura sustava](docs/architecture.md)

## Mogućnosti buduće nadogradnje

- Povezivanje fizičkih IoT uređaja
- Napredni algoritmi detekcije anomalija
- Autentifikacija i autorizacija korisnika
- Sigurna komunikacija korištenjem TLS protokola
- Skaliranje sustava i optimizacija pohrane podataka

## Autor

Domagoj Zagorjan
(AI helped)

Kolegij: Razvoj IT rješenja