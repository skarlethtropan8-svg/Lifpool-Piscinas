"""Carga datos de ejemplo para probar el sistema.

Uso:  python seed.py
Ojo: reinicia la base de datos (borra todo lo existente).
"""
from datetime import date, timedelta

from app import create_app
from app.db import execute, init_db

app = create_app()

CLIENTES = [
    ("Condominio Los Aromos", "76.123.456-7", "+56 9 8765 4321", "admin@losaromos.cl",
     "Av. Las Condes 4521", "Las Condes", "Portería avisa 30 min antes"),
    ("Marcela Fuentes", "12.345.678-9", "+56 9 5544 3322", "mfuentes@correo.cl",
     "Los Nogales 128", "La Reina", "Perro en el patio, avisar al llegar"),
    ("Hotel Vista Azul", "77.888.999-0", "+56 2 2345 6789", "mantencion@vistaazul.cl",
     "Camino El Alba 900", "Lo Barnechea", "Mantención dos veces por semana"),
]

PISCINAS = [
    (1, "Piscina comunitaria", "Hormigón", 12.0, 6.0, 1.5, None, "Cloro", "", ""),
    (2, "Piscina familiar", "Fibra de vidrio", 7.0, 3.5, 1.4, None, "Sal (electrólisis)", "", ""),
    (3, "Piscina principal", "Hormigón", 20.0, 8.0, 1.6, None, "Cloro", "", ""),
    (3, "Piscina niños", "Hormigón", 5.0, 4.0, 0.6, None, "Cloro", "", ""),
]


def main():
    with app.app_context():
        init_db()

        for c in CLIENTES:
            execute(
                "INSERT INTO cliente (nombre,rut,telefono,email,direccion,comuna,notas) "
                "VALUES (?,?,?,?,?,?,?)", c
            )

        for p in PISCINAS:
            cid, nom, tipo, l, a, prof, vol, sis, dirp, notas = p
            vol = round(l * a * prof, 2)
            execute(
                "INSERT INTO piscina (cliente_id,nombre,tipo,largo_m,ancho_m,profundidad_m,"
                "volumen_m3,sistema,direccion,notas) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (cid, nom, tipo, l, a, prof, vol, sis, dirp, notas),
            )

        hoy = date.today()
        agenda = [
            (1, hoy - timedelta(days=14), "Realizada", 45000),
            (2, hoy - timedelta(days=10), "Realizada", 30000),
            (3, hoy - timedelta(days=7), "Realizada", 65000),
            (1, hoy - timedelta(days=2), "Realizada", 45000),
            (4, hoy + timedelta(days=1), "Pendiente", 25000),
            (2, hoy + timedelta(days=3), "Pendiente", 30000),
            (3, hoy + timedelta(days=5), "Pendiente", 65000),
        ]
        for piscina_id, f, estado, valor in agenda:
            mid = execute(
                "INSERT INTO mantencion (piscina_id,fecha,hora,tipo,tecnico,estado,valor,observaciones) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (piscina_id, f.isoformat(), "10:00", "Mantención periódica",
                 "Javier", estado, valor, ""),
            )
            if estado == "Realizada":
                execute(
                    "INSERT INTO registro_tecnico (mantencion_id,ph,cloro_ppm,alcalinidad,"
                    "temperatura_c,productos,trabajos,observaciones) VALUES (?,?,?,?,?,?,?,?)",
                    (mid, 7.4, 1.8, 95, 24.0, "1 kg cloro granulado",
                     "Aspirado de fondo, retrolavado de filtro", "Agua en buen estado"),
                )

        # un pago parcial y uno completo
        execute("INSERT INTO pago (mantencion_id,monto,fecha,medio,comentario) VALUES (?,?,?,?,?)",
                (1, 45000, (hoy - timedelta(days=13)).isoformat(), "Transferencia", ""))
        execute("INSERT INTO pago (mantencion_id,monto,fecha,medio,comentario) VALUES (?,?,?,?,?)",
                (2, 15000, (hoy - timedelta(days=9)).isoformat(), "Efectivo", "Abono"))

        print("Datos de ejemplo cargados.")


if __name__ == "__main__":
    main()
