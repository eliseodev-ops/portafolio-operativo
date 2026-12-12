"""Procesa un lote diario de movimientos de stock.

Lee catalogo_stock.csv y movimientos_dia.csv desde datos_entrada/, aplica los
movimientos al stock inicial y genera en salida/:
  - resumen_stock.csv      (punto decimal)
  - reporte_operativo.md   (formato es-AR: $6.175,00)

Uso (desde cualquier carpeta):
    python caso_muestra/procesar_lote.py

Solo usa la libreria estandar (Python 3.11+). Los calculos usan Decimal para
evitar errores de redondeo de float.
"""

from __future__ import annotations

import csv
import io
import sys
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

# --------------------------------------------------------------------------
# Configuracion
# --------------------------------------------------------------------------

CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_ENTRADA = CARPETA_BASE / "datos_entrada"
CARPETA_SALIDA = CARPETA_BASE / "salida"

ARCHIVO_CATALOGO = "catalogo_stock.csv"
ARCHIVO_MOVIMIENTOS = "movimientos_dia.csv"
ARCHIVO_RESUMEN = "resumen_stock.csv"
ARCHIVO_REPORTE = "reporte_operativo.md"

COLUMNAS_CATALOGO = (
    "sku", "producto", "unidad", "stock_actual", "stock_minimo", "costo_unitario",
)
# "observacion" es opcional: no interviene en ningun calculo.
COLUMNAS_MOVIMIENTOS = ("fecha", "tipo", "sku", "cantidad")

SIGNO_POR_TIPO = {"COMPRA": 1, "VENTA": -1, "MERMA": -1}

CERO = Decimal("0")
CENTAVOS = Decimal("0.01")
MILESIMAS = Decimal("0.001")

_INTERCAMBIO_ES_AR = str.maketrans({",": ".", ".": ","})


# --------------------------------------------------------------------------
# Modelos
# --------------------------------------------------------------------------

class ErrorEntrada(Exception):
    """Problema que impide procesar el lote (archivo o columnas faltantes)."""


@dataclass
class Producto:
    sku: str
    producto: str
    unidad: str
    stock_inicial: Decimal
    stock_minimo: Decimal
    costo_unitario: Decimal
    variacion_neta: Decimal = CERO


@dataclass
class Movimiento:
    fecha: str
    tipo: str
    sku: str
    cantidad: Decimal


@dataclass
class ResultadoMovimientos:
    leidos: int = 0
    aplicados: int = 0
    fechas: list[str] = field(default_factory=list)

    @property
    def descartados(self) -> int:
        return self.leidos - self.aplicados


@dataclass
class FilaResumen:
    sku: str
    producto: str
    unidad: str
    stock_inicial: Decimal
    variacion_neta: Decimal
    stock_final: Decimal
    stock_minimo: Decimal
    estado: str
    faltante: Decimal
    costo_reposicion: Decimal


# --------------------------------------------------------------------------
# Formato de numeros
# --------------------------------------------------------------------------

def redondear(valor: Decimal, paso: Decimal) -> Decimal:
    return valor.quantize(paso, rounding=ROUND_HALF_UP)


def texto_cantidad(valor: Decimal) -> str:
    """Cantidad con punto decimal, de 1 a 3 decimales (25 -> '25.0')."""
    q = redondear(valor, MILESIMAS)
    if q == 0:
        return "0.0"
    texto = format(q, "f").rstrip("0")
    return texto + "0" if texto.endswith(".") else texto


def texto_costo(valor: Decimal) -> str:
    """Importe con punto decimal y 2 decimales (1425 -> '1425.00')."""
    q = redondear(valor, CENTAVOS)
    return "0.00" if q == 0 else format(q, "f")


def cantidad_es_ar(valor: Decimal) -> str:
    """Cantidad en formato es-AR: 1.234,5"""
    q = redondear(valor, MILESIMAS)
    if q == 0:
        return "0,0"
    texto = format(q, ",f").rstrip("0")
    if texto.endswith("."):
        texto += "0"
    return texto.translate(_INTERCAMBIO_ES_AR)


def moneda_es_ar(valor: Decimal) -> str:
    """Importe en formato es-AR: $6.175,00"""
    q = redondear(valor, CENTAVOS)
    return "$" + format(q, ",.2f").translate(_INTERCAMBIO_ES_AR)


