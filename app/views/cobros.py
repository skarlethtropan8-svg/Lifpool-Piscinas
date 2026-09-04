from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query

bp = Blueprint("cobros", __name__, url_prefix="/cobros")


@bp.route("/")
def listar():
    filas = query(
        """SELECT m.id, m.fecha, m.valor, m.estado,
                  p.nombre AS piscina, c.nombre AS cliente, c.id AS cliente_id,
                  COALESCE((SELECT SUM(pg.monto) FROM pago pg WHERE pg.mantencion_id = m.id), 0) AS pagado
             FROM mantencion m
             JOIN piscina p ON p.id = m.piscina_id
             JOIN cliente c ON c.id = p.cliente_id
            WHERE m.estado = 'Realizada'
            ORDER BY m.fecha DESC"""
    )
    solo_pendientes = request.args.get("pendientes") == "1"
    if solo_pendientes:
        filas = [f for f in filas if f["pagado"] < f["valor"]]

    total = sum(f["valor"] for f in filas)
    cobrado = sum(f["pagado"] for f in filas)
    return render_template(
        "cobros/listar.html", filas=filas, total=total, cobrado=cobrado,
        saldo=total - cobrado, solo_pendientes=solo_pendientes,
    )


@bp.post("/<int:mantencion_id>/pagar")
def pagar(mantencion_id):
    try:
        monto = int(request.form.get("monto", 0))
    except ValueError:
        monto = 0
    if monto <= 0:
        flash("Monto inválido.", "error")
    else:
        execute(
            "INSERT INTO pago (mantencion_id, monto, fecha, medio, comentario) VALUES (?,?,?,?,?)",
            (
                mantencion_id, monto,
                request.form.get("fecha") or date.today().isoformat(),
                request.form.get("medio", "Transferencia"),
                request.form.get("comentario", ""),
            ),
        )
        flash("Pago registrado.", "ok")
    return redirect(request.referrer or url_for("cobros.listar"))
