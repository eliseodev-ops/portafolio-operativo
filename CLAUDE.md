# Reglas del proyecto: portafolio_operativo

## Alcance de lectura (lista cerrada)

- Leer solo los archivos que la ficha de la tarea indique, dentro de `portafolio_operativo/`.
- No explorar carpetas fuera de `portafolio_operativo/`.
- No leer `caso_muestra/salida/` salvo que la ficha lo pida (es una carpeta generada).

## Flujo de trabajo

1. Cada tarea llega con una ficha de requerimientos: objetivo, reglas, entradas y salidas con ejemplos reales, entorno, archivos a leer, criterios de aceptación, fuera de alcance y supuestos no verificados.
2. Antes de escribir código, hacer una auditoría corta: faltantes o contradicciones, supuestos dudosos, arquitectura propuesta y preguntas críticas (solo las que cambian el diseño).
3. Esperar el OK antes de codificar. Si la ficha está limpia, se puede arrancar directo.
4. Trabajar en etapas cortas. No ampliar el alcance ni agregar funciones que la ficha no pida.
5. Al terminar, informar qué se verificó y qué no (por ejemplo, lo que solo se prueba en un navegador real).

## Python

- Python 3.11+ y solo librería estándar.
- Usar `Decimal` (nunca `float`) para cantidades, stock y costos.
- Usar `pathlib` y rutas relativas a la ubicación del script, no rutas fijas como `C:\...`.
- Nombres en `snake_case`, funciones chicas, mensajes y comentarios en español.
- Los datos inválidos se descartan con advertencia y el proceso sigue. Termina con error solo si faltan archivos o columnas obligatorias.
- CSV de salida con punto decimal. Reporte en formato es-AR (`$6.175,00`).
- Pruebas con `unittest` en carpetas temporales: nunca escribir en `salida/`.

## Web

- HTML5, CSS3 y JavaScript vanilla, estático.
- Sin CDN, fuentes externas, frameworks ni build steps.
- Sin `fetch` a archivos locales ni módulos ES: debe abrir por `file://`.
- Archivos y clases CSS en `kebab-case`.
- Mejora progresiva: sin JavaScript se ve todo en español y con todos los casos juntos.
- Un solo `index.html` bilingüe: el español es el texto base del HTML y el inglés vive en `script.js` (`data-i18n` + objeto `EN`). Todo texto traducible nuevo lleva su clave en ambos lados.
- En inglés, las cifras del Caso B son las literales del CSV (punto decimal), con una nota sobre el formato es-AR del reporte. Los datos literales (columnas, SKU, mensajes del script) no se traducen.
- Las tablas hacen scroll horizontal dentro de su contenedor, sin desbordar la página.
- No quedan marcadores pendientes. Si se agrega un dato que falta, marcarlo `[COMPLETAR]` y listarlo antes de publicar.
- El Caso B se rotula siempre como **datos simulados**.

## Datos

- No inventar datos, cifras, clientes, métricas ni testimonios.
- Usar solo lo que dice la ficha o lo verificado con el código. Si falta un dato, preguntar de forma breve.
- Cifras de referencia del Caso B: reposición total `$6.175,00` y una advertencia por el SKU `INS-99`.

## Fuera de alcance (salvo nueva ficha)

Base de datos, backend, login, pagos, conexión por API a Google Sheets y formularios con envío real.
