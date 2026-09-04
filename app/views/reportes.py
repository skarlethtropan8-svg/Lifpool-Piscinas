from datetime import date

from flask import Blueprint, render_template, request

from ..db import query

bp = Blueprint("reportes", __name__, url_prefix="/reportes")


@bp.route("/")
def mensual():
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")

    resumen = query(
        """SELECT c.id, c.nombre AS cliente,
                  COUNT(m.id) AS visitas,
                  SUM(CASE WHEN m.estado = 'Realizada' THEN 1 ELSE 0 END) AS realizadas,
                  SUM(CASE WHEN m.estado = 'Realizada' THEN m.valor ELSE 0 END) AS facturado,
                  COALESCE(SUM((SELECT SUM(pg.monto) FROM pago pg WHERE pg.mantencion_id = m.id)), 0) AS pagado
             FROM mantencion m
             JOIN piscina p ON p.id = m.piscina_id
             JOIN cliente c ON c.id = p.cliente_id
            WHERE substr(m.fecha, 1, 7) = ?
            GROUP BY c.id, c.nombre
            ORDER BY facturado DESC""",
        (mes,),
    )

    por_estado = query(
        """SELECT estado, COUNT(*) AS n FROM mantencion
            WHERE substr(fecha, 1, 7) = ? GROUP BY estado""",
        (mes,),
    )

    meses = [r["m"] for r in query(
        "SELECT DISTINCT substr(fecha,1,7) AS m FROM mantencion ORDER BY m DESC"
    )]
    if mes not in meses:
        meses.insert(0, mes)

    totales = {
        "facturado": sum(r["facturado"] or 0 for r in resumen),
        "pagado": sum(r["pagado"] or 0 for r in resumen),
        "visitas": sum(r["visitas"] for r in resumen),
    }
    totales["saldo"] = totales["facturado"] - totales["pagado"]

    return render_template(
        "reportes/mensual.html", mes=mes, meses=meses,
        resumen=resumen, por_estado=por_estado, totales=totales,
    )
