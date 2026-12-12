# Portafolio operativo

Caso de muestra y sitio portafolio para servicios de desarrollo de herramientas de gestión a medida.

- **`caso_muestra/`**: utilidad en Python que procesa un lote diario de movimientos de stock y calcula la reposición mínima. Los datos son simulados.
- **`web/`**: sitio estático (HTML, CSS y JS vanilla) que presenta los servicios y los dos casos.

## Estructura

```
portafolio_operativo/
├── README.md
├── CLAUDE.md
├── caso_muestra/
│   ├── procesar_lote.py          # script principal (solo librería estándar)
│   ├── test_procesar_lote.py     # pruebas con unittest
│   ├── datos_entrada/
│   │   ├── catalogo_stock.csv
│   │   └── movimientos_dia.csv
│   └── salida/                   # se genera al ejecutar
│       ├── resumen_stock.csv
│       └── reporte_operativo.md
└── web/
    ├── index.html
    ├── styles.css
    └── script.js
```

## Requisitos

- Windows 11 y Python 3.11 o superior. Verificar con `python --version`.
- Sin paquetes externos ni conexión a internet.

## Comandos

Ejecutar desde `C:\Proyectos_Eliseo\portafolio_operativo\`.

Procesar el lote de ejemplo (genera los archivos en `caso_muestra\salida\`):

```
python caso_muestra\procesar_lote.py
```

Correr las pruebas:

```
python caso_muestra\test_procesar_lote.py
```

Alternativa, parado en `caso_muestra\`:

```
python -m unittest -v
```

Si `resumen_stock.csv` está abierto en Excel, cerralo antes de volver a ejecutar el script.

## Abrir la web

Doble clic en `web\index.html`. Funciona sin servidor, por `file://`.

El sitio está en español e inglés dentro del mismo `index.html`. El idioma se elige en este orden: `?lang=es` o `?lang=en` en la dirección, la preferencia guardada con el botón `ES / EN` y, si no hay ninguna, el idioma del navegador (español si empieza con `es`; cualquier otro, inglés). Sin JavaScript se ve siempre en español, con los dos casos juntos.

Para cambiar un texto, editá el HTML (español) y, si el elemento lleva `data-i18n="clave"`, su traducción en el objeto `EN` de `script.js`.

No quedan marcadores `[COMPLETAR]` pendientes.

## Registro de tiempos reales

Fecha: 12/12/2026. Minutos estimados a partir de las marcas de fecha de los archivos en disco, descontando 60 minutos de comida.

| Etapa | Qué incluye | Marcas en disco | Minutos reales | Observaciones |
|---|---|---|---|---|
| 0 | Definición de negocio, datos y ficha de requerimientos | Inicio ~14:35; carpetas 14:47:08; `Pedido del cliente.txt` 14:50:41 | ~16 | Aproximado: el inicio es estimado y el cierre se tomó en la última marca (14:50). |
| 1 | `procesar_lote.py` y CSV de ejemplo | Archivos 15:53:57–15:54:08; salida generada 16:05:10 | ~14 | Aproximado: bloque 14:51–16:05 (74 min) menos 60 min de comida. El límite con la Etapa 0 no tiene marca en disco. |
| 2 | `test_procesar_lote.py` | 16:33:10 | ~29 | Aproximado: contado desde 16:05 (cierre de la Etapa 1). |
| 3 | `web/` (`index.html`, `styles.css`, `script.js`) | Creados 17:03:40–17:03:45; última edición 17:49:46 | ~75 | Aproximado: contado desde 16:33. Los archivos recién aparecen en disco a las 17:03, así que incluye el trabajo previo a crearlos. |
| 4 | `README.md` y `CLAUDE.md` | 17:56:19–17:56:21; cierre ~18:03 | ~13 | Aproximado: contado desde 17:49:46; el cierre es estimado. |
| 5 | Versión en inglés (selector `ES / EN`) | ~18:03; cierre ~19:35  | ~38 | Aproximado: contado desde 18:00:00 el cierre es estimado. |
| **Total (Etapas 0 a 5)** | | | **~184** (~3 h 3 min netos) | La suma de las etapas da 185; la diferencia es redondeo de marcas aproximadas. Por reloj: 14:35–19:35 menos 60 min de comida = 185. |
