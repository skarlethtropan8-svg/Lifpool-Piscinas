from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import execute, query

bp = Blueprint("clientes", __name__, url_prefix="/clientes")

CAMPOS = ("nombre", "rut", "telefono", "email", "direccion", "comuna", "notas")


@bp.route("/")
def listar():
    q = request.args.get("q", "").strip()
    if q:
        filas = query(
            """SELECT c.*, (SELECT COUNT(*) FROM piscina p WHERE p.cliente_id = c.id) AS piscinas
                 FROM cliente c
                WHERE c.nombre LIKE ? OR c.rut LIKE ? OR c.comuna LIKE ?
                ORDER BY c.nombre""",
            (f"%{q}%", f"%{q}%", f"%{q}%"),
        )
    else:
        filas = query(
            """SELECT c.*, (SELECT COUNT(*) FROM piscina p WHERE p.cliente_id = c.id) AS piscinas
                 FROM cliente c ORDER BY c.nombre"""
        )
    return render_template("clientes/listar.html", clientes=filas, q=q)


@bp.route("/nuevo", methods=("GET", "POST"))
def crear():
    if request.method == "POST":
        datos = [request.form.get(c, "").strip() for c in CAMPOS]
        if not datos[0]:
            flash("El nombre es obligatorio.", "error")
        else:
            cid = execute(
                f"INSERT INTO cliente ({','.join(CAMPOS)}) VALUES ({','.join('?' * len(CAMPOS))})",
                datos,
            )
            flash("Cliente creado.", "ok")
            return redirect(url_for("clientes.detalle", cliente_id=cid))
    return render_template("clientes/form.html", cliente=None)


@bp.route("/<int:cliente_id>")
def detalle(cliente_id):
    cliente = query("SELECT * FROM cliente WHERE id = ?", (cliente_id,), one=True)
    if cliente is None:
        return redirect(url_for("clientes.listar"))
    piscinas = query("SELECT * FROM piscina WHERE cliente_id = ? ORDER BY nombre", (cliente_id,))
    historial = query(
        """SELECT m.*, p.nombre AS piscina
             FROM mantencion m JOIN piscina p ON p.id = m.piscina_id
            WHERE p.cliente_id = ? ORDER BY m.fecha DESC LIMIT 20""",
        (cliente_id,),
    )
    return render_template(
        "clientes/detalle.html", cliente=cliente, piscinas=piscinas, historial=historial
    )


@bp.route("/<int:cliente_id>/editar", methods=("GET", "POST"))
def editar(cliente_id):
    cliente = query("SELECT * FROM cliente WHERE id = ?", (cliente_id,), one=True)
    if request.method == "POST":
        datos = [request.form.get(c, "").strip() for c in CAMPOS]
        execute(
            f"UPDATE cliente SET {','.join(c + ' = ?' for c in CAMPOS)} WHERE id = ?",
            datos + [cliente_id],
        )
        flash("Cliente actualizado.", "ok")
        return redirect(url_for("clientes.detalle", cliente_id=cliente_id))
    return render_template("clientes/form.html", cliente=cliente)


@bp.post("/<int:cliente_id>/eliminar")
def eliminar(cliente_id):
    execute("DELETE FROM cliente WHERE id = ?", (cliente_id,))
    flash("Cliente eliminado.", "ok")
    return redirect(url_for("clientes.listar"))
