{# Foursquare OS Places のカテゴリ (data/places/category.parquet)。取得したままの形 #}

select * from read_parquet('data/places/category.parquet')
