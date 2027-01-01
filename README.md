# Analizador de Colonos — RimWorld Multiplayer

Conjunto de herramientas en Python (sin dependencias externas) y visor web autónomo en español para extraer, explorar y comparar los colonos (`Pawn`) de una facción desde una partida descomprimida del mod **Multiplayer** de RimWorld (`world/` y `maps/`).

---

## Estructura de la carpeta

```text
Pruebas analizes con ia/
├── info                      # Metadatos del replay/partida (versión, mods, facción jugador)
├── world/
│   ├── 000_save              # XML principal del mundo (facciones, ideologías, asentamientos, worldPawns)
│   └── 000_cmds              # Datos binarios de comandos (ignorado por el script)
├── maps/
│   ├── 000_0_save            # XML del Mapa 0
│   ├── 000_1_save            # XML del Mapa 1
│   ├── 000_23_save           # XML del Mapa 23
│   └── *_cmds                # Datos binarios de comandos (ignorados)
├── parse_elamigos_pawns.py   # Script principal que limpia y parsea el XML
├── colonos_elamigos.json     # Datos extraídos en formato JSON
├── build_web.py              # Generador del visor web HTML en español
├── colonos_elamigos.html     # Página web interactiva y autónoma (doble clic para abrir)
└── README.md                 # Esta documentación
```

---

## Requisitos

- **Python 3** (probado con Python 3.15.2; solo usa biblioteca estándar: `argparse`, `csv`, `json`, `re`, `unicodedata`, `xml.etree.ElementTree`, `pathlib`).
- Cualquier navegador moderno para abrir `colonos_elamigos.html` (no requiere servidor ni conexión a internet).

---

## 1. Extraer datos con `parse_elamigos_pawns.py`

### Cómo limpia el XML
Antes de parsear cada archivo `*_save`, el script:
1. Ignora archivos binarios de comandos (`*_cmds`).
2. Elimina bytes de control no válidos en XML 1.0 y recorta cualquier encabezado/cola fuera de la raíz XML (incluyendo los BOM UTF-8 iniciales).
3. Reemplaza por etiquetas vacías cualquier bloque comprimido `*Deflate` / `*Base64` (como `topGridDeflate`, `roofsDeflate`, `depthGridDeflate`, `compressedPlantsDeflate`, `recordsDeflate`, etc.).
4. Detecta de forma genérica y descarta cualquier etiqueta hoja larga (≥ 512 caracteres por defecto) compuesta únicamente por caracteres Base64.

### Qué datos extrae por cada colono (`Pawn`)
- **Identificación y estado:** `id`, nombre completo, apodo, `def`, `kindDef`, archivo origen, ubicación (`Mapa 0`, `Mapa 23` o `world:*`) y si es refugiado temporal de misión (`Refugiado` con `questTags` de tipo `lodgers`).
- **Rol:** título personalizado (`story/title`), líder de facción, roles de ideología (`ideos/precepts`), títulos de realeza (`royalty/titles`) y trasfondos (`childhood` y `adulthood`).
- **Habilidades:** las 12 habilidades con nivel (`0–20`) y pasión (`Minor` → `*`, `Major` → `**`).
- **Armas:** equipo en `equipment/equipment/innerList/li` (`def`, material `stuff`, calidad `quality`, salud `health`).
- **Armadura y vestimenta:** prendas en `apparel/wornApparel/innerList/li` (`def`, `stuff`, `quality`, `health`).
- **Poderes:**
  - Habilidades y psicompoderes (`abilities/abilities/li` y `royalty/abilities/li`).
  - Permisos de realeza (`royalty/permits/li`).
  - `PsychicAmplifier` (con su nivel) y `MechlinkImplant` (Mecanitor).
  - Información de anomalía `creepjoiner` (`form`, `benefit`, `downside`, etc.).
  - Hediffs especiales (`Ghoul`, `Regeneration`).
  - Xenotipo y xenogenes (`genes`).
- **Rasgos:** `story/traits/allTraits/li` con su grado (`degree`) cuando es distinto de `0`.
- **Biónicos, implantes y prótesis:** `Hediff_AddedPart`, `Hediff_Implant`, `Hediff_Mechlink`, `Hediff_Psylink` y `Hediff_Level`, incluyendo nivel e índice de parte corporal (excluye lesiones, partes faltantes, adicciones y enfermedades comunes).

### Ejemplos de uso

```powershell
# Informe en consola para la facción "elamigos" (incluye colonos activos y refugiados)
python parse_elamigos_pawns.py

# Exportar a JSON y CSV excluyendo refugiados temporales
python parse_elamigos_pawns.py --no-refugees --json colonos.json --csv colonos.csv

# Incluir también pawns fuera de mapa (pawnsAlive, pawnsMothballed y pawnsDead en world/)
python parse_elamigos_pawns.py --no-refugees --include-world --json colonos_completo.json

# Incluir animales, mecánicos y dríadas de la facción
python parse_elamigos_pawns.py --include-non-human

# Consultar otra facción por nombre parcial o ID (ej. Los Tornillos / Faction_21)
python parse_elamigos_pawns.py --faction 21 --json los_tornillos.json

# Analizar una partida ubicada en otra carpeta
python parse_elamigos_pawns.py --root "C:\ruta\a\la\partida" --json salida.json
```

### Parámetros disponibles

