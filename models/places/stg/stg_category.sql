{# カテゴリは配布元の名前と値のまま #}

select * from {{ ref('raw_category') }}
