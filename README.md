# 🚕 NYC Yellow Taxi — ETL Data Pipeline

![ETL Pipeline Architecture](docs/etl_pipeline_diagram.png)

---

## 📋 Tabla de Contenidos

1. [Objetivo del Proyecto](#-objetivo-del-proyecto)
2. [Arquitectura](#-arquitectura)
3. [Servicios Docker](#-servicios-docker)
4. [Pasos para Levantar el Entorno](#-pasos-para-levantar-el-entorno)
5. [Cómo Ejecutar los Pipelines](#-cómo-ejecutar-los-pipelines)
6. [Cómo Acceder a pgAdmin](#-cómo-acceder-a-pgadmin)
7. [Cómo Validar Resultados en PostgreSQL](#-cómo-validar-resultados-en-postgresql)
8. [Schemas, Tablas y Relaciones](#-schemas-tablas-y-relaciones)
9. [Orquestador Principal](#-orquestador-principal)
10. [Decisiones de Diseño](#-decisiones-de-diseño)

---

## 🎯 Objetivo del Proyecto

Construir un pipeline ETL completo que:

- **Extrae** datos de viajes de taxis amarillos de NYC desde la API pública de la TLC (Taxi & Limousine Commission).
- **Transforma** los datos crudos: filtra filas inválidas, calcula la duración del viaje y selecciona columnas relevantes.
- **Carga** los datos limpios en un data warehouse PostgreSQL con un modelo dimensional (tablas de hechos + tablas de dimensión + foreign keys).

Todo orquestado de forma **secuencial y centralizada** con **Mage AI**.

---

## 🏗 Arquitectura

El proyecto corre enteramente en contenedores Docker y se compone de:

```
┌─────────────────────────────────────────────────────────┐
│                    docker-compose.yaml                   │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐ │
│  │ data-warehouse│  │ warehouse-ui │  │  orquestador  │ │
│  │  (PostgreSQL) │  │  (pgAdmin4)  │  │  (Mage AI)    │ │
│  │  Puerto: 5432 │  │  Puerto: 80  │  │  Puerto: 6789 │ │
│  └──────────────┘  └──────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Estructura de Carpetas

```
pset-2/
├── docker-compose.yaml
├── .env.example
├── README.md
├── docs/
│   ├── generate_etl_diagram.py
│   └── etl_pipeline_diagram.png
└── mage-volume/
    └── orquestador/
        ├── io_config.yaml
        ├── data_loaders/
        │   ├── load_api_data.py          # Pipeline 1: Extract desde API
        │   └── load_raw_data.py          # Pipeline 2: Extract desde raw
        ├── transformers/
        │   └── clean_data.py             # Pipeline 2: Transform
        ├── data_exporters/
        │   ├── save_raw_data.py          # Pipeline 1: Load a schema raw
        │   └── load_data_in_ps.py        # Pipeline 2: Load a schema clean
        ├── pipelines/
        │   ├── cargar_datos_crudos/      # Pipeline 1
        │   ├── limpiar_datos/            # Pipeline 2
        │   └── main_taxi_pipeline/     # Orquestador
        └── utils/
            └── taxi_zone_lookup.py       # Datos de zonas NYC (265 registros)
```

---

## 🐳 Servicios Docker

| Servicio | Imagen | Puerto | Descripción |
|---|---|---|---|
| `data-warehouse` | `postgres:17` | `5432` | Base de datos PostgreSQL que actúa como data warehouse. Almacena los schemas `raw` y `clean`. |
| `warehouse-ui` | `dpage/pgadmin4` | `80` | Interfaz web para administrar y consultar PostgreSQL. |
| `orquestador` | `mageai/mageai` | `6789` | Motor de orquestación Mage AI que ejecuta los pipelines ETL. |

---

## 🚀 Pasos para Levantar el Entorno

### 1. Prerrequisitos

- Docker y Docker Compose instalados.
- Clonar el repositorio.

`git clone https://github.com/lbarreno2020-debug/pset-2.git`

### 2. Configurar variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_DB=
POSTGRES_PORT=
PGADMIN_DEFAULT_EMAIL=
PGADMIN_DEFAULT_PASSWORD=
```

### 3. Levantar los contenedores

```bash
docker compose up -d
```

Crear manualmente los **mage secrets** en la UI de mage:

```bash
  pg_db
  pg_user
  pg_password
  pg_host
  pg_port
```
Por supuesto tienen que coincidir con los valores del `.env`.

### 4. Verificar que todo esté corriendo

```bash
docker compose ps
```

Deberías ver los 3 servicios en estado `running` / `healthy`.

---

## ▶️ Cómo Ejecutar los Pipelines

### Desde la UI de Mage AI

1. Abrir el navegador en **http://localhost:6789**.
2. Navegar a **Pipelines**.
3. Seleccionar **`main_taxi_pipeline`**.
4. Hacer clic en **Run@once*.

### Qué sucede al ejecutar

El orquestador ejecuta **secuencialmente** para cada combinación `year`/`month`:

1. **`cargar_datos_crudos`** — Descarga datos de la API y los guarda en la tabla `raw.ny_taxi_trips`.
2. **`limpiar_datos`** — Lee de `raw.ny_taxi_trips`, transforma y guarda en `clean.facts_ny_taxi_trips` con tablas de dimensión y foreign keys.

El resultado devuelto por el orquestador es un DataFrame con el estado de cada ejecución:

| month | year | status |
|-------|------|--------|
| 1 | 2025 | success |

> **Nota:** Actualmente está configurado para `2025-01` pero se puede cambiar el rango modificando los `range()` en el código del pipeline main_taxi_pipeline.

---

## 🔑 Cómo Acceder a pgAdmin

1. Abrir el navegador en **http://localhost:80**.
2. Iniciar sesión con las credenciales del `.env` (`PGADMIN_DEFAULT_EMAIL` y `PGADMIN_DEFAULT_PASSWORD`).
3. Agregar un nuevo servidor con los datos (chequea `.env` file):
   - **Host:** `data-warehouse`
   - **Port:** ` `
   - **Username:** ` `
   - **Password:** ` `
   - **Database:** ` `

---

## ✅ Cómo Validar Resultados en PostgreSQL

Puedes ejecutar estas consultas desde pgAdmin o desde la terminal:

### Verificar schema raw

```sql
SELECT COUNT(*) FROM raw.ny_taxi_trips;
```

### Verificar schema clean (tabla de hechos)

```sql
SELECT COUNT(*) FROM clean.facts_ny_taxi_trips;

SELECT * FROM clean.facts_ny_taxi_trips LIMIT 10;
```

### Verificar tablas de dimensión

```sql
SELECT * FROM clean.dim_vendor;
SELECT * FROM clean.dim_payment_type;
SELECT COUNT(*) FROM clean.dim_location;  -- 265 zonas
SELECT * FROM clean.dim_location LIMIT 10;

```

### Verificar foreign keys

```sql
\d clean.facts_ny_taxi_trips
```

Deberías ver las constraints:

```
fk_vendor_id      → clean.dim_vendor(vendor_id)
fk_payment_type   → clean.dim_payment_type(payment_type)
fk_pu_location_id → clean.dim_location(location_id)
fk_do_location_id → clean.dim_location(location_id)
```

### Consulta de ejemplo con JOINs

```sql
SELECT
    f.ride_duration,
    f.total_amount,
    f.tip_amount,
    v.vendor_name,
    p.description AS payment_method,
    pu.zone AS pickup_zone,
    pu.borough AS pickup_borough,
    dl.zone AS dropoff_zone
FROM clean.facts_ny_taxi_trips f
JOIN clean.dim_vendor v ON f.vendor_id = v.vendor_id
JOIN clean.dim_payment_type p ON f.payment_type = p.payment_type
JOIN clean.dim_location pu ON f.pu_location_id = pu.location_id
JOIN clean.dim_location dl ON f.do_location_id = dl.location_id
LIMIT 10;
```

---

## 📊 Schemas, Tablas y Relaciones

### Schema `raw`

| Tabla | Descripción |
|---|---|
| `ny_taxi_trips` | Datos crudos descargados directamente de la API de la NYC TLC sin ninguna transformación. |

### Schema `clean`

#### Tabla de hechos

| Tabla | Descripción |
|---|---|
| `facts_ny_taxi_trips` | Viajes de taxi limpios con columnas seleccionadas y `ride_duration` calculada. |

**Columnas de `facts_ny_taxi_trips`:**

| Columna | Tipo | Descripción |
|---|---|---|
| `passenger_count` | INTEGER | Número de pasajeros |
| `trip_distance` | FLOAT | Distancia del viaje |
| `total_amount` | FLOAT | Monto total cobrado |
| `fare_amount` | FLOAT | Tarifa base |
| `tip_amount` | FLOAT | Propina |
| `tolls_amount` | FLOAT | Peajes |
| `ride_duration` | TIMEDELTA | `tpep_dropoff_datetime - tpep_pickup_datetime` |
| `vendor_id` | INTEGER | FK → `dim_vendor` |
| `pu_location_id` | INTEGER | FK → `dim_location` (pickup) |
| `do_location_id` | INTEGER | FK → `dim_location` (dropoff) |
| `payment_type` | INTEGER | FK → `dim_payment_type` |

#### Tablas de dimensión

| Tabla | Registros | Descripción |
|---|---|---|
| `dim_vendor` | 2 | Creative Mobile Technologies, VeriFone Inc. |
| `dim_payment_type` | 6 | Credit card, Cash, No charge, Dispute, Unknown, Voided trip |
| `dim_location` | 265 | Zonas de taxi de NYC con `borough`, `zone`, `service_zone` |

#### Diagrama de relaciones

```
dim_vendor ──────────┐
                     │
dim_payment_type ────┼──── facts_ny_taxi_trips
                     │
dim_location ────────┤ (pu_location_id)
                     │
dim_location ────────┘ (do_location_id)
```

---

## 🧠 Decisiones de Diseño

### ¿Por qué un pipeline orquestador?

Se decidió tener un **pipeline orquestador centralizado** (`main_taxi_pipeline`) que ejecuta los dos pipelines (`cargar_datos_crudos` y `limpiar_datos`) de forma secuencial. Las ventajas frente a otras alternativas:

| Alternativa | Problema |
|---|---|
| **Triggers manuales** (ejecutar cada pipeline "al ojo") | Propenso a errores humanos. No se garantiza que el pipeline 1 termine antes de que empiece el 2. |
| **Trigger con polling** (chequear constantemente si el pipeline 1 terminó) | Añade complejidad innecesaria, consume recursos haciendo polling continuo y es difícil de debuguear. |
| **Orquestador centralizado** ✅ | Ejecución determinista, secuencial y con manejo de errores centralizado. Si el pipeline 1 falla, el pipeline 2 no se ejecuta. Un solo punto de control. |

### ¿Por qué Mage Secrets?

Se usan **Mage secrets** para las credenciales de PostgreSQL, lo que permite:

- Credenciales no hardcodeadas en codigo → mas seguro y flexible.
- Referenciadas con `{{ mage_secret_var('POSTGRES_PASSWORD') }}` despues de crearlas en mage.
- Valores originan del `.env` → `docker-compose.yaml` → `mage secrets`.

### ¿Por qué idempotencia?

Antes de insertar datos en `clean.facts_ny_taxi_trips`, se **eliminan los registros existentes** para el mismo `year`/`month`. Esto permite re-ejecutar el pipeline sin duplicar datos.
Idem para la tabla `raw.ny_taxi_trips`.

### ¿Por qué tablas de dimensión con Foreign Keys?

- Normalización: evitar repetir textos como "Credit card" o "Jamaica Bay" en millones de filas.
- Integridad referencial: PostgreSQL garantiza que no se inserten `vendor_id` o `location_id` inexistentes.
- `dim_location` se carga automáticamente con las 265 zonas oficiales de la NYC TLC desde `utils/taxi_zone_lookup.py`.

---

## 📄 Licencia

Proyecto con fines educativos.
