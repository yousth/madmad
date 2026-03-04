"""Aplicación simple de conversión de moneda.

Provee una pequeña API/CLI y una interfaz web con Flask.
"""

from datetime import datetime, timedelta
import argparse
import requests
from flask import Flask, render_template, request

app = Flask(__name__)

# Caché en memoria de tasas para evitar llamadas repetidas a la API
_RATES_CACHE = {
    "base": None,
    "rates": {},
    "fetched_at": None,
}

API_URL = "https://api.exchangerate-api.com/v4/latest/{base}"


def get_rates(base: str, ttl_seconds: int = 300):
    """Devuelve el diccionario de rates para la moneda base.

    Usa una caché simple en memoria con tiempo de vida `ttl_seconds`.
    """
    base = base.upper()
    now = datetime.utcnow()

    if (
        _RATES_CACHE["base"] == base
        and _RATES_CACHE["fetched_at"] is not None
        and now - _RATES_CACHE["fetched_at"] < timedelta(seconds=ttl_seconds)
    ):
        return _RATES_CACHE["rates"]

    url = API_URL.format(base=base)
    resp = requests.get(url, timeout=10)
    if resp.status_code != 200:
        raise RuntimeError(f"Error al obtener las tasas: {resp.status_code}")

    data = resp.json()
    rates = data.get("rates") or {}

    _RATES_CACHE["base"] = base
    _RATES_CACHE["rates"] = rates
    _RATES_CACHE["fetched_at"] = now

    return rates


def convertir_moneda(cantidad: float, moneda_origen: str, moneda_destino: str) -> float:
    """Convierte `cantidad` desde `moneda_origen` a `moneda_destino`.

    Lanza ValueError si los parámetros no son válidos o RuntimeError si falla la obtención de tasas.
    """
    if cantidad is None:
        raise ValueError("Cantidad no proporcionada")

    moneda_origen = moneda_origen.upper()
    moneda_destino = moneda_destino.upper()

    if moneda_origen == moneda_destino:
        return float(cantidad)

    rates = get_rates(moneda_origen)
    if moneda_destino not in rates:
        raise ValueError(f"Moneda destino desconocida: {moneda_destino}")

    tasa = rates[moneda_destino]
    return float(cantidad) * float(tasa)


@app.route('/', methods=["GET", "POST"])
def index():
    resultado = None
    error = None

    if request.method == "POST":
        try:
            cantidad = float(request.form.get("cantidad", "0"))
            origen = request.form.get("origen", "USD").strip().upper()
            destino = request.form.get("destino", "EUR").strip().upper()

            valor = convertir_moneda(cantidad, origen, destino)
            resultado = {"cantidad": cantidad, "origen": origen, "destino": destino, "valor": valor}
        except ValueError as e:
            error = str(e)
        except Exception as e:
            error = f"Error al convertir: {e}"

    return render_template('index.html', resultado=resultado, error=error)


def run_cli():
    """Pequeño modo interactivo por línea de comandos."""
    try:
        cantidad = float(input("Cantidad a convertir: "))
        origen = input("Moneda origen (ej: USD, EUR, MXN): ").strip().upper()
        destino = input("Moneda destino (ej: USD, EUR, MXN): ").strip().upper()

        resultado = convertir_moneda(cantidad, origen, destino)
        print(f"\n{cantidad:.2f} {origen} = {resultado:.2f} {destino}")
    except ValueError:
        print("Por favor ingresa una cantidad y monedas válidas.")
    except Exception as e:
        print(f"Ocurrió un error: {e}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Conversor de monedas (web + CLI)")
    parser.add_argument('--cli', action='store_true', help='Ejecutar en modo línea de comandos en lugar del servidor web')
    parser.add_argument('--host', default='127.0.0.1', help='Host para el servidor Flask')
    parser.add_argument('--port', type=int, default=5000, help='Puerto para el servidor Flask')
    args = parser.parse_args()

    if args.cli:
        run_cli()
    else:
        # Ejecutar la app Flask
        app.run(host=args.host, port=args.port, debug=True)
