select
    cast(source_snapshot_id as bigint) as source_snapshot_id,
    cast(retrieved_at as timestamptz) as retrieved_at
from {{ ref('raw_release') }}
