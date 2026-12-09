{# 日付を date に、位置を GEOMETRY にし、列名を公開する名前に付け替える。ほかの列は配布元の名前と値のまま #}

with typed as (
    select
        * replace (
            cast(date_created as date) as date_created,
            cast(date_refreshed as date) as date_refreshed,
            cast(date_closed as date) as date_closed,
            st_geomfromwkb(geom) as geom
        )
    from {{ ref('raw_place') }}
)

select * rename (
    geom as geometry,
    address as full_address,
    postcode as postal_code,
    tel as phone,
    date_created as created_date,
    date_refreshed as refreshed_date,
    date_closed as closed_date
)
from typed
