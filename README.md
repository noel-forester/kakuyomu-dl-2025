# カクヨム小説ダウンローダー

カクヨムの投稿小説を青空文庫形式でダウンロードするツールです。

## 特徴

- ルビ対応
- 傍点対応
- 青空文庫形式での出力
- 現行の(2025/8地点)カクヨムサイトに対応
- Cursor使用

## 使用方法

### Python版（推奨）

```bash
# 依存関係をインストール
pip install -r requirements.txt

# 作品をダウンロード
python kakuyomu-dl.py https://kakuyomu.jp/works/????????????????????

# 出力ファイル名を指定
python kakuyomu-dl.py https://kakuyomu.jp/works/???????????????????? -o my_novel.txt
```

### Perl版（レガシー）

```bash
# 作品をダウンロード
perl kakuyomu-dl.pl https://kakuyomu.jp/works/16817330652495155185 > output.txt
```

## 必要な環境

- Python 3.6以上
- requests
- beautifulsoup4
- lxml


## 注意事項

- サーバーに負荷をかけないよう、のんびりアクセスします
- 著作権を尊重し、個人利用のみでご利用ください
- 商用利用は禁止されています

## ライセンス

GPLv2

