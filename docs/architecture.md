# Arhitektura sustava SenseGuard IoT

## 1. Pregled arhitekture

SenseGuard IoT temelji se na modularnoj arhitekturi
s odvojenim komponentama za simulaciju, komunikaciju,
obradu, pohranu i vizualizaciju podataka.

Sustav se sastoji od pet Docker servisa povezanih
zajedničkom Docker mrežom senseguard-network.

## 2. Dijagram arhitekture

```mermaid
flowchart TD
    USER["Korisnik / Web preglednik"]

    subgraph Docker["Docker Compose"]
        FE["Vue.js + Nginx"]
        BE["FastAPI Backend"]
        DB[("PostgreSQL")]
        MQTT["Mosquitto MQTT Broker"]
        SIM["Python IoT Simulator"]

        FE <-->|REST API / WebSocket| BE
        BE <-->|SQLAlchemy| DB
        BE <-->|MQTT| MQTT
        MQTT <-->|MQTT| SIM
    end

    USER <-->|HTTP :8080| FE
```

## 3. Komponente sustava

### 3.1. IoT simulator

Python simulator predstavlja pet virtualnih
industrijskih uređaja s ukupno 15 senzora.

Odgovornosti simulatora:

- Generiranje sintetičkih senzorskih podataka
- Simuliranje normalnog ponašanja uređaja
- Generiranje anomalija
- Obrada MQTT naredbi
- Periodičko slanje telemetrije

### 3.2. MQTT broker

Eclipse Mosquitto omogućuje komunikaciju između
simulatora i backend aplikacije korištenjem
publish/subscribe komunikacijskog modela.

Telemetrija pojedinog uređaja objavljuje se na topic:

senseguard/devices/{device_id}/telemetry

Backend se pretplaćuje na topic:

senseguard/devices/+/telemetry

Naredbe za aktiviranje anomalija objavljuju se na:

senseguard/simulator/commands

Komunikacija koristi MQTT QoS 1.

### 3.3. Backend

FastAPI backend predstavlja središnju komponentu
za obradu podataka i poslovnu logiku sustava.

Odgovornosti backenda:

- Primanje MQTT poruka
- Validacija podataka
- Registracija uređaja i senzora
- Pohrana senzorskih očitanja
- Detekcija anomalija
- Generiranje upozorenja
- Praćenje nedostajućih podataka
- REST API komunikacija
- WebSocket obavijesti o promjenama
- Slanje naredbi simulatoru

### 3.4. Baza podataka

PostgreSQL koristi se za trajnu pohranu uređaja,
senzora, očitanja i upozorenja.

SQLAlchemy omogućuje pristup podacima, dok Alembic
služi za upravljanje migracijama baze podataka.

### 3.5. Frontend i Nginx

Vue.js aplikacija omogućuje korisnički pristup
podacima i funkcionalnostima sustava.

Pinia služi za upravljanje stanjem aplikacije,
Vue Router za navigaciju, a Chart.js za prikaz
povijesnih senzorskih podataka.

Nginx poslužuje izgrađenu Vue aplikaciju i
prosljeđuje REST API i WebSocket zahtjeve backendu.

## 4. Tijek obrade senzorskih podataka

```mermaid
sequenceDiagram
    participant S as Simulator
    participant M as MQTT Broker
    participant B as Backend
    participant D as PostgreSQL
    participant F as Frontend

    S->>M: Objava telemetrije
    M->>B: Prosljeđivanje MQTT poruke
    B->>B: Validacija podataka
    B->>D: Pohrana očitanja
    B->>B: Detekcija anomalija

    opt Detektirana anomalija
        B->>D: Pohrana upozorenja
    end

    B-->>F: WebSocket obavijest
    F->>B: REST API zahtjev
    B->>D: Dohvat podataka
    D-->>B: Rezultat upita
    B-->>F: JSON odgovor
```

Simulator periodički generira senzorske podatke.
Backend obrađuje primljene poruke, pohranjuje
očitanja i provjerava postoje li anomalije.

Nakon obrade telemetrije frontend prima WebSocket
obavijest te putem REST API-ja dohvaća nove podatke.

## 5. Ručno aktiviranje anomalije

```mermaid
sequenceDiagram
    participant U as Korisnik
    participant F as Frontend
    participant B as Backend
    participant M as MQTT Broker
    participant S as Simulator

    U->>F: Odabir uređaja, senzora i anomalije
    F->>B: POST /simulation/activate
    B->>B: Validacija zahtjeva
    B->>M: Objava MQTT naredbe
    M-->>B: Potvrda MQTT objave
    B-->>F: HTTP 202 Accepted
    M->>S: Dostava naredbe
    S->>S: Aktiviranje anomalije
    S->>M: Generiranje izmijenjene telemetrije
```

