"""Pruebas de procesar_lote.py (solo unittest, libreria estandar).

Ejecutar desde cualquier carpeta:
    python caso_muestra/test_procesar_lote.py
o, parado en caso_muestra/:
    python -m unittest -v

Las pruebas trabajan en carpetas temporales: nunca escriben en salida/.
El camino feliz usa los CSV reales de datos_entrada/.
"""

from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import procesar_lote as pl  # noqa: E402

CARPETA_ENTRADA_REAL = pl.CARPETA_ENTRADA
ENCABEZADO_CATALOGO = "sku,producto,unidad,stock_actual,stock_minimo,costo_unitario\n"
ENCABEZADO_MOVIMIENTOS = "fecha,tipo,sku,cantidad,observacion\n"


class CasoBase(unittest.TestCase):
    """Carpeta temporal por prueba y helpers para correr el proceso."""

    def setUp(self) -> None:
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.entrada = Path(temporal.name) / "datos_entrada"
        self.salida = Path(temporal.name) / "salida"
        self.entrada.mkdir()

    def escribir(self, nombre: str, texto: str, encoding: str = "utf-8") -> None:
        (self.entrada / nombre).write_text(texto, encoding=encoding, newline="")

    def escribir_lote(self, catalogo: str, movimientos: str, encoding: str = "utf-8") -> None:
        self.escribir(pl.ARCHIVO_CATALOGO, catalogo, encoding)
        self.escribir(pl.ARCHIVO_MOVIMIENTOS, movimientos, encoding)

    def procesar(self):
        """Pipeline completo sin escribir salidas. Devuelve (resumen, resultado, advertencias)."""
        advertencias: list[str] = []
        catalogo = pl.cargar_catalogo(
            pl.leer_csv(self.entrada / pl.ARCHIVO_CATALOGO, pl.COLUMNAS_CATALOGO),
            advertencias,
        )
        resultado = pl.aplicar_movimientos(
            catalogo,
            pl.leer_csv(self.entrada / pl.ARCHIVO_MOVIMIENTOS, pl.COLUMNAS_MOVIMIENTOS),
            advertencias,
        )
        resumen = pl.calcular_resumen(catalogo, advertencias)
        return resumen, resultado, advertencias

    def ejecutar_main(self) -> tuple[int, str, str]:
        """Corre main() apuntando a las carpetas temporales. Devuelve (codigo, stdout, stderr)."""
        salida_estandar, salida_error = io.StringIO(), io.StringIO()
        with mock.patch.object(pl, "CARPETA_ENTRADA", self.entrada), \
                mock.patch.object(pl, "CARPETA_SALIDA", self.salida), \
                contextlib.redirect_stdout(salida_estandar), \
                contextlib.redirect_stderr(salida_error):
            codigo = pl.main()
        return codigo, salida_estandar.getvalue(), salida_error.getvalue()

    def leer_salida(self, nombre: str) -> str:
        return (self.salida / nombre).read_text(encoding="utf-8").replace("\r\n", "\n")


class TestCaminoFeliz(CasoBase):
    def test_resultado_identico_al_esperado(self):
        for nombre in (pl.ARCHIVO_CATALOGO, pl.ARCHIVO_MOVIMIENTOS):
            shutil.copy(CARPETA_ENTRADA_REAL / nombre, self.entrada / nombre)

        codigo, _, stderr = self.ejecutar_main()

        self.assertEqual(codigo, 0, stderr)
        self.assertEqual(
            self.leer_salida(pl.ARCHIVO_RESUMEN),
            "sku,producto,stock_inicial,variacion_neta,stock_final,stock_minimo,estado,costo_reposicion_sugerida\n"
            "INS-01,Harina 000,25.0,-16.5,8.5,10.0,REPONER,1425.00\n"
            "INS-02,Grasa refinada,4.5,-1.0,3.5,5.0,REPONER,3150.00\n"
            "INS-03,Cajas carton x12,40.0,-15.0,25.0,30.0,REPONER,1600.00\n",
        )
        reporte = self.leer_salida(pl.ARCHIVO_REPORTE)
        for fragmento in (
            "**Costo total estimado de reposición:** $6.175,00",
            "**Movimientos leídos:** 4",
            "**Movimientos descartados:** 1",
            "| INS-01 | Harina 000 | 8,5 kg | 10,0 kg | 1,5 kg | $1.425,00 |",
            "| INS-03 | Cajas carton x12 | 25,0 unidad | 30,0 unidad | 5,0 unidad | $1.600,00 |",
            "INS-99",
        ):
            with self.subTest(fragmento=fragmento):
                self.assertIn(fragmento, reporte)


