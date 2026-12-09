with world as (
    select
        count(*) as total_rows,
        count(*) filter (where country = 'JP') as japan_rows,
        count(*) filter (where country <> 'JP') as other_country_rows,
        count(*) filter (where source_snapshot_id is null) as missing_snapshot_rows,
        min(source_snapshot_id) as first_snapshot,
        max(source_snapshot_id) as last_snapshot
    from {{ ref('world_places') }}
), japan as (
    select
        count(*) as rows,
        count(*) filter (where country is distinct from 'JP') as unexpected_rows
    from {{ ref('place') }}
), source as (
    select count(*) as total_rows
    from {{ ref('raw_place') }}
)
select world.*, japan.*, source.total_rows as source_rows
from world
cross join japan
cross join source
where world.total_rows <> source.total_rows
   or world.japan_rows = 0
   or world.other_country_rows = 0
   or world.missing_snapshot_rows <> 0
   or world.first_snapshot <> world.last_snapshot
   or world.japan_rows <> japan.rows
   or japan.unexpected_rows <> 0
