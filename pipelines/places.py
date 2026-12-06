"""Foursquare OS Places から世界の場所とカテゴリを取得する。

配布元は Places Portal の Iceberg カタログ。トークン (FOURSQUARE_TOKEN) で読む。
列は配布元のスキーマのまま全部残し、型の付け直しと列の追加は dbt で行う。

出力:
- data/places/place_world.parquet（1行 = 1 場所）
- data/places/category.parquet（1行 = 1 カテゴリ。全カテゴリ）
- data/places/release.parquet（1行。場所のスナップショット ID と取得した時刻）

データソース: Foursquare OS Places
https://docs.foursquare.com/data-products/docs/access-fsq-os-places
"""

import logging
import os
from pathlib import Path

import duckdb

logger = logging.getLogger("pipelines")

# Places Portal の「Access Data」の DuckDB の手順と同じ接続先
CATALOG_ENDPOINT = "https://catalog.h3-hub.foursquare.com/iceberg"
WAREHOUSE = "places"
NAMESPACE = "datasets"

OUTPUT_DIR = Path("data/places")
MEMORY_LIMIT = "8GB"


def connect_catalog() -> duckdb.DuckDBPyConnection:
    token = os.environ.get("FOURSQUARE_TOKEN")
    if not token:
        raise SystemExit("FOURSQUARE_TOKEN is not set (Places Portal access token)")
    # GitHub ホステッドのランナー (16GB) で世界の全件を読んでも落ちないよう、使うメモリを抑える
    con = duckdb.connect(config={"memory_limit": MEMORY_LIMIT})
    for extension in ("httpfs", "iceberg"):
        con.install_extension(extension)
        con.load_extension(extension)
    con.execute("CREATE SECRET fsq (TYPE iceberg, TOKEN ?)", [token])
    con.execute(f"ATTACH '{WAREHOUSE}' AS fsq (TYPE iceberg, SECRET fsq, ENDPOINT '{CATALOG_ENDPOINT}')")
    return con


def copy(con: duckdb.DuckDBPyConnection, query: str, output: Path) -> int:
    return con.execute(f"COPY ({query}) TO '{output}' (FORMAT parquet, COMPRESSION zstd)").fetchone()[0]


def download_places() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    places = f"fsq.{NAMESPACE}.places_os"
    categories = f"fsq.{NAMESPACE}.categories_os"

    with connect_catalog() as con:
        (snapshot_id,) = con.execute(f"""
            SELECT (metadata::JSON ->> 'current-snapshot-id')::BIGINT
            FROM iceberg_load_table_response({places})
        """).fetchone()
        if snapshot_id is None or snapshot_id < 0:
            raise RuntimeError("places_os does not have a current Iceberg snapshot")

        # 読んだスナップショットと公開表に記録する ID を一致させる。
        rows = copy(
            con,
            f"SELECT * FROM {places} AT (VERSION => {snapshot_id})",
            OUTPUT_DIR / "place_world.parquet",
        )
        logger.info("places: %d rows (snapshot %d)", rows, snapshot_id)
        if rows == 0:
            raise RuntimeError("places_os is empty")

        logger.info("categories: %d rows", copy(con, f"SELECT * FROM {categories}", OUTPUT_DIR / "category.parquet"))
        copy(
            con,
            f"SELECT {snapshot_id}::BIGINT AS source_snapshot_id, current_timestamp AS retrieved_at",
            OUTPUT_DIR / "release.parquet",
        )