def parsear_numero(texto: str) -> Decimal | None:
    """Convierte texto a Decimal o devuelve None si no es un numero valido.

    Acepta '12,5', '950,00', '12.5', '1.234,56' y '1,234.56'. Si hay ambos
    simbolos, el ultimo es el decimal. Una coma sola se toma como decimal.
    """
    limpio = texto.replace("\u00a0", "").replace(" ", "").strip()
    if not limpio:
        return None
    if "," in limpio and "." in limpio:
        if limpio.rfind(",") > limpio.rfind("."):
            limpio = limpio.replace(".", "").replace(",", ".")
        else:
            limpio = limpio.replace(",", "")
    elif "," in limpio:
        limpio = limpio.replace(",", ".")
    elif limpio.count(".") > 1:
        limpio = limpio.replace(".", "")

    cuerpo = limpio[1:] if limpio[0] in "+-" else limpio
    if not cuerpo.replace(".", "", 1).isdigit():
        return None
    try:
        return Decimal(limpio)
    except InvalidOperation:
        return None


# --------------------------------------------------------------------------
# Lectura
# --------------------------------------------------------------------------

def leer_texto(ruta: Path) -> str:
    """Lee el archivo como UTF-8 (con o sin BOM); si falla, como cp1252."""
    if not ruta.is_file():
        raise ErrorEntrada(f"No se encontró el archivo de entrada: {ruta}")
    crudo = ruta.read_bytes()
    try:
        return crudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return crudo.decode("cp1252", errors="replace")


def leer_csv(ruta: Path, columnas_obligatorias: tuple[str, ...]) -> list[tuple[int, dict[str, str]]]:
    """Devuelve [(numero_de_linea, {columna: valor})] ignorando filas vacias.

    Detecta si el separador es ',' o ';' mirando el encabezado. Los nombres de
    columna se normalizan (strip + minusculas) y los valores se recortan.
    """
    texto = leer_texto(ruta)
    primera = next((linea for linea in texto.splitlines() if linea.strip()), "")
    separador = ";" if primera.count(";") > primera.count(",") else ","

    lector = csv.reader(io.StringIO(texto), delimiter=separador)
    encabezado: list[str] | None = None
    filas: list[tuple[int, dict[str, str]]] = []

    for fila in lector:
        if not any(celda.strip() for celda in fila):
            continue
        if encabezado is None:
            encabezado = [celda.strip().lower() for celda in fila]
            faltan = [c for c in columnas_obligatorias if c not in encabezado]
            if faltan:
                raise ErrorEntrada(
                    f"{ruta.name}: faltan las columnas {', '.join(faltan)}."
                )
            continue
        registro = {
            nombre: (fila[i].strip() if i < len(fila) else "")
            for i, nombre in enumerate(encabezado)
        }
        filas.append((lector.line_num, registro))

    if encabezado is None:
        raise ErrorEntrada(f"{ruta.name} está vacío.")
    return filas


# --------------------------------------------------------------------------
# Logica de negocio
# --------------------------------------------------------------------------

def cargar_catalogo(
    filas: list[tuple[int, dict[str, str]]], advertencias: list[str]
) -> dict[str, Producto]:
    """Arma {sku: Producto}. Las filas invalidas se descartan con advertencia."""
    catalogo: dict[str, Producto] = {}
    for nro, r in filas:
        sku = r["sku"].upper()
        if not sku:
            advertencias.append(f"{ARCHIVO_CATALOGO}, fila {nro}: falta el SKU. Fila descartada.")
            continue
        if sku in catalogo:
            advertencias.append(
                f"{ARCHIVO_CATALOGO}, fila {nro}: SKU '{sku}' duplicado. "
                "Se conserva la primera aparición."
            )
            continue
        numeros = {
            campo: parsear_numero(r[campo])
            for campo in ("stock_actual", "stock_minimo", "costo_unitario")
        }
        invalidos = [campo for campo, valor in numeros.items() if valor is None]
        if invalidos:
            advertencias.append(
                f"{ARCHIVO_CATALOGO}, fila {nro}: valor vacío o no numérico en "
                f"{', '.join(invalidos)} (SKU '{sku}'). Fila descartada."
            )
            continue
        catalogo[sku] = Producto(
            sku=sku,
            producto=r["producto"],
            unidad=r["unidad"],
            stock_inicial=numeros["stock_actual"],
            stock_minimo=numeros["stock_minimo"],
            costo_unitario=numeros["costo_unitario"],
        )
    return catalogo


