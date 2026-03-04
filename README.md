# Conversor de Monedas (MAD)

Pequeña app en Flask que permite convertir entre monedas usando ExchangeRate API.

Archivos principales:

- `free.py` - servidor Flask + función de conversión y modo CLI.
- `templates/index.html` - plantilla web con formulario.
- `requirements.txt` - dependencias.

Cómo usar

1. Crear y activar un entorno virtual (Windows PowerShell):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instalar dependencias:

```
pip install -r requirements.txt
```

3. Ejecutar la app en modo web (por defecto en 127.0.0.1:5000):

```
python free.py
```

4. Ejecutar en modo CLI:

```
python free.py --cli
```

Notas

- La app usa una caché en memoria de 5 minutos para las tasas.
- La API externa puede cambiar; si hay problemas, revisa el endpoint en `free.py`.
