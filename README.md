# Proyecto Bimestral · Seguridad de la Información (UTPL)
## Evaluación de la disponibilidad de un servicio HTTP mediante una prueba controlada de DoS

Servicio HTTP de laboratorio + herramientas para ejecutar, medir y documentar una
prueba de **Denegación de Servicio (DoS)** por **agotamiento de conexiones (Slowloris)**,
con evidencia de disponibilidad **antes / durante / después** y recuperación.

**Integrantes:** Iván Patricio González Castro · Roberto Alejandro Bustamante Zapata · Cristian Miguel Jimenez Robles
**Docente:** Ing. Byron Jaramillo

> ⚠️ **Uso exclusivo de laboratorio.** Todas las herramientas se ejecutan contra el
> propio servicio en `127.0.0.1` (o una red privada de laboratorio). La herramienta de
> ataque **rechaza por diseño** cualquier objetivo que no sea loopback o red privada, y
> tiene límites de conexiones y de tiempo. No la uses contra sistemas de terceros.

---

## 1. Estructura

```
repo/
├── app.py                  # Servicio web (Flask): inicio, /salud, módulos SQLi y XSS
├── serve.py                # Lanzador del servicio con Waitress (threads y connection_limit fijos)
├── atack.py                # Script suelto: N peticiones GET concurrentes (etapa inicial; no usado en la prueba)
├── requirements.txt
├── templates/              # Interfaz del servicio
├── dos/                    # Herramientas de la prueba DoS
│   ├── slowloris_lab.py    #   Ataque Slowloris controlado (solo laboratorio)
│   ├── monitor.py          #   Cliente que mide disponibilidad (CSV)
│   ├── escaneo.py          #   Escaneo de puertos (respaldo de nmap)
│   ├── graficar.py         #   Gráficas de disponibilidad a partir del CSV
│   ├── diagrama_red.py     #   Esquema de la red de laboratorio
│   ├── objetivo.py         #   Objetivo por defecto de las herramientas (127.0.0.1:5000)
│   └── demo_automatica.py  #   Ejecuta toda la prueba (antes/durante/después) de una vez
├── pagina/                 # Objetivo visual opcional: página web + servidor monohilo (:8000)
└── evidencias/             # Resultados y figuras generadas (CSV, PNG, escaneo)
```

## 2. Requisitos e instalación

```bash
pip install -r requirements.txt
```

Incluye Flask y Waitress. Para generar las gráficas y figuras se usa `matplotlib`
(se instala con `pip install matplotlib` si no lo tienes).

## 3. Levantar el servicio (objetivo de la prueba)

```bash
python serve.py            # http://127.0.0.1:5000  (Waitress: threads=4, connection_limit=50)
```

Verifica en el navegador: página de inicio, `/salud`, `/sqli?tipo=vulnerable`, `/xss?tipo=vulnerable`.
Para detener el servicio: `Ctrl + C`.

> También puedes usar `python app.py` (servidor de desarrollo de Flask), pero para la
> prueba usa `serve.py`, cuyo comportamiento es **determinista** y explicable.

> **Objetivo visual opcional (la página).** Si quieres mostrar el ataque "a simple vista"
> en el navegador, levanta la página de laboratorio en otra terminal y apunta la prueba a ella:
> ```bash
> python pagina/servidor.py                                   # http://127.0.0.1:8000 (monohilo)
> python dos/slowloris_lab.py --url http://127.0.0.1:8000 --si-acepto
> ```
> Mientras el ataque está activo, la página deja de cargar; al detenerlo, vuelve. El objetivo
> **por defecto** de las herramientas sigue siendo el servicio Flask en `:5000` (ver `dos/objetivo.py`).

## 4. Ejecutar la prueba DoS

### Opción A — Automática (recomendada para la demostración)

En una terminal deja el servicio corriendo (`python serve.py`). En otra:

```bash
python dos/demo_automatica.py --graficar
```

Mide la fase **antes**, lanza el ataque, mide **durante**, lo detiene y mide **después**;
deja `evidencias/medicion.csv`, `evidencias/disponibilidad.png` y `evidencias/disponibilidad_barras.png`.

Para que el propio script levante y apague el servicio (prueba desatendida):

```bash
python dos/demo_automatica.py --iniciar-servidor --graficar
```

### Opción B — Manual (paso a paso, útil para explicar en clase)

```bash
# Terminal 1: servicio
python serve.py

# Terminal 2: monitor (cliente independiente)
python dos/monitor.py --fase antes   --duracion 20
# ...lanza el ataque en la Terminal 3 y repite:
python dos/monitor.py --fase durante --duracion 40
# ...detén el ataque y:
python dos/monitor.py --fase despues --duracion 20

# Terminal 3: ataque
python dos/slowloris_lab.py --conexiones 180 --duracion 60 --si-acepto

# Al final, gráficas:
python dos/graficar.py
```

### Escaneo (Etapa 2)

Con el servicio arriba, desde el equipo atacante:

```bash
nmap -sV -p 1-10000 127.0.0.1          # recomendado (en Kali/lab)
python dos/escaneo.py                   # respaldo en Python puro
```

## 5. Plan de la prueba (resumen para el docente)

| Punto | Detalle |
|---|---|
| Servicio y versión | HTTP (Flask 3.1.3) sobre Waitress, Python 3.13 |
| Esquema de red | Servidor, atacante y cliente en red host-only aislada; en demo, loopback 127.0.0.1 |
| Herramientas | nmap (escaneo); `slowloris_lab.py` (ataque); `monitor.py` (medición) |
| Límites | 180 conexiones máx., duración máx. 60 s |
| Criterio de parada | Límite de tiempo automático, o `Ctrl + C`; parar si afecta algo fuera del alcance |
| Recuperación | Al cerrar las conexiones del ataque, el servidor libera las ranuras y vuelve al 100 % |

## 6. Recuperación

El ataque **no deja daño persistente**: solo mantiene conexiones abiertas. Para recuperar:

1. Detén la herramienta (`Ctrl + C` o espera a su límite de tiempo). Cierra todas las conexiones.
2. El servidor acepta conexiones nuevas de inmediato; `monitor.py` vuelve a marcar `OK`.
3. Si hiciera falta, reinicia el servicio (`Ctrl + C` y `python serve.py`).

## 7. Resultado obtenido (datos reales de la prueba)

| Fase | Peticiones OK | Disponibilidad | Latencia media |
|---|---|---|---|
| Antes | 24 / 24 | **100 %** | 15,0 ms |
| Durante | 0 / 6 | **0 %** | — (timeout 4 s) |
| Después | 30 / 30 | **100 %** | 13,9 ms |

## 8. Entregables

- **Evidencias:** carpeta `evidencias/` (medición en CSV, gráficas de disponibilidad y escaneo).
- **Informe y diapositivas:** los documentos finales (`.docx` y `.pptx`) en formato UTPL se
  mantienen **fuera de este repositorio de código**, en la carpeta del proyecto; aquí solo
  queda el código del laboratorio.

> En el informe, las figuras del escaneo (nmap) y del ataque en ejecución deben sustituirse
> por las capturas en vivo del grupo tomadas durante la demostración.

---

### Nota sobre los módulos SQLi y XSS

La aplicación incluye además dos módulos didácticos de validación de entradas (OWASP)
que sirven como contenido realista del servicio. No son el objeto del proyecto (que es la
disponibilidad), pero quedan disponibles en `/sqli` y `/xss` por si se desean mostrar.
