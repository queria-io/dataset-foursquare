{# 日本の場所。配布元の全列に、メッシュコードと取得した時刻を足す。
   近い場所が同じ行グループに入るよう、ヒルベルト曲線の順に並べる #}

with release as (
    select * from {{ ref('stg_release') }}
)

select
    p.* rename (locality as city_and_county, region as prefecture),
    {{ jis_mesh1('p.longitude', 'p.latitude') }} as mesh_80km_code,
    {{ jis_mesh2('p.longitude', 'p.latitude') }} as mesh_10km_code,
    {{ jis_mesh3('p.longitude', 'p.latitude') }} as mesh_1km_code,
    r.retrieved_at
from {{ ref('stg_place') }} as p
cross join release as r
where p.country = 'JP'
order by st_hilbert(p.longitude, p.latitude, {'min_x': 122.0, 'min_y': 20.0, 'max_x': 154.5, 'max_y': 46.0}::box_2d)
