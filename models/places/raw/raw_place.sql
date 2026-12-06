{# Foursquare OS Places の全世界の行。pipelines/places.py が配布元の列のまま書く #}

select * from read_parquet('data/places/place_world.parquet')
