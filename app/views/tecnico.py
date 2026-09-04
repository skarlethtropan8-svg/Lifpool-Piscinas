from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query

bp = Blueprint("tecnico", __name__, url_prefix="/tecnico")

CAMPOS = ("ph", "cloro_ppm", "alcalinidad", "temperatura_c", "productos", "trabajos", "observaciones")
NUMERICOS = {"ph", "cloro_ppm", "alcalinidad", "temperatura_c"}

# Rangos de referencia para agua de piscina
RANGOS = {"ph": (7.2, 7.6), "cloro_ppm": (1.0, 3.0), "alcalinidad": (80, 120)}


def _leer_form():
    datos = []
    for c in CAMPOS:
        v = request.form.get(c, "").strip()
        if c in NUMERICOS:
            try:
                v = float(v) if v else None
            except ValueError:
                v = None
        datos.append(v)
    return datos


@bp.route("/<int:mantencion_id>", methods=("GET", "POST"))
def registro(mantencion_id):
    m = query(
        """SELECT m.*, p.nombre AS piscina, p.volumen_m3, c.nombre AS cliente
             FROM mantencion m
             JOIN piscina p ON p.id = m.piscina_id
             JOIN cliente c ON c.id = p.cliente_id
            WHERE m.id = ?""",
        (mantencion_id,), one=True,
    )
    if m is None:
        return redirect(url_for("agenda.listar"))

    reg = query(
        "SELECT * FROM registro_tecnico WHERE mantencion_id = ?", (mantencion_id,), one=True
    )

    if request.method == "POST":
        datos = _leer_form()
        if reg:
            execute(
                f"UPDATE registro_tecnico SET {','.join(c + ' = ?' for c in CAMPOS)} "
                "WHERE mantencion_id = ?",
                datos + [mantencion_id],
            )
        else:
            execute(
                f"INSERT INTO registro_tecnico (mantencion_id, {','.join(CAMPOS)}) "
                f"VALUES ({','.join('?' * (len(CAMPOS) + 1))})",
                [mantencion_id] + datos,
            )
        if request.form.get("marcar_realizada"):
            execute("UPDATE mantencion SET estado = 'Realizada' WHERE id = ?", (mantencion_id,))
        flash("Registro técnico guardado.", "ok")
        return redirect(url_for("tecnico.registro", mantencion_id=mantencion_id))

    historial = query(
        """SELECT r.*, m.fecha
             FROM registro_tecnico r JOIN mantencion m ON m.id = r.mantencion_id
            WHERE m.piscina_id = ? AND m.id != ?
            ORDER BY m.fecha DESC LIMIT 5""",
        (m["piscina_id"], mantencion_id),
    )
    return render_template(
        "tecnico/registro.html", m=m, reg=reg, rangos=RANGOS, historial=historial
    )
