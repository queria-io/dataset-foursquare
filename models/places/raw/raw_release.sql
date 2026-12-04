{# 場所のスナップショット ID と取得した時刻 (data/places/release.parquet)。1 行 #}

select * from read_parquet('data/places/release.parquet')
