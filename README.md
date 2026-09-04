# Lifpool Piscinas

Sistema web para la gestión de mantenciones de piscinas de Javier.
Construido con **Flask + SQLite**.

## Módulos

| Módulo | Qué hace |
|---|---|
| **Clientes** | Registro de clientes con datos de contacto, dirección y notas |
| **Piscinas** | Piscinas por cliente: tipo, medidas, sistema de tratamiento y cálculo automático de volumen |
| **Agenda** | Programación de visitas con estado (Pendiente / Realizada / Reprogramada / Cancelada) y filtros por fecha |
| **Registro técnico** | Por visita: pH, cloro, alcalinidad, temperatura, productos aplicados y trabajos, con validación de rangos |
| **Cobros** | Valor por mantención, pagos parciales o totales y saldo pendiente |
| **Reportes** | Resumen mensual por cliente: visitas, facturado, cobrado y saldo |

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Base de datos

Crear las tablas vacías:

```bash
export FLASK_APP=run.py           # Windows: set FLASK_APP=run.py
flask init-db
```

O cargar datos de ejemplo para probar (reinicia la base):

```bash
python seed.py
```

## Ejecutar

```bash
python run.py
```

Luego abrir http://localhost:5000

## Estructura

```
run.py                  punto de entrada
seed.py                 datos de ejemplo
app/
  __init__.py           factory de la aplicación
  db.py                 conexión SQLite y comando init-db
  schema.sql            definición de tablas
  views/                un blueprint por módulo
  templates/            plantillas Jinja2
  static/css/           estilos
instance/lifpool.sqlite base de datos (no versionada)
```

## Modelo de datos

```
cliente 1───N piscina 1───N mantencion 1───1 registro_tecnico
                                       └───N pago
```

## Rangos de referencia del agua

| Parámetro | Rango ideal |
|---|---|
| pH | 7.2 – 7.6 |
| Cloro libre | 1.0 – 3.0 ppm |
| Alcalinidad | 80 – 120 ppm |

El sistema marca visualmente los valores fuera de rango al registrar una visita.
