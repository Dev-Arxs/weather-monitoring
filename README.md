# Sistema de Monitorización Meteorológica con MongoDB

## Integrantes

- Jose Francisco Gómez-Calcerrada Álvarez
- Johann Ismael Ordoñez Echeverría

## Vídeo de demostración

[Enlace al vídeo]

## 1. Caso de uso

El proyecto consiste en el desarrollo de un sistema de almacenamiento
y consulta de datos meteorológicos procedentes de estaciones de
monitorización distribuidas en diferentes ciudades de Ecuador.

Las estaciones registran periódicamente variables ambientales como
temperatura, humedad, precipitación, velocidad del viento, radiación
solar y concentración de partículas PM2.5.

Debido a que las estaciones pueden disponer de diferentes sensores,
MongoDB permite almacenar documentos con estructuras flexibles y
realizar consultas sobre las mediciones registradas.

## 2. Preguntas del caso de uso

1. ¿Cuáles son las últimas mediciones registradas por una estación
   meteorológica determinada?
2. ¿Cuál es la temperatura media, máxima y mínima registrada por
   ciudad durante un periodo determinado?
3. ¿Qué variables ambientales registra cada estación de monitorización?
4. ¿Qué ciudades han acumulado mayor cantidad de precipitaciones
   durante un periodo determinado?

## 3. Tecnologías utilizadas

- MongoDB 8.0
- Mongo Express
- Docker y Docker Compose
- Python
- PyMongo
- pandas
- Jupyter Notebook

## 4. Estructura del proyecto

```text
weather-monitoring/
├── docker-compose.yml
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── stations.json
│   └── measurements.json
├── scripts/
│   ├── generate_data.py
│   └── load_data.py
└── notebooks/
    └── demonstration.ipynb
```

## 5. Modelo de datos

La base de datos `weather_monitoring` está compuesta por dos
colecciones relacionadas mediante el identificador de la estación.

| Colección | Descripción |
|---|---|
| stations | Información, ubicación y sensores de las estaciones. |
| measurements | Mediciones ambientales registradas por las estaciones. |

### Datos generados

| Parámetro | Valor |
|---|---|
| Ciudades | Riobamba, Quito, Cuenca, Guayaquil y Ambato |
| Estaciones por ciudad | 2 |
| Total de estaciones | 10 |
| Periodo | Noviembre de 2026 (UTC) |
| Frecuencia | Horaria |
| Mediciones por estación | 720 |
| Total de mediciones | 7200 |
| Semilla aleatoria | 42 |

Los datos son sintéticos y han sido generado, no representan observaciones meteorológicas
reales.

### Índices

| Colección | Campos | Finalidad |
|---|---|---|
| stations | _id | Identificación de estaciones. |
| measurements | station_id, timestamp | Consultas por estación y prevención de duplicados. |
| measurements | timestamp | Consultas y agregaciones temporales. |

## 6. Requisitos previos

- Docker.
- Python 3.10 o superior.
- Git.

## 7. Instalación y ejecución

### 7.1. Desplegar MongoDB

Desde el directorio raíz del proyecto:

```bash
docker compose up -d
```

Verificar el estado de los contenedores:

```bash
docker compose ps
```

### 7.2. Configurar el entorno virtual

```bash
python -m venv .venv
```

Activar el entorno virtual en Windows utilizando Git Bash:

```bash
source .venv/Scripts/activate
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

### 7.3. Generar los datos sintéticos

```bash
python scripts/generate_data.py
```

El script genera los siguientes archivos:

- `data/stations.json`
- `data/measurements.json`

### 7.4. Cargar los datos en MongoDB

```bash
python scripts/load_data.py
```

El script realiza las siguientes operaciones:

1. Establece y verifica la conexión con MongoDB.
2. Crea las colecciones necesarias.
3. Crea los índices.
4. Carga las estaciones meteorológicas.
5. Convierte las fechas al tipo BSON Date y carga las mediciones.
6. Verifica la cantidad de documentos almacenados.

La carga puede ejecutarse varias veces con los mismos datos
sin generar documentos duplicados.

### 7.5. Acceder a Mongo Express

Abrir la siguiente dirección en el navegador:

http://localhost:8081

Credenciales:

- Usuario: `admin`
- Contraseña: `admin123`

### 7.6. Ejecutar el notebook

```bash
jupyter notebook
```

Abrir el archivo:

```text
notebooks/demonstration.ipynb
```

Ejecutar las celdas en orden para realizar las operaciones CRUD
y las consultas correspondientes al caso de uso.

### 7.7. Contenido del notebook

| Apartado | Contenido |
|---|---|
| 1. Conexión | Conexión con PyMongo y comprobación con `ping`. |
| 2. Estructura y carga | Generación y carga de datos, índices y modelo de datos. |
| 3. CRUD | Inserción, consulta, actualización y borrado con la estación de prueba `EST-999`. |
| 4. Consultas | Respuesta a las cuatro preguntas del caso de uso. |
| 5. Funcionalidad propia | Pipeline de agregación y efecto de los índices en las consultas. |

## 8. Conexión a MongoDB

| Parámetro | Valor |
|---|---|
| Host | localhost |
| Puerto | 27017 |
| Usuario | admin |
| Contraseña | admin123 |
| Base de datos | weather_monitoring |
| Base de autenticación | admin |

URI de conexión:

```text
mongodb://admin:admin123@localhost:27017/?authSource=admin
```

Las credenciales se utilizan exclusivamente para el entorno
académico local y no deben utilizarse en producción.

## 9. Detener el entorno

Para detener los contenedores conservando los datos:

```bash
docker compose down
```

Para eliminar los contenedores y los datos almacenados:

```bash
docker compose down -v
```

**Advertencia:** el segundo comando elimina permanentemente
los datos almacenados en el volumen del proyecto.
