{# Foursquare のカテゴリの一覧。place の fsq_category_ids がこの表の category_id を指す #}

select * from {{ ref('stg_category') }}
order by category_id