class TestFormatosDeEntrada(CasoBase):
    # Mismo lote en distintos formatos: 25,5 - 12,5 = 13,0 < minimo 15 -> faltan 2,0 x 950 = 1900,00
    VARIANTES = {
        "coma_y_punto_decimal": (
            ENCABEZADO_CATALOGO + "INS-01,Azúcar,kg,25.5,15.0,950.00\n",
            ENCABEZADO_MOVIMIENTOS + "2026-12-12,VENTA,INS-01,12.5,x\n",
            "utf-8",
        ),
        "coma_con_decimales_entre_comillas": (
            ENCABEZADO_CATALOGO + 'INS-01,Azúcar,kg,"25,5","15,0","950,00"\n',
            ENCABEZADO_MOVIMIENTOS + '2026-12-12,VENTA,INS-01,"12,5",x\n',
            "utf-8",
        ),
        "punto_y_coma_con_coma_decimal": (
            "sku;producto;unidad;stock_actual;stock_minimo;costo_unitario\n"
            "INS-01;Azúcar;kg;25,5;15,0;950,00\n",
            "fecha;tipo;sku;cantidad;observacion\n2026-12-12;VENTA;INS-01;12,5;x\n",
            "utf-8",
        ),
        "punto_y_coma_utf8_con_bom": (
            "sku;producto;unidad;stock_actual;stock_minimo;costo_unitario\r\n"
            "INS-01;Azúcar;kg;25,5;15,0;950,00\r\n",
            "fecha;tipo;sku;cantidad;observacion\r\n2026-12-12;VENTA;INS-01;12,5;x\r\n",
            "utf-8-sig",
        ),
        "punto_y_coma_cp1252": (
            "sku;producto;unidad;stock_actual;stock_minimo;costo_unitario\n"
            "INS-01;Azúcar;kg;25,5;15,0;950,00\n",
            "fecha;tipo;sku;cantidad;observacion\n2026-12-12;VENTA;INS-01;12,5;x\n",
            "cp1252",
        ),
    }

    def test_todas_las_variantes_dan_el_mismo_resultado(self):
        for nombre, (catalogo, movimientos, encoding) in self.VARIANTES.items():
            with self.subTest(variante=nombre):
                self.escribir_lote(catalogo, movimientos, encoding)
                resumen, resultado, advertencias = self.procesar()

                self.assertEqual(advertencias, [])
                self.assertEqual(resultado.aplicados, 1)
                self.assertEqual(len(resumen), 1)
                fila = resumen[0]
                self.assertEqual(fila.producto, "Azúcar")
                self.assertEqual(fila.stock_final, Decimal("13.0"))
                self.assertEqual(fila.estado, "REPONER")
                self.assertEqual(fila.costo_reposicion, Decimal("1900.00"))

    def test_parsear_numero(self):
        casos = {
            "12,5": Decimal("12.5"),
            "12.5": Decimal("12.5"),
            "950,00": Decimal("950.00"),
            "1.234,56": Decimal("1234.56"),
            "1,234.56": Decimal("1234.56"),
            "25": Decimal("25"),
            "-3": Decimal("-3"),
            " 7,5 ": Decimal("7.5"),
            "": None,
            "   ": None,
            "abc": None,
            "12,5kg": None,
            "1e5": None,
            "NaN": None,
            "Infinity": None,
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(pl.parsear_numero(texto), esperado)


class TestNormalizacionDeSku(CasoBase):
    def test_sku_en_minusculas_y_con_espacios(self):
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "  ins-01 , Harina 000 ,kg,10,5,100\n",
            ENCABEZADO_MOVIMIENTOS
            + "2026-12-12, venta , ins-01 ,3,\n"
            + "2026-12-12,Venta,Ins-01,1,\n",
        )
        resumen, resultado, advertencias = self.procesar()

        self.assertEqual(advertencias, [])
        self.assertEqual(resultado.aplicados, 2)
        self.assertEqual(len(resumen), 1)
        self.assertEqual(resumen[0].sku, "INS-01")
        self.assertEqual(resumen[0].producto, "Harina 000")
        self.assertEqual(resumen[0].stock_final, Decimal("6"))


class TestCatalogo(CasoBase):
    def test_sku_duplicado_conserva_el_primero_y_advierte(self):
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "INS-01,Primero,kg,10,5,100\nINS-01,Segundo,kg,99,1,1\n",
            ENCABEZADO_MOVIMIENTOS + "2026-12-12,VENTA,INS-01,1,\n",
        )
        resumen, _, advertencias = self.procesar()

        self.assertEqual(len(resumen), 1)
        self.assertEqual(resumen[0].producto, "Primero")
        self.assertEqual(resumen[0].stock_inicial, Decimal("10"))
        self.assertEqual(resumen[0].stock_final, Decimal("9"))
        self.assertEqual(len(advertencias), 1)
        self.assertIn("duplicado", advertencias[0])


