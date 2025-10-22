import os
import re
import paramiko

# ============== CONFIG SSH + DB ======================
SSH_HOST = os.getenv("XTREAM_SSH_HOST", "190.103.64.246")
SSH_PORT = int(os.getenv("XTREAM_SSH_PORT", "22"))
SSH_USER = os.getenv("XTREAM_SSH_USER", "cotel500")
SSH_PASS = os.getenv("XTREAM_SSH_PASS", "Cotel-500")

DB_USER = os.getenv("XTREAM_DB_USER", "user_iptvpro")
DB_PASS = os.getenv("XTREAM_DB_PASS", "PoTilAhEDLCBmV4scRk")
DB_NAME = os.getenv("XTREAM_DB_NAME", "xtream_iptvpro")

# ⚠️ FORZAMOS la tabla correcta, ignorando envs mal puestas
DB_TABLE = "streams"
DB_TABLE_CAT = "stream_categories"
MYSQL_BIN = os.getenv("XTREAM_MYSQL_BIN", "/usr/bin/mysql")

# ============== BASE ================================
def _run_remote_sql(sql: str):
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(SSH_HOST, port=SSH_PORT, username=SSH_USER, password=SSH_PASS, timeout=10)

        sql = sql.replace('"', '\\"')
        cmd = (
            f"export MYSQL_PWD='{DB_PASS}'; "
            f"echo \"USE {DB_NAME}; {sql}\" | "
            f"{MYSQL_BIN} -u{DB_USER} --default-character-set=utf8mb4 -N -B"
        )

        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=40)
        out = stdout.read().decode("utf-8", errors="ignore").strip()
        err = stderr.read().decode("utf-8", errors="ignore").strip()
        ssh.close()

        if err and not out:
            print(f"[XTREAM] ❌ Error remoto: {err}")
            return None
        return out
    except Exception as e:
        print(f"[XTREAM] ❌ Excepción ejecutando SQL remoto: {e}")
        return None

def _decode_stream_source(raw_source: str):
    """Limpia correctamente las rutas escapadas y URLs HLS."""
    if not raw_source:
        return None

    s = raw_source.strip()

    # quitar formatos serializados tipo s:123:"URL"
    s = re.sub(r's:\d+:', '', s)
    s = s.strip('[]"\' ')
    s = s.replace("\\/", "/").replace("\\\\", "\\")
    s = s.replace('"', '').replace("'", '')
    s = s.replace("\r", "").replace("\n", "").strip()
 
    # corregir esquemas
    s = s.replace("http:/", "http://").replace("https:/", "https://")
    s = re.sub(r"m3u8w+$", "m3u8", s)

    # si parece un link HLS escapado, lo normalizamos
    if s.startswith("http:\\") or s.startswith("http://\\"):
        s = s.replace("\\", "")

    return s or None
# ============== PRINCIPAL ===========================
def list_streams(limit=300):
    print(f"[DEBUG] Ejecutando en DB={DB_NAME}, tabla={DB_TABLE}")
    sql = f"""
        SELECT id, stream_display_name, stream_source
        FROM {DB_TABLE}
        WHERE stream_source IS NOT NULL AND stream_source != ''
        ORDER BY id DESC
        LIMIT {int(limit)};
    """
    print(sql)

    data = _run_remote_sql(sql)
    if not data:
        print("[XTREAM] ⚠️ No se obtuvieron registros desde Xtream.")
        return []

    rows = []
    for line in data.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        id_val = parts[0]
        name_raw = parts[1]
        source_raw = parts[2]
        source_clean = _decode_stream_source(source_raw)
        rows.append({
            "id": id_val,
            "stream_display_name": name_raw.strip() or f"Canal #{id_val}",
            "stream_source": source_clean
        })

    print(f"[XTREAM]  Streams procesados: {len(rows)}")
    return rows

def list_streams_by_category(limit=300):
    print(f"[DEBUG] Ejecutando en DB={DB_NAME}, tabla={DB_TABLE_CAT}")

    sql = f"""
        SELECT c.id AS cat_id, c.category_name, s.id, s.stream_display_name, s.stream_source, s.stream_icon
        FROM stream_categories c
        LEFT JOIN streams s ON s.category_id = c.id
        WHERE s.stream_source IS NOT NULL AND s.stream_source != ''
        ORDER BY c.cat_order ASC, s.id DESC
        LIMIT {int(limit)};
    """

    data = _run_remote_sql(sql)
    if not data:
        print("[XTREAM] ⚠️ No se obtuvieron registros desde Xtream.")
        return []

    categories = {}
    for line in data.splitlines():
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        cat_id = parts[0]
        cat_name = parts[1]
        stream_id = parts[2]
        stream_name = parts[3]
        stream_src = _decode_stream_source(parts[4])
        stream_icon = parts[5] if len(parts) > 5 else ""

        if cat_id not in categories:
            categories[cat_id] = {
                "category_id": cat_id,
                "category_name": cat_name or "Sin categoría",
                "streams": []
            }

        categories[cat_id]["streams"].append({
            "id": stream_id,
            "stream_display_name": stream_name or f"Canal #{stream_id}",
            "stream_source": stream_src,
            "stream_icon": stream_icon.strip() or None
        })

    print(f"[XTREAM] ✅ Categorías procesadas: {len(categories)}")
    return list(categories.values())


