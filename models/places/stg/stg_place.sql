{# 日付を date に、位置を GEOMETRY にする。ほかの列は配布元の名前と値のまま #}

select
    * replace (
        cast(date_created as date) as date_created,
        cast(date_refreshed as date) as date_refreshed,
        cast(date_closed as date) as date_closed,
        st_geomfromwkb(geom) as geom
    )
from {{ ref('raw_place') }}
