# Foursquare OS Places

[Foursquare OS Places](https://opensource.foursquare.com/os-places/) の世界の場所を SQL で集計・地図表示できるデータセットです。毎月、配布元の最新スナップショットを取得し、世界の場所と日本の場所のテーブルを作ります。

配布元の全列を持ちます。作成日（`created_date`）・最終確認日（`refreshed_date`）・閉店日（`closed_date`）・未確認の印（`unresolved_flags`）・電話番号・Web サイト・メールアドレス・SNS のアカウントも含みます。日本のテーブルには、位置から求めた JIS X 0410 のメッシュコード（`mesh_80km_code` / `mesh_10km_code` / `mesh_1km_code`）もあります。

## 出典と利用条件

出典: Foursquare Labs, Inc.「Foursquare OS Places」

ライセンスは [Apache License 2.0](http://www.apache.org/licenses/LICENSE-2.0) です。次の [NOTICE](https://opensource.foursquare.com/places-notice-txt/) が適用されます。

```text
© 2026 Foursquare Labs, Inc. All rights reserved.
The Foursquare OS Places dataset (the "Data") is licensed under the Apache License, Version 2.0 (the "License"). You may not use, modify, or distribute the Data except in compliance with the License.
As set forth more fully in the License, if you use, modify, or distribute the Data, you must: provide recipients with a copy of the License; if applicable, include prominent notices to the extent you've changed the Data; preserve attribution to Foursquare, including preserving the full content of this NOTICE.txt file.
You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0. Unless required by applicable law or agreed to in writing, the Data distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.
```

Queria による変更の通知: Queria は日付と位置の型を変換し、行を並べ替え、取得時刻を追加しました。世界のテーブルには配布元のスナップショット ID を、日本のテーブルには国コードが JP の行とメッシュコードを載せています。

## テーブル

| テーブル | 内容 |
| --- | --- |
| `places.place` | 日本の場所。1 行が 1 か所。配布元の全列とメッシュコード |
| `places.world_places` | 日本を含む世界の場所。1 行が 1 か所。配布元の全列とスナップショット ID |
| `places.categories` | Foursquare のカテゴリ。1 行が 1 カテゴリ、最大 6 段の階層 |

世界のテーブルを使うときは `country` で国を絞れます。国コードや営業状況が分からない行も残しています。

## 閉店と品質の印

閉店した場所も行として残っています。`closed_date` が入っている行は、配布元が閉店・廃止と判定した場所です。

`unresolved_flags` は、利用者の報告で付き、配布元がまだ裏付けていない印です。値は `closed`（閉店）、`duplicate`（重複）、`delete`（削除すべき）、`privatevenue`（私的な場所）、`inappropriate`（不適切）、`doesnt_exist`（存在しない）です。

```sql
-- 営業中で、1 年以内に確認された場所
select fsq_place_id, name, fsq_category_labels, refreshed_date
from foursquare.places.place
where closed_date is null
  and refreshed_date >= current_date - interval 365 day
```

## Overture Maps との関係

Overture Maps の places は Foursquare OS Places の一部を取り込んでいます。Overture の Foursquare 由来の行（`sources` の `dataset` が Foursquare の行）の `record_id` は、この表の `fsq_place_id` と同じ値です。Overture の行に作成日・閉店日・印を付けるときは、この 2 つの列で結合してください。

## 出典の URL

各行の `placemaker_url` は、その場所を Foursquare の Placemaker のページで開く URL です。

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
