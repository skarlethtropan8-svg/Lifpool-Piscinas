from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query

bp = Blueprint("piscinas", __name__, url_prefix="/piscinas")

CAMPOS = (
    "cliente_id", "nombre", "tipo", "largo_m", "ancho_m",
    "profundidad_m", "volumen_m3", "sistema", "direccion", "notas",
)
NUMERICOS = {"largo_m", "ancho_m", "profundidad_m", "volumen_m3"}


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
    # volumen automático si no se indicó
    idx = {c: i for i, c in enumerate(CAMPOS)}
    if not datos[idx["volumen_m3"]]:
        l, a, p = (datos[idx[k]] for k in ("largo_m", "ancho_m", "profundidad_m"))
        if l and a and p:
            datos[idx["volumen_m3"]] = round(l * a * p, 2)
    return datos


@bp.route("/")
def listar():
    filas = query(
        """SELECT p.*, c.nombre AS cliente
             FROM piscina p JOIN cliente c ON c.id = p.cliente_id
            ORDER BY c.nombre, p.nombre"""
    )
    return render_template("piscinas/listar.html", piscinas=filas)


@bp.route("/nueva", methods=("GET", "POST"))
def crear():
    if request.method == "POST":
        if not request.form.get("cliente_id"):
            flash("Debes seleccionar un cliente.", "error")
        else:
            execute(
                f"INSERT INTO piscina ({','.join(CAMPOS)}) VALUES ({','.join('?' * len(CAMPOS))})",
                _leer_form(),
            )
            flash("Piscina registrada.", "ok")
            return redirect(url_for("piscinas.listar"))
    clientes = query("SELECT id, nombre FROM cliente ORDER BY nombre")
    return render_template(
        "piscinas/form.html", piscina=None, clientes=clientes,
        cliente_id=request.args.get("cliente_id", type=int),
    )


@bp.route("/<int:piscina_id>/editar", methods=("GET", "POST"))
def editar(piscina_id):
    piscina = query("SELECT * FROM piscina WHERE id = ?", (piscina_id,), one=True)
    if request.method == "POST":
        execute(
            f"UPDATE piscina SET {','.join(c + ' = ?' for c in CAMPOS)} WHERE id = ?",
            _leer_form() + [piscina_id],
        )
        flash("Piscina actualizada.", "ok")
        return redirect(url_for("piscinas.listar"))
    clientes = query("SELECT id, nombre FROM cliente ORDER BY nombre")
    return render_template(
        "piscinas/form.html", piscina=piscina, clientes=clientes,
        cliente_id=piscina["cliente_id"],
    )


@bp.post("/<int:piscina_id>/eliminar")
def eliminar(piscina_id):
    execute("DELETE FROM piscina WHERE id = ?", (piscina_id,))
    flash("Piscina eliminada.", "ok")
    return redirect(url_for("piscinas.listar"))