def interpretar_movimiento(
    registro: dict[str, str], catalogo: dict[str, Producto]
) -> tuple[Movimiento | None, str | None]:
    """Valida una fila de movimientos. Devuelve (movimiento, None) o (None, motivo)."""
    tipo = registro["tipo"].upper()
    if tipo not in SIGNO_POR_TIPO:
        return None, f"tipo de movimiento desconocido ('{registro['tipo']}')"
    sku = registro["sku"].upper()
    if not sku:
        return None, "falta el SKU"
    if sku not in catalogo:
        return None, f"el SKU '{sku}' no existe en el catálogo"
    cantidad = parsear_numero(registro["cantidad"])
    if cantidad is None:
        return None, f"cantidad vacía o no numérica ('{registro['cantidad']}')"
    if cantidad <= 0:
        return None, f"la cantidad debe ser mayor que cero ('{registro['cantidad']}')"
    return Movimiento(registro["fecha"], tipo, sku, cantidad), None


def aplicar_movimientos(
    catalogo: dict[str, Producto],
    filas: list[tuple[int, dict[str, str]]],
    advertencias: list[str],
) -> ResultadoMovimientos:
    """Acumula la variacion neta en cada producto: COMPRA suma, VENTA/MERMA restan."""
    resultado = ResultadoMovimientos()
    fechas: set[str] = set()

    for nro, registro in filas:
        resultado.leidos += 1
        movimiento, motivo = interpretar_movimiento(registro, catalogo)
        if movimiento is None:
            advertencias.append(
                f"{ARCHIVO_MOVIMIENTOS}, fila {nro}: {motivo}. Movimiento descartado."
            )
            continue
        catalogo[movimiento.sku].variacion_neta += (
            SIGNO_POR_TIPO[movimiento.tipo] * movimiento.cantidad
        )
        resultado.aplicados += 1
        if movimiento.fecha:
            fechas.add(movimiento.fecha)
        else:
            advertencias.append(
                f"{ARCHIVO_MOVIMIENTOS}, fila {nro}: movimiento sin fecha (se aplicó igual)."
            )

    resultado.fechas = sorted(fechas)
    if len(fechas) > 1:
        advertencias.append(
            "Los movimientos aplicados corresponden a varias fechas: "
            + ", ".join(resultado.fechas) + "."
        )
    return resultado


def calcular_resumen(
    catalogo: dict[str, Producto], advertencias: list[str]
) -> list[FilaResumen]:
    """Calcula stock final, estado y costo de reposicion hasta el stock minimo."""
    filas: list[FilaResumen] = []
    for p in catalogo.values():
        stock_final = p.stock_inicial + p.variacion_neta
        faltante = max(CERO, p.stock_minimo - stock_final)
        reponer = stock_final < p.stock_minimo or stock_final < 0
        if stock_final < 0:
            advertencias.append(
                f"{p.sku} ({p.producto}): stock final negativo "
                f"({texto_cantidad(stock_final)} {p.unidad}). Revisar los movimientos."
            )
        filas.append(
            FilaResumen(
                sku=p.sku,
                producto=p.producto,
                unidad=p.unidad,
                stock_inicial=p.stock_inicial,
                variacion_neta=p.variacion_neta,
                stock_final=stock_final,
                stock_minimo=p.stock_minimo,
                estado="REPONER" if reponer else "OK",
                faltante=faltante,
                costo_reposicion=redondear(faltante * p.costo_unitario, CENTAVOS),
            )
        )
    return filas


# --------------------------------------------------------------------------
# Salidas
# --------------------------------------------------------------------------

def escribir_resumen_csv(ruta: Path, filas: list[FilaResumen]) -> None:
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow([
            "sku", "producto", "stock_inicial", "variacion_neta", "stock_final",
            "stock_minimo", "estado", "costo_reposicion_sugerida",
        ])
        for f in filas:
            escritor.writerow([
                f.sku,
                f.producto,
                texto_cantidad(f.stock_inicial),
                texto_cantidad(f.variacion_neta),
                texto_cantidad(f.stock_final),
                texto_cantidad(f.stock_minimo),
                f.estado,
                texto_costo(f.costo_reposicion),
            ])


