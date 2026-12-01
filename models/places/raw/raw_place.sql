{# Foursquare OS Places の日本の行 (data/places/place.parquet、pipelines/places.py が書く)。取得したままの形 #}

select * from read_parquet('data/places/place.parquet')
