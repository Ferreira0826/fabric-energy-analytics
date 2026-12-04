# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "warehouse": {
# META       "default_warehouse": "9977c1e4-c0ec-4bc1-ab80-58157edaf9a7",
# META       "known_warehouses": [
# META         {
# META           "id": "9977c1e4-c0ec-4bc1-ab80-58157edaf9a7",
# META           "type": "Lakewarehouse"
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

# ============================================================
# nb_ctl_setup — Célula 1: estrutura das tabelas de controle
# Lakehouse padrão: lh_bronze
# Idempotente: CREATE TABLE IF NOT EXISTS pode rodar N vezes
# ============================================================

spark.sql("""
CREATE TABLE IF NOT EXISTS ctl_ingestion_source (
    source_id               STRING  NOT NULL COMMENT 'Identificador do dataset (chave)',
    dataset_name            STRING  NOT NULL COMMENT 'Nome legível do dataset na fonte',
    url_template            STRING  NOT NULL COMMENT 'URL com {yyyy} e {MM} para substituir',
    file_format             STRING  NOT NULL COMMENT 'parquet | csv',
    read_options            STRING           COMMENT 'Opções de leitura em JSON (ex.: delimitador do CSV)',
    granularity             STRING  NOT NULL COMMENT 'month | year: um arquivo por mês ou por ano',
    start_period            DATE    NOT NULL COMMENT 'Início do recorte',
    target_folder           STRING  NOT NULL COMMENT 'Pasta de destino em Files/ do lh_bronze',
    is_active               BOOLEAN NOT NULL COMMENT 'Fonte habilitada para ingestão',
    created_ts              TIMESTAMP        COMMENT 'Criação do registro (UTC)',
    updated_ts              TIMESTAMP        COMMENT 'Última alteração do registro (UTC)'
)
USING DELTA
COMMENT 'Configuração das fontes de ingestão (metadata-driven)'
""")

spark.sql("""
CREATE TABLE IF NOT EXISTS ctl_ingestion_file (
    source_id               STRING  NOT NULL COMMENT 'FK para ctl_ingestion_source',
    period_start            DATE    NOT NULL COMMENT 'Primeiro dia do período do arquivo',
    source_url              STRING  NOT NULL COMMENT 'URL resolvida do arquivo',
    target_path             STRING  NOT NULL COMMENT 'Caminho de destino em Files/',
    source_etag             STRING           COMMENT 'ETag retornado pela fonte na última verificação',
    source_content_length   BIGINT           COMMENT 'Tamanho em bytes informado pela fonte',
    source_last_modified    TIMESTAMP        COMMENT 'Last-Modified informado pela fonte (UTC)',
    ingested_etag           STRING           COMMENT 'ETag do arquivo efetivamente gravado na Bronze',
    last_checked_ts         TIMESTAMP        COMMENT 'Última verificação de mudança (UTC)',
    last_ingested_ts        TIMESTAMP        COMMENT 'Última ingestão bem-sucedida (UTC)',
    last_status             STRING           COMMENT 'pending | ingested | failed | not_found',
    last_error              STRING           COMMENT 'Mensagem do último erro, se houver'
)
USING DELTA
COMMENT 'Estado de cada arquivo da fonte: base da carga incremental por ETag'
""")

print("Tabelas de controle prontas.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# Célula 2: carga da configuração das fontes via MERGE
# Rodar de novo ATUALIZA a configuração, nunca duplica
# ============================================================
import json
from datetime import date
from pyspark.sql.types import (
    StructType, StructField, StringType, DateType, BooleanType
)

seed_schema = StructType([
    StructField("source_id",     StringType(),  False),
    StructField("dataset_name",  StringType(),  False),
    StructField("url_template",  StringType(),  False),
    StructField("file_format",   StringType(),  False),
    StructField("read_options",  StringType(),  True),
    StructField("granularity",   StringType(),  False),
    StructField("start_period",  DateType(),    False),
    StructField("target_folder", StringType(),  False),
    StructField("is_active",     BooleanType(), False),
])

ONS_BASE = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"

seed_rows = [
    (
        "ons_generation",
        "Geração por Usina em Base Horária",
        f"{ONS_BASE}/geracao_usina_2_ho/GERACAO_USINA-2_{{yyyy}}_{{MM}}.parquet",
        "parquet",
        None,
        "month",
        date(2024, 1, 1),
        "Files/ons/generation",
        True,
    ),
    (
        "ons_load",
        "Curva de Carga Horária",
        f"{ONS_BASE}/curva-carga-ho/CURVA_CARGA_{{yyyy}}.csv",
        "csv",
        json.dumps({"sep": ";", "header": "true", "encoding": "UTF-8"}),
        "year",
        date(2024, 1, 1),
        "Files/ons/load",
        True,
    ),
]

seed_df = spark.createDataFrame(seed_rows, schema=seed_schema)
seed_df.createOrReplaceTempView("seed_source")

spark.sql("""
MERGE INTO ctl_ingestion_source AS t
USING seed_source AS s
ON t.source_id = s.source_id
WHEN MATCHED THEN UPDATE SET
    t.dataset_name  = s.dataset_name,
    t.url_template  = s.url_template,
    t.file_format   = s.file_format,
    t.read_options  = s.read_options,
    t.granularity   = s.granularity,
    t.start_period  = s.start_period,
    t.target_folder = s.target_folder,
    t.is_active     = s.is_active,
    t.updated_ts    = current_timestamp()
WHEN NOT MATCHED THEN INSERT (
    source_id, dataset_name, url_template, file_format, read_options,
    granularity, start_period, target_folder, is_active, created_ts, updated_ts
) VALUES (
    s.source_id, s.dataset_name, s.url_template, s.file_format, s.read_options,
    s.granularity, s.start_period, s.target_folder, s.is_active,
    current_timestamp(), current_timestamp()
)
""")

print("Configuração das fontes aplicada.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# Célula 3: validação
# ============================================================
display(spark.sql("""
    SELECT source_id, file_format, granularity, start_period,
           target_folder, read_options, is_active, created_ts, updated_ts
    FROM ctl_ingestion_source
    ORDER BY source_id
"""))

qtd = spark.table("ctl_ingestion_source").count()
assert qtd == 2, f"Esperado 2 fontes, encontrado {qtd}"
print(f"OK: {qtd} fontes configuradas.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================
# Célula 4: histórico de transações do Delta
# ============================================================
display(spark.sql("DESCRIBE HISTORY ctl_ingestion_source")
        .select("version", "timestamp", "operation", "operationMetrics"))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
