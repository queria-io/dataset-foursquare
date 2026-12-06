# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

## ビルド

配布元の Iceberg カタログは Places Portal（https://places.foursquare.com）で発行したトークンで読みます。環境変数 `FOURSQUARE_TOKEN` に入れてから実行します。

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
FOURSQUARE_TOKEN=... scripts/build.sh   # fdl checkout → python main.py → fdl commit
```

毎月 GitHub Actions の Apply が実行され、最新のリリースを取り込みます。トークンはリポジトリのシークレット `FOURSQUARE_TOKEN` に置きます。

Apply は世界の場所を Parquet に取得し、公開用の Parquet を別に書きます。実行中は、両方のファイルと並べ替えに使う一時領域を同時に置けるディスク容量が要ります。

## トークンの差し替え

Places Portal のトークンは最長 1 か月で切れます。作り直したら、シークレット `FOURSQUARE_TOKEN` と、リポジトリ変数 `FOURSQUARE_TOKEN_EXPIRES`（期限の日付、YYYY-MM-DD）を更新します。期限の 5 日前から、Token expiry のワークフローが Discord に知らせます。
