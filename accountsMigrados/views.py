import os
import datetime
from pathlib import Path

from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.contrib.auth.hashers import make_password

import oracledb
from accounts.models import ClienteNuevo
from clientes.utils.oracle_setup import setup_oracle_client


# ==========================================================
# 🧩 1️⃣ Conexión directa a Oracle usando tu cliente local
# ==========================================================
def get_oracle_conn():
    """
    Conexión directa usando Oracle Client (modo thick) para bases Oracle antiguas (10g/11g).
    """
    setup_oracle_client()

    oracle_client_path = Path(__file__).resolve().parent.parent / "clientes" / "utils" / "oracle_client"
    os.environ["PATH"] = str(oracle_client_path) + ";" + os.environ.get("PATH", "")

    try:
        oracledb.init_oracle_client(lib_dir=str(oracle_client_path))
        print("✅ Oracle Client inicializado en modo thick")
    except oracledb.ProgrammingError:
        # Si ya fue inicializado, ignorar
        pass

    host = os.getenv("ORACLE_HOST")
    port = int(os.getenv("ORACLE_PORT", "1521"))
    sid = os.getenv("ORACLE_SID")
    user = os.getenv("ORACLE_USER")
    passwd = os.getenv("ORACLE_PASSWORD")

    dsn = oracledb.makedsn(host=host, port=port, sid=sid)
    conn = oracledb.connect(user=user, password=passwd, dsn=dsn)
    return conn


# ==========================================================
# 🧩 2️⃣ Endpoint de migración directa desde Oracle
# ==========================================================
from django.core.paginator import Paginator

@csrf_exempt
@csrf_exempt
def migrar_usuarios_oracle(request):
    """
    🔄 Migra todos los usuarios desde Oracle (tabla CLIENTES) hacia clientes_nuevos.
    Procesa automáticamente en bloques de 50 registros.
    Si no tiene CI, el registro no se migra.
    """
    if request.method != "POST":
        return HttpResponseBadRequest("Usa método POST")

    batch_size = 50
    total = 0
    migrados = 0
    omitidos = 0
    errores = []

    with get_oracle_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                COD_CLIENTE, APE_PATERNO, APE_MATERNO, NOMBRES, NOMBRE_PILA,
                DIRECCION, COD_DOCUMENTO, NRO_DOCUMENTO, TELEFONO_REF,
                SEXO, EMAIL
            FROM CLIENTES
            WHERE COD_DOCUMENTO = 'CI' AND NRO_DOCUMENTO IS NOT NULL
        """)
        cols = [d[0].lower() for d in cur.description]
        rows = [dict(zip(cols, row)) for row in cur]

        total = len(rows)
        print(f"🔍 Total registros a migrar: {total}")

        offset = 0
        while offset < total:
            lote = rows[offset:offset + batch_size]
            print(f"\n📦 Procesando lote {offset // batch_size + 1} ({offset} a {offset + len(lote)})")

            with transaction.atomic():
                for data in lote:
                    cod_cliente = data.get("cod_cliente")
                    nro_doc = (data.get("nro_documento") or "").strip()
                    cod_doc = (data.get("cod_documento") or "").strip().upper()

                    # Omitir si no tiene CI válido
                    if cod_doc != "CI" or not nro_doc:
                        omitidos += 1
                        print(f"⚠️ Omitido (sin CI): {data}")
                        continue

                    if not cod_cliente:
                        print(f"🔸 Registro sin COD_CLIENTE, omitido: {data}")
                        omitidos += 1
                        continue

                    if ClienteNuevo.objects.filter(COD_CLIENTE=cod_cliente).exists():
                        omitidos += 1
                        continue

                    try:
                        nombre_pila = (
                            f"{(data.get('ape_paterno') or '').strip()} "
                            f"{(data.get('ape_materno') or '').strip()} "
                            f"{(data.get('nombres') or '').strip()}"
                        ).strip() or "Usuario sin nombre"

                        # 📧 Email y 🔑 Contraseña personalizadas
                        email_ci = f"{nro_doc}@gmail.com"
                        password_default = nro_doc

                        ClienteNuevo.objects.create(
                            COD_CLIENTE=cod_cliente,
                            APE_PATERNO=data.get("ape_paterno") or "",
                            APE_MATERNO=data.get("ape_materno") or "",
                            NOMBRES=data.get("nombres") or "",
                            NOMBRE_PILA=nombre_pila,
                            DIRECCION=data.get("direccion") or "-",
                            COD_DOCUMENTO=cod_doc,
                            NRO_DOCUMENTO=nro_doc,
                            TELEFONO_REF=data.get("telefono_ref"),
                            SEXO=data.get("sexo") or "",
                            EMAIL=email_ci,
                            password=make_password(password_default),
                            rol="cliente",
                            is_active=True,
                            is_staff=False,
                            is_superuser=False,
                            migrado=True,
                        )
                        migrados += 1
                        print(f"✅ Migrado: {cod_cliente} - {nombre_pila} ({email_ci})")

                    except Exception as e:
                        errores.append({
                            "cliente": cod_cliente,
                            "error": str(e),
                        })
                        print(f"❌ Error al migrar {cod_cliente}: {e}")

            offset += batch_size

    print(f"\n✅ Migración completa: Total={total}, Migrados={migrados}, Omitidos={omitidos}, Errores={len(errores)}")

    return JsonResponse({
        "ok": True,
        "total_oracle": total,
        "migrados": migrados,
        "omitidos": omitidos,
        "errores": errores[:5],
    }, json_dumps_params={"ensure_ascii": False})

# ==========================================================
# 🧩 3️⃣ Endpoint de prueba de conexión
# ==========================================================
@csrf_exempt
def test_oracle(request):
    try:
        with get_oracle_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM dual")
            cur.fetchone()
        return JsonResponse({"ok": True, "msg": "✅ Conexión a Oracle OK"})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=500)
