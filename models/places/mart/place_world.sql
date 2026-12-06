{# 配布元の全行。国コードが不明の行も残し、国で絞ると行グループを読み飛ばせるように並べる #}

select
    p.*,
    r.source_snapshot_id,
    r.retrieved_at
from {{ ref('stg_place') }} as p
cross join {{ ref('stg_release') }} as r
order by p.country
