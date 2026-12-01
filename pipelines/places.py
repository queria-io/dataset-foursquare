"""Foursquare OS Places から日本の場所とカテゴリを取り出す。

配布元は Places Portal の Iceberg カタログ。トークン (FOURSQUARE_TOKEN) で読む。
列は配布元のスキーマのまま全部残し、型の付け直しと列の追加は dbt で行う。

出力:
- data/places/place.parquet（1行 = 1 場所。country が JP の行）
- data/places/category.parquet（1行 = 1 カテゴリ。全カテゴリ）
- data/places/release.parquet（1行。読んだテーブルのスナップショット）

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
WAREHOUSE = os.environ.get("FOURSQUARE_WAREHOUSE", "")
NAMESPACE = os.environ.get("FOURSQUARE_NAMESPACE", "")

OUTPUT_DIR = Path("data/places")


def connect_catalog() -> duckdb.DuckDBPyConnection:
    token = os.environ.get("FOURSQUARE_TOKEN")
    if not token:
        raise SystemExit("FOURSQUARE_TOKEN is not set (Places Portal access token)")
    con = duckdb.connect()
    for extension in ("httpfs", "iceberg"):
        con.install_extension(extension)
        con.load_extension(extension)
    con.execute("CREATE SECRET fsq (TYPE iceberg, TOKEN ?)", [token])
    con.execute(f"ATTACH '{WAREHOUSE}' AS fsq (TYPE iceberg, SECRET fsq, ENDPOINT '{CATALOG_ENDPOINT}')")
    return con


def copy(con: duckdb.DuckDBPyConnection, query: str, output: Path) -> int:
    con.execute(f"COPY ({query}) TO '{output}' (FORMAT parquet, COMPRESSION zstd)")
    return con.execute(f"SELECT count(*) FROM '{output}'").fetchone()[0]


def download_places() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    con = connect_catalog()
    places = f"fsq.{NAMESPACE}.places_os"
    categories = f"fsq.{NAMESPACE}.categories_os"

    rows = copy(con, f"SELECT * FROM {places} WHERE country = 'JP'", OUTPUT_DIR / "place.parquet")
    logger.info("places: %d rows", rows)
    if rows == 0:
        raise RuntimeError("no place in Japan")

    logger.info("categories: %d rows", copy(con, f"SELECT * FROM {categories}", OUTPUT_DIR / "category.parquet"))

    # どのスナップショットを読んだかを残す。配布元は月 1 回、テーブルを新しいリリースで置き換える
    copy(
        con,
        f"SELECT snapshot_id, timestamp_ms AS committed_at FROM iceberg_snapshots({places}) "
        "ORDER BY timestamp_ms DESC LIMIT 1",
        OUTPUT_DIR / "release.parquet",
    )
