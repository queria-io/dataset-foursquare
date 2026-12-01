{# 取得した時刻を timestamptz にする #}

select cast(retrieved_at as timestamptz) as retrieved_at
from {{ ref('raw_release') }}