class TestMovimientos(CasoBase):
    def test_sku_inexistente_se_descarta_y_el_resto_sigue(self):
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "INS-01,Harina,kg,10,5,100\n",
            ENCABEZADO_MOVIMIENTOS
            + "2026-12-12,VENTA,INS-99,2,no registrado\n"
            + "2026-12-12,VENTA,INS-01,4,\n",
        )
        resumen, resultado, advertencias = self.procesar()

        self.assertEqual((resultado.leidos, resultado.aplicados, resultado.descartados), (2, 1, 1))
        self.assertEqual(resumen[0].stock_final, Decimal("6"))
        self.assertEqual(len(advertencias), 1)
        self.assertIn("INS-99", advertencias[0])

    def test_cantidad_invalida_o_menor_o_igual_a_cero_se_descarta(self):
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "INS-01,Harina,kg,10,5,100\n",
            ENCABEZADO_MOVIMIENTOS
            + "2026-12-12,VENTA,INS-01,abc,\n"
            + "2026-12-12,VENTA,INS-01,,\n"
            + "2026-12-12,VENTA,INS-01,0,\n"
            + "2026-12-12,COMPRA,INS-01,-3,\n"
            + "2026-12-12,VENTA,INS-01,2,\n",
        )
        resumen, resultado, advertencias = self.procesar()

        self.assertEqual((resultado.leidos, resultado.aplicados, resultado.descartados), (5, 1, 4))
        self.assertEqual(resumen[0].stock_final, Decimal("8"))
        self.assertEqual(len(advertencias), 4)
        for texto in advertencias:
            self.assertIn("cantidad", texto)


class TestStockNegativo(CasoBase):
    def test_stock_final_negativo_advierte_y_marca_reponer(self):
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "A-1,Tuerca,unidad,5,0,10\n",
            ENCABEZADO_MOVIMIENTOS + "2026-12-12,VENTA,A-1,8,\n",
        )
        codigo, _, stderr = self.ejecutar_main()

        self.assertEqual(codigo, 0, stderr)
        self.assertEqual(
            self.leer_salida(pl.ARCHIVO_RESUMEN).splitlines()[1],
            "A-1,Tuerca,5.0,-8.0,-3.0,0.0,REPONER,30.00",
        )
        reporte = self.leer_salida(pl.ARCHIVO_REPORTE)
        self.assertIn("stock final negativo", reporte)
        self.assertIn("**Costo total estimado de reposición:** $30,00", reporte)


    def test_stock_negativo_es_reponer_aunque_el_minimo_sea_negativo(self):
        # Regla acordada: un stock final negativo siempre es REPONER.
        self.escribir_lote(
            ENCABEZADO_CATALOGO + "A-1,Tuerca,unidad,5,-5,10\n",
            ENCABEZADO_MOVIMIENTOS + "2026-12-12,VENTA,A-1,8,\n",
        )
        resumen, _, advertencias = self.procesar()

        self.assertEqual(resumen[0].stock_final, Decimal("-3"))
        self.assertEqual(resumen[0].estado, "REPONER")
        self.assertEqual(resumen[0].costo_reposicion, Decimal("0"))
        self.assertTrue(any("negativo" in texto for texto in advertencias))


class TestArchivoFaltante(CasoBase):
    def test_falta_el_archivo_de_movimientos(self):
        self.escribir(pl.ARCHIVO_CATALOGO, ENCABEZADO_CATALOGO + "INS-01,Harina,kg,10,5,100\n")
        self._verificar_error(pl.ARCHIVO_MOVIMIENTOS)

    def test_falta_el_archivo_de_catalogo(self):
        self.escribir(pl.ARCHIVO_MOVIMIENTOS, ENCABEZADO_MOVIMIENTOS)
        self._verificar_error(pl.ARCHIVO_CATALOGO)

    def _verificar_error(self, nombre_faltante: str) -> None:
        codigo, _, stderr = self.ejecutar_main()
        self.assertEqual(codigo, 1)
        self.assertIn("ERROR", stderr)
        self.assertIn(nombre_faltante, stderr)
        self.assertFalse(self.salida.exists(), "No debe generar salidas si faltan entradas")


if __name__ == "__main__":
    unittest.main(verbosity=2)