HTTP odgovor potvrđuje objavu naredbe MQTT brokeru,
ali ne predstavlja izravnu potvrdu simulatora
da je anomalija uspješno izvršena.

## 6. Model baze podataka

```mermaid
erDiagram
    DEVICE ||--o{ SENSOR : contains
    SENSOR ||--o{ READING : generates
    SENSOR ||--o{ ALERT : triggers

    DEVICE {
        string id PK
        string name
        string device_type
        datetime created_at
    }

    SENSOR {
        int id PK
        string device_id FK
        string sensor_type
        string unit
    }

    READING {
        bigint id PK
        int sensor_id FK
        float value
        datetime timestamp
        datetime received_at
    }

    ALERT {
        bigint id PK
        int sensor_id FK
        string anomaly_type
        string severity
        string message
        float value
        datetime timestamp
        datetime created_at
        boolean is_resolved
        datetime resolved_at
    }
```

Relacije između entiteta:

- Jedan uređaj može sadržavati više senzora.
- Jedan senzor može generirati više očitanja.
- Jedan senzor može imati više upozorenja.

## 7. REST API

| Metoda | Endpoint | Namjena |
|---|---|---|
| GET | /health | Provjera backenda i baze |
| GET | /devices | Dohvat uređaja |
| GET | /devices/{id}/sensors | Dohvat senzora uređaja |
| GET | /devices/{id}/latest | Posljednja očitanja |
| GET | /sensors/{id}/readings | Povijest očitanja |
| GET | /alerts | Dohvat upozorenja |
| GET | /alerts/summary | Statistika upozorenja |
| GET | /alerts/{id} | Detalji upozorenja |
| PATCH | /alerts/{id}/resolve | Rješavanje upozorenja |
| POST | /simulation/activate | Aktiviranje anomalije |

Frontend pristupa REST API-ju preko Nginx prefiksa
/api, koji se uklanja prilikom prosljeđivanja
zahtjeva backendu.

## 8. WebSocket komunikacija

WebSocket endpoint dostupan je na putanji /ws.

Backend nakon obrade telemetrije šalje obavijest
o promjeni podataka. Frontend nakon primitka
obavijesti dohvaća ažurirane podatke putem REST API-ja.

U slučaju prekida WebSocket veze frontend pokušava
ponovno uspostaviti vezu i koristi periodičke
REST zahtjeve kao rezervni način rada.

## 9. Pravila detekcije anomalija

Granične vrijednosti definirane su zasebno
za svaki tip uređaja i senzora.

| Uređaj | Temperatura °C | Vibracije mm/s | Snaga W |
|---|---|---|---|
| Elektromotor | 55-75 | 1.5-3.5 | 1000-1500 |
| Industrijska pumpa | 40-60 | 1-3 | 700-1200 |
| Ventilator | 30-50 | 0.5-2 | 300-600 |
| Kompresor | 65-85 | 2-4 | 1500-2500 |
| Transportna traka | 35-55 | 1-2.5 | 500-1000 |

Algoritmi koriste trenutačnu vrijednost,
prethodna očitanja i definirane pragove.

Nedostajući podaci detektiraju se nakon više
od 15 sekundi bez novog očitanja.

Pravila su fiksno definirana u Python kodu.

## 10. Docker infrastruktura

| Servis | Kontejner | Lokalni port |
|---|---|---|
| Mosquitto | senseguard-mqtt | 1883 |
| Simulator | senseguard-simulator | - |
| PostgreSQL | senseguard-db | 5432 |
| Backend | senseguard-backend | 8000 |
| Frontend | senseguard-frontend | 8080 |

Svi servisi povezani su zajedničkom Docker mrežom.

Docker volumeni omogućuju trajnu pohranu podataka
PostgreSQL baze i Mosquitto brokera.

## 11. Testiranje sustava

Jedinični testovi provjeravaju algoritme detekcije
anomalija i dohvat fiksnih pravila.

Rezultat izvršavanja: 12 od 12 uspješnih testova.

Integracijsko testiranje obuhvaća komunikaciju
između Docker servisa, REST API, WebSocket,
korisničko sučelje i trajnost podataka.

## 12. Ograničenja sustava

- Koriste se isključivo sintetički senzorski podaci.
- Pravila nisu prilagođena stvarnim industrijskim uređajima.
- Detekcija se temelji na unaprijed definiranim pragovima.
- Pojedino očitanje može aktivirati više pravila.
- Moguća su lažno pozitivna upozorenja.
- Nije implementirana autentifikacija korisnika.
- Nije implementirana sigurna TLS komunikacija.
- Nije implementirana trajna pohrana neisporučene telemetrije.
- Sustav je namijenjen lokalnom demonstracijskom radu.
