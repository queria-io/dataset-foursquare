{# 読んだ places テーブルのスナップショット (data/places/release.parquet)。1 行 #}

select * from read_parquet('data/places/release.parquet')