def _celda_md(texto: str) -> str:
    return texto.replace("|", "\\|")


def escribir_reporte_md(
    ruta: Path,
    filas: list[FilaResumen],
    resultado: ResultadoMovimientos,
    advertencias: list[str],
) -> None:
    a_reponer = [f for f in filas if f.estado == "REPONER"]
    total = sum((f.costo_reposicion for f in a_reponer), CERO)
    fechas = ", ".join(resultado.fechas) if resultado.fechas else "sin fecha"

    lineas = [
        "# Reporte operativo de stock",
        "",
        "## Resumen del día",
        "",
        f"- **Fecha de los movimientos:** {fechas}",
        f"- **Movimientos leídos:** {resultado.leidos}",
        f"- **Movimientos aplicados:** {resultado.aplicados}",
        f"- **Movimientos descartados:** {resultado.descartados}",
        f"- **Productos en catálogo:** {len(filas)}",
        f"- **Productos a reponer:** {len(a_reponer)}",
        f"- **Costo total estimado de reposición:** {moneda_es_ar(total)}",
        "",
        "## Ítems a reponer",
        "",
    ]

    if a_reponer:
        lineas += [
            "| SKU | Producto | Stock final | Stock mínimo | Faltante | Costo sugerido |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for f in a_reponer:
            lineas.append(
                f"| {_celda_md(f.sku)} | {_celda_md(f.producto)} "
                f"| {cantidad_es_ar(f.stock_final)} {_celda_md(f.unidad)} "
                f"| {cantidad_es_ar(f.stock_minimo)} {_celda_md(f.unidad)} "
                f"| {cantidad_es_ar(f.faltante)} {_celda_md(f.unidad)} "
                f"| {moneda_es_ar(f.costo_reposicion)} |"
            )
        lineas += [
            "",
            "_Criterio: la reposición sugerida lleva cada ítem justo hasta su "
            "stock mínimo, sin colchón adicional._",
        ]
    else:
        lineas.append("Ningún ítem por debajo del stock mínimo.")

    lineas += ["", "## Advertencias", ""]
    if advertencias:
        lineas += [f"- {texto}" for texto in advertencias]
    else:
        lineas.append("Sin advertencias.")

    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# Programa principal
# --------------------------------------------------------------------------

def main() -> int:
    advertencias: list[str] = []
    try:
        filas_catalogo = leer_csv(CARPETA_ENTRADA / ARCHIVO_CATALOGO, COLUMNAS_CATALOGO)
        filas_movimientos = leer_csv(CARPETA_ENTRADA / ARCHIVO_MOVIMIENTOS, COLUMNAS_MOVIMIENTOS)
    except ErrorEntrada as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    catalogo = cargar_catalogo(filas_catalogo, advertencias)
    if not catalogo:
        advertencias.append("El catálogo no contiene productos válidos.")
    resultado = aplicar_movimientos(catalogo, filas_movimientos, advertencias)
    resumen = calcular_resumen(catalogo, advertencias)

    try:
        CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
        escribir_resumen_csv(CARPETA_SALIDA / ARCHIVO_RESUMEN, resumen)
        escribir_reporte_md(CARPETA_SALIDA / ARCHIVO_REPORTE, resumen, resultado, advertencias)
    except OSError as error:
        print(
            f"ERROR: no se pudo escribir en {CARPETA_SALIDA} ({error}). "
            "Si el archivo está abierto en Excel u otro programa, cerralo y reintentá.",
            file=sys.stderr,
        )
        return 1

    a_reponer = [f for f in resumen if f.estado == "REPONER"]
    total = sum((f.costo_reposicion for f in a_reponer), CERO)
    print(f"Movimientos: {resultado.leidos} leídos, {resultado.aplicados} aplicados, "
          f"{resultado.descartados} descartados.")
    print(f"Productos a reponer: {len(a_reponer)} de {len(resumen)}. "
          f"Costo estimado: {moneda_es_ar(total)}")
    print(f"Advertencias: {len(advertencias)}")
    for texto in advertencias:
        print(f"  - {texto}")
    print(f"Archivos generados en: {CARPETA_SALIDA}")
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(errors="replace")
    sys.exit(main())
