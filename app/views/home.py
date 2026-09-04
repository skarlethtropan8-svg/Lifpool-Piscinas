from datetime import date, timedelta

from flask import Blueprint, render_template

from ..db import query

bp = Blueprint("home", __name__)


@bp.route("/")
def index():
    hoy = date.today().isoformat()
    limite = (date.today() + timedelta(days=7)).isoformat()

    proximas = query(
        """SELECT m.*, p.nombre AS piscina, c.nombre AS cliente
             FROM mantencion m
             JOIN piscina p ON p.id = m.piscina_id
             JOIN cliente c ON c.id = p.cliente_id
            WHERE m.fecha BETWEEN ? AND ? AND m.estado = 'Pendiente'
            ORDER BY m.fecha, m.hora""",
        (hoy, limite),
    )
    atrasadas = query(
        """SELECT m.*, p.nombre AS piscina, c.nombre AS cliente
             FROM mantencion m
             JOIN piscina p ON p.id = m.piscina_id
             JOIN cliente c ON c.id = p.cliente_id
            WHERE m.fecha < ? AND m.estado = 'Pendiente'
            ORDER BY m.fecha""",
        (hoy,),
    )
    stats = {
        "clientes": query("SELECT COUNT(*) n FROM cliente WHERE activo = 1", one=True)["n"],
        "piscinas": query("SELECT COUNT(*) n FROM piscina", one=True)["n"],
        "mes": query(
            "SELECT COUNT(*) n FROM mantencion WHERE substr(fecha,1,7) = ?",
            (hoy[:7],),
            one=True,
        )["n"],
        "por_cobrar": query(
            """SELECT COALESCE(SUM(m.valor),0) - COALESCE(
                     (SELECT SUM(pg.monto) FROM pago pg
                       JOIN mantencion mm ON mm.id = pg.mantencion_id
                      WHERE mm.estado = 'Realizada'), 0) AS total
                 FROM mantencion m WHERE m.estado = 'Realizada'""",
            one=True,
        )["total"],
    }
    return render_template(
        "index.html", proximas=proximas, atrasadas=atrasadas, stats=stats
    )
