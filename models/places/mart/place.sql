{# 日本の場所。配布元の全列に、メッシュコードと読んだスナップショットを足す。
   近い場所が同じ行グループに入るよう、ヒルベルト曲線の順に並べる #}

with release as (
    select * from {{ ref('stg_release') }}
)

select
    p.*,
    {{ jis_mesh1('p.longitude', 'p.latitude') }} as mesh1,
    {{ jis_mesh2('p.longitude', 'p.latitude') }} as mesh2,
    {{ jis_mesh3('p.longitude', 'p.latitude') }} as mesh3,
    r.snapshot_id,
    r.committed_at as snapshot_committed_at
from {{ ref('stg_place') }} as p
cross join release as r
order by st_hilbert(p.longitude, p.latitude, {'min_x': 122.0, 'min_y': 20.0, 'max_x': 154.5, 'max_y': 46.0}::box_2d)