| Parámetro | Por defecto | Descripción |
| :--- | :--- | :--- |
| `--root` | Carpeta del script | Carpeta raíz que contiene `world/` y `maps/`. |
| `--faction` | `elamigos` | Nombre parcial o ID (`Faction_19` o `19`) de la facción objetivo. |
| `--include-world` | Desactivado | Incluye pawns de `world/` (`pawnsAlive`, `pawnsMothballed`, `pawnsDead`). |
| `--include-refugees` / `--no-refugees` | Activado | Incluye o excluye refugiados temporales de misiones (`.lodgers`). |
| `--include-non-human` | Desactivado | Incluye animales, mecánicos y dríadas además de `Human` y `CreepJoiner`. |
| `--min-b64-len` | `512` | Longitud mínima para descartar bloques de texto estilo Base64. |
| `--json` | Ninguno | Ruta para guardar el resultado en JSON. |
| `--csv` | Ninguno | Ruta para guardar el resultado en CSV. |

---

## 2. Ver los datos en la web (`colonos_elamigos.html` y `build_web.py`)

Para abrir la página, simplemente haz **doble clic** sobre `colonos_elamigos.html`. El archivo ya trae los datos incrustados de `colonos_elamigos.json`.

### Funcionalidades del visor
- **Traducción completa al español:** habilidades, armas, armadura/ropa, materiales, calidades, rasgos, poderes, xenotipo, xenogenes, biónicos y trasfondos.
- **Armas y armadura destacadas:** iconos por tipo de equipo, material, HP, etiqueta de calidad coloreada (*Deficiente*, *Normal*, *Buena*, *Excelente*, *Magistral*, *Legendaria*) y resaltado para armadura de combate (*Servoarmadura*, *Reconocimiento*, *Placas*, *Antifragmentos*, *Casco simple*).
- **Habilidades:** las 12 habilidades con barra de progreso (`0–20`) e iconos de pasión (🔥 Interés · 🔥🔥 Pasión ardiente).
- **Resumen y filtros:**
  - Tarjetas KPI superiores (colonos activos, refugiados, con armadura de combate, con poderes/mecanitor, con biónicos/implantes).
  - Pestañas: *Todos*, *Colonos activos*, *Refugiados* y, si el JSON cargado los incluye, *Fuera de mapa / Fallecidos*.
  - Búsqueda instantánea por nombre, rol, arma, armadura, habilidad, rasgo, poder o biónico.
  - Filtro por mapa y filtros rápidos (*Con biónicos*, *Con poderes*, *Con armadura de combate*, *Sin arma*, *Con rol asignado*).
  - Ordenamiento por mapa/nombre, suma total de habilidades o cualquier habilidad individual.
- **Vistas:** conmutador **Tarjetas / Tabla**, además del modal **Ver ficha completa** (incluye todos los xenogenes y etiquetas de misión).
- **IDs técnicos:** botón para mostrar u ocultar los nombres internos (`def`) de RimWorld junto a cada traducción.
- **Cargar otro JSON:** permite abrir directamente cualquier otro archivo generado por `parse_elamigos_pawns.py` sin regenerar el HTML.

### Regenerar la página HTML

Si vuelves a ejecutar `parse_elamigos_pawns.py` con una partida nueva (por ejemplo, incluyendo `worldPawns` o de otra facción), regenera el HTML con:

```powershell
python build_web.py --input colonos_elamigos.json --output colonos_elamigos.html
```

---

## Flujo completo recomendado

```powershell
# 1. Extraer datos de la facción desde world/ y maps/
python parse_elamigos_pawns.py --faction elamigos --json colonos_elamigos.json

# 2. Construir la página web en español con los datos incrustados
python build_web.py --input colonos_elamigos.json --output colonos_elamigos.html

# 3. Abrir colonos_elamigos.html con doble clic en el navegador
```

---

## Resultado actual verificado

Sobre la partida incluida (`elamigos's faction`, `Faction_19`, `ResearchExpedition`):
- **Limpieza:** 149 etiquetas `*Deflate/*Base64` ignoradas y 12 bytes de encabezado eliminados (4 BOM UTF-8).
- **Colonos activos (15):** 4 en **Mapa 0** (`maps/000_0_save`) y 11 en **Mapa 23** (`maps/000_23_save`), incluyendo `CreepJoiner101572` (*Shiro Draganov*, *Mecanitor*).
- **Refugiados temporales (12):** en **Mapa 0** (`Quest69.lodgers` y `Quest77.lodgers`), separados automáticamente.
- **Fuera de mapa (11 opcionales con `--include-world`):** 1 vivo, 7 en `pawnsMothballed` y 3 fallecidos.
- **Cobertura de traducción:** 100 % de los elementos presentes en `colonos_elamigos.json` traducidos al español.

---

## Notas y solución de problemas

- **Si aparece un objeto, rasgo o poder sin traducir:** ocurre si cargas una partida más reciente o con mods nuevos. El visor mostrará su identificador interno (`def`) sin romperse; puedes añadir su traducción en el diccionario `ES` dentro de `build_web.py` y volver a ejecutarlo.
- **Estructura del JSON (`colonos_elamigos.json`):** contiene `faction`, `cleaning_stats`, `pawn_count` y `pawns[]`, donde cada elemento incluye `id`, `name`, `nick`, `def`, `kindDef`, `status`, `is_refugee`, `source_file`, `location`, `role`, `skills`, `weapons`, `armor`, `powers`, `traits`, `bionics` y `quest_tags`.
- **Archivos grandes / `*_cmds`:** no es necesario borrarlos; `parse_elamigos_pawns.py` únicamente procesa archivos terminados en `_save` dentro de `world/` y `maps/`.
