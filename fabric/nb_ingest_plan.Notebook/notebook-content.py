# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "cfcc7283-a106-4f3f-85f7-d5a21ecb8cd1",
# META       "default_lakehouse_name": "lh_bronze",
# META       "default_lakehouse_workspace_id": "a8fd08dc-c600-487a-b319-798c5d5c97af",
# META       "known_lakehouses": [
# META         {
# META           "id": "cfcc7283-a106-4f3f-85f7-d5a21ecb8cd1"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

# MAGIC %%configure -f
# MAGIC {
# MAGIC     "defaultLakehouse": {
# MAGIC         "name": "lh_bronze"
# MAGIC     }
# MAGIC }

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Parâmetros (o pipeline pode sobrescrever)
full_reload = False   # True = baixa tudo de novo, ignorando o ETag (reprocessamento completo)
max_files = 0         # 0 = sem limite; N = baixa no máximo N arquivos (útil para teste)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# nb_ingest_plan — Célula 3: funções auxiliares
# ============================================================
import json
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

TZ_BR = ZoneInfo("America/Sao_Paulo")
HTTP_TIMEOUT_S = 30


def build_http_session() -> requests.Session:
    """Sessão HTTP com retry exponencial para falhas transitórias."""
    retry = Retry(
        total=3,
        backoff_factor=1.0,                       # espera 1s, 2s, 4s entre tentativas
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD"],
        raise_on_status=False,
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def iter_periods(start: date, granularity: str, today: date) -> list[date]:
    """Primeiro dia de cada período (mês ou ano) entre start e today, inclusive."""
    periods: list[date] = []
    if granularity == "month":
        current = date(start.year, start.month, 1)
        last = date(today.year, today.month, 1)
        while current <= last:
            periods.append(current)
            current = date(current.year + (current.month // 12), current.month % 12 + 1, 1)
    elif granularity == "year":
        for year in range(start.year, today.year + 1):
            periods.append(date(year, 1, 1))
    else:
        raise ValueError(f"Granularidade não suportada: {granularity}")
    return periods


def resolve_url(template: str, period: date) -> str:
    return template.replace("{yyyy}", f"{period.year:04d}").replace("{MM}", f"{period.month:02d}")


def build_target(target_folder: str, granularity: str, period: date, url: str) -> tuple[str, str, str]:
    """Retorna (pasta relativa a Files/, nome do arquivo, caminho completo a partir de Files/)."""
    file_name = urlparse(url).path.rsplit("/", 1)[-1]
    base = target_folder.removeprefix("Files/")
    if granularity == "month":
        folder = f"{base}/year={period.year:04d}/month={period.month:02d}"
    else:
        folder = f"{base}/year={period.year:04d}"
    return folder, file_name, f"Files/{folder}/{file_name}"


def head_file(session: requests.Session, url: str) -> dict:
    """HEAD na fonte: devolve ETag, tamanho e Last-Modified sem baixar o arquivo."""
    try:
        resp = session.head(url, timeout=HTTP_TIMEOUT_S, allow_redirects=True)
    except requests.RequestException as exc:
        return {"found": False, "http_status": None, "error": f"{type(exc).__name__}: {exc}"[:1000],
                "etag": None, "length": None, "last_modified": None}

    # O S3 público responde 403 (e não 404) para objeto inexistente quando não há permissão de listar
    if resp.status_code in (403, 404):
        return {"found": False, "http_status": resp.status_code, "error": None,
                "etag": None, "length": None, "last_modified": None}
    if resp.status_code != 200:
        return {"found": False, "http_status": resp.status_code,
                "error": f"HTTP {resp.status_code}", "etag": None, "length": None, "last_modified": None}

    etag = (resp.headers.get("ETag") or "").strip('"') or None
    length = resp.headers.get("Content-Length")
    last_mod_raw = resp.headers.get("Last-Modified")
    last_mod = None
    if last_mod_raw:
        # Converte para UTC "ingênuo" (sem fuso): o Spark grava TIMESTAMP em UTC
        last_mod = parsedate_to_datetime(last_mod_raw).astimezone(timezone.utc).replace(tzinfo=None)
    return {"found": True, "http_status": 200, "error": None,
            "etag": etag, "length": int(length) if length else None, "last_modified": last_mod}


print("Funções carregadas.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# nb_ingest_plan — Célula 4: lista de arquivos, HEAD e MERGE
# ============================================================
from pyspark.sql.types import (
    StructType, StructField, StringType, DateType, LongType, TimestampType, BooleanType
)

today_br = datetime.now(TZ_BR).date()
sources = spark.sql("""
    SELECT source_id, url_template, granularity, start_period, target_folder
    FROM ctl_ingestion_source
    WHERE is_active
""").collect()

http = build_http_session()
plan_rows = []
for src in sources:
    for period in iter_periods(src.start_period, src.granularity, today_br):
        url = resolve_url(src.url_template, period)
        folder, file_name, target_path = build_target(src.target_folder, src.granularity, period, url)
        meta = head_file(http, url)
        plan_rows.append((
            src.source_id, period, url, target_path,
            meta["etag"], meta["length"], meta["last_modified"],
            meta["found"], meta["error"],
        ))

plan_schema = StructType([
    StructField("source_id",             StringType(),    False),
    StructField("period_start",          DateType(),      False),
    StructField("source_url",            StringType(),    False),
    StructField("target_path",           StringType(),    False),
    StructField("source_etag",           StringType(),    True),
    StructField("source_content_length", LongType(),      True),
    StructField("source_last_modified",  TimestampType(), True),
    StructField("found",                 BooleanType(),   False),
    StructField("head_error",            StringType(),    True),
])
spark.createDataFrame(plan_rows, schema=plan_schema).createOrReplaceTempView("plan")

spark.sql("""
MERGE INTO ctl_ingestion_file AS t
USING plan AS s
ON  t.source_id = s.source_id
AND t.period_start = s.period_start
WHEN MATCHED THEN UPDATE SET
    t.source_url            = s.source_url,
    t.target_path           = s.target_path,
    t.source_etag           = s.source_etag,
    t.source_content_length = s.source_content_length,
    t.source_last_modified  = s.source_last_modified,
    t.last_checked_ts       = current_timestamp(),
    t.last_status = CASE
        WHEN NOT s.found AND s.head_error IS NOT NULL THEN 'failed'
        WHEN NOT s.found                              THEN 'not_found'
        WHEN t.ingested_etag = s.source_etag          THEN 'ingested'
        ELSE 'pending'
    END,
    t.last_error = s.head_error
WHEN NOT MATCHED THEN INSERT (
    source_id, period_start, source_url, target_path,
    source_etag, source_content_length, source_last_modified,
    ingested_etag, last_checked_ts, last_ingested_ts, last_status, last_error
) VALUES (
    s.source_id, s.period_start, s.source_url, s.target_path,
    s.source_etag, s.source_content_length, s.source_last_modified,
    NULL, current_timestamp(), NULL,
    CASE
        WHEN NOT s.found AND s.head_error IS NOT NULL THEN 'failed'
        WHEN NOT s.found                              THEN 'not_found'
        ELSE 'pending'
    END,
    s.head_error
)
""")

print(f"{len(plan_rows)} arquivos verificados em {len(sources)} fontes (data de referência: {today_br}).")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# nb_ingest_plan — Célula 5: arquivos a baixar
# ============================================================
reload_flag = "true" if full_reload else "false"

to_download_df = spark.sql(f"""
    SELECT f.source_id,
           f.period_start,
           f.source_url,
           f.target_path,
           f.source_etag
    FROM ctl_ingestion_file   AS f
    JOIN ctl_ingestion_source AS s ON s.source_id = f.source_id
    WHERE s.is_active
      AND f.source_etag IS NOT NULL
      AND ({reload_flag} OR f.ingested_etag IS NULL OR f.ingested_etag <> f.source_etag)
    ORDER BY f.source_id, f.period_start
""")

rows = to_download_df.collect()
if max_files and max_files > 0:
    rows = rows[:max_files]

files_to_copy = []
for r in rows:
    folder, file_name = r.target_path.removeprefix("Files/").rsplit("/", 1)
    files_to_copy.append({
        "source_id": r.source_id,
        "period_start": r.period_start.isoformat(),
        "relative_url": urlparse(r.source_url).path.lstrip("/"),
        "sink_folder": folder,
        "file_name": file_name,
        "source_etag": r.source_etag,
    })

display(spark.sql("""
    SELECT source_id, last_status, COUNT(*) AS arquivos,
           ROUND(SUM(source_content_length) / 1024 / 1024, 1) AS mb
    FROM ctl_ingestion_file
    GROUP BY source_id, last_status
    ORDER BY source_id, last_status
"""))
print(f"A baixar nesta execução: {len(files_to_copy)} arquivo(s) | full_reload={full_reload} | max_files={max_files}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# nb_ingest_plan — Célula 6: devolve a lista ao pipeline
# (deve ser a última célula: exit() encerra a execução do notebook)
# ============================================================
notebookutils.notebook.exit(json.dumps(files_to_copy))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
