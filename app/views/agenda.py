from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query

bp = Blueprint("agenda", __name__, url_prefix="/agenda")

ESTADOS = ("Pendiente", "Realizada", "Reprogramada", "Cancelada")
CAMPOS = ("piscina_id", "fecha", "hora", "tipo", "tecnico", "estado", "valor", "observaciones")


def _leer_form():
    datos = []
    for c in CAMPOS:
        v = request.form.get(c, "").strip()
        if c == "valor":
            try:
                v = int(v or 0)
            except ValueError:
                v = 0
        datos.append(v)
    return datos


@bp.route("/")
def listar():
    estado = request.args.get("estado", "")
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")

    sql = """SELECT m.*, p.nombre AS piscina, c.nombre AS cliente, c.id AS cliente_id,
                    (SELECT COUNT(*) FROM registro_tecnico r WHERE r.mantencion_id = m.id) AS tiene_registro
               FROM mantencion m
               JOIN piscina p ON p.id = m.piscina_id
               JOIN cliente c ON c.id = p.cliente_id
              WHERE 1 = 1"""
    args = []
    if estado:
        sql += " AND m.estado = ?"
        args.append(estado)
    if desde:
        sql += " AND m.fecha >= ?"
        args.append(desde)
    if hasta:
        sql += " AND m.fecha <= ?"
        args.append(hasta)
    sql += " ORDER BY m.fecha DESC, m.hora"

    return render_template(
        "agenda/listar.html", mantenciones=query(sql, args),
        estados=ESTADOS, estado=estado, desde=desde, hasta=hasta, hoy=date.today().isoformat(),
    )


@bp.route("/nueva", methods=("GET", "POST"))
def crear():
    if request.method == "POST":
        if not request.form.get("piscina_id") or not request.form.get("fecha"):
            flash("Piscina y fecha son obligatorias.", "error")
        else:
            execute(
                f"INSERT INTO mantencion ({','.join(CAMPOS)}) VALUES ({','.join('?' * len(CAMPOS))})",
                _leer_form(),
            )
            flash("Mantención agendada.", "ok")
            return redirect(url_for("agenda.listar"))
    return render_template(
        "agenda/form.html", mantencion=None, piscinas=_piscinas(),
        estados=ESTADOS, hoy=date.today().isoformat(),
    )


@bp.route("/<int:mantencion_id>/editar", methods=("GET", "POST"))
def editar(mantencion_id):
    m = query("SELECT * FROM mantencion WHERE id = ?", (mantencion_id,), one=True)
    if request.method == "POST":
        execute(
            f"UPDATE mantencion SET {','.join(c + ' = ?' for c in CAMPOS)} WHERE id = ?",
            _leer_form() + [mantencion_id],
        )
        flash("Mantención actualizada.", "ok")
        return redirect(url_for("agenda.listar"))
    return render_template(
        "agenda/form.html", mantencion=m, piscinas=_piscinas(),
        estados=ESTADOS, hoy=date.today().isoformat(),
    )


@bp.post("/<int:mantencion_id>/estado")
def cambiar_estado(mantencion_id):
    nuevo = request.form.get("estado", "Pendiente")
    execute("UPDATE mantencion SET estado = ? WHERE id = ?", (nuevo, mantencion_id))
    flash(f"Mantención marcada como {nuevo}.", "ok")
    return redirect(request.referrer or url_for("agenda.listar"))


@bp.post("/<int:mantencion_id>/eliminar")
def eliminar(mantencion_id):
    execute("DELETE FROM mantencion WHERE id = ?", (mantencion_id,))
    flash("Mantención eliminada.", "ok")
    return redirect(url_for("agenda.listar"))


def _piscinas():
    return query(
        """SELECT p.id, p.nombre, c.nombre AS cliente
             FROM piscina p JOIN cliente c ON c.id = p.cliente_id
            ORDER BY c.nombre, p.nombre"""
    )
