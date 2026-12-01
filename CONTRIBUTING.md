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
