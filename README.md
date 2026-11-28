# My Music Player（GitHub Actions 自動反映版）

`media/` フォルダに MP4 を入れて GitHub へプッシュ（またはアップロード）するだけで、
GitHub Actions が自動で `tracks.js` を生成し、GitHub Pages へ公開してくれる音楽プレイヤーです。

## ファイルの配置ルール（ファイル名を揃えるだけで自動連携）

- **音源（必須）**: `media/曲名.mp4`
  - サブフォルダを作るとフォルダ名が自動でジャンルになります（例：`media/ロック/曲名.mp4` → ジャンル「ロック」）
  - `media/` 直下に置いた曲のジャンルは「その他」になります
- **ジャケット画像（任意）**: `images/曲名.jpg`（`.png` / `.webp` も可）
- **歌詞（任意）**: `lyrics/曲名.txt`

## GitHub Pages の設定（初回のみ）

1. このフォルダの中身一式（`.github` フォルダを含む）を GitHub リポジトリ（Public）にアップロード／プッシュします。
2. リポジトリの **Settings** > **Pages** を開きます。
3. **Build and deployment** の **Source** を **`GitHub Actions`** に変更します。
4. **Actions** タブで `Build tracks and Deploy to GitHub Pages` が緑のチェックになれば公開完了です。

## PCローカルで動作確認したい場合

`media/` に MP4 を入れた状態で、フォルダ内で以下を実行するとローカルでも `tracks.js` が更新され、`index.html` で確認できます。

```bash
python generate_tracks.py
```
