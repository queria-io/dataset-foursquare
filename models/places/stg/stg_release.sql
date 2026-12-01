{# スナップショットの作成時刻を timestamptz にする #}

select
    snapshot_id,
    cast(committed_at as timestamptz) as committed_at
from {{ ref('raw_release') }}
