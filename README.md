# Azure AI Speech TTS Desktop App

## プロジェクト概要

Azure AI Speech の Text to Speech を使い、日本語テキストを MP3 または WAV の音声ファイルとして保存する Windows 向けデスクトップアプリです。

GUI は `customtkinter` で作成し、Azure Speech の REST API へ SSML を送信して音声を生成します。

## アプリの目的

短い文章を手入力してすぐ音声化する用途と、テキストファイルを読み込んで行ごとに音声ファイルを一括生成する用途の両方に対応します。

## 主な機能

- Azure Speech キーとリージョンの入力、保存
- 複数行テキスト入力欄の表示、非表示
- テキストファイルの読み込み
- 改行ごとの音声ファイル一括生成
- 音声モデル選択
- 話速、ピッチ、音量の調整
- 保存形式選択: `mp3` / `wav`
- 保存先ファイル、保存先フォルダの選択
- 処理中表示、エラー表示、生成完了メッセージ
- Windows の二重起動防止
- アプリアイコン設定

## 使用技術・ライブラリ

- Python 3.11 以上
- customtkinter
- python-dotenv
- requests
- truststore
- Azure AI Speech Text to Speech REST API
- PyInstaller

## 動作環境

- Windows 10 / Windows 11
- Python 3.11 以上
- Azure AI Speech リソース
- インターネット接続

## インストール方法

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Python 3.12 がない場合は、Python 3.11 以上で仮想環境を作成してください。

## 起動方法

```powershell
python app.py
```

exe を作成する場合:

```powershell
pyinstaller AzureSpeechTTS.spec
```

## ディレクトリ構成

```text
.
├─ app.py
├─ README.md
├─ codex_notes.md
├─ development_log.md
├─ TODO.md
├─ requirements.txt
├─ .env.example
├─ .gitignore
├─ AzureSpeechTTS.spec
├─ create_manual_pptx.py
└─ icon/
   ├─ AzureSpeechTTS.ico
   ├─ AzureSpeechTTS_32.png
   ├─ AzureSpeechTTS_96.png
   ├─ AzureSpeechTTS_256.png
   └─ TTS_transparent_style_icon_2.png
```

ローカル環境には `build/`、`dist/`、`distribute/`、`.venv/`、`.env` などが作成される場合があります。これらはGit管理対象外です。

## 必要な環境変数

`.env.example` を `.env` にコピーし、値を設定してください。

```env
AZURE_SPEECH_KEY=
AZURE_SPEECH_REGION=
```

`AZURE_SPEECH_KEY` には Azure Portal の Speech リソースで確認できるキーを設定します。`AZURE_SPEECH_REGION` にはリソースのリージョン名を設定します。

## 使い方

1. アプリを起動します。
2. Azure Speech キーとリージョンを入力します。
3. 必要に応じて「設定を保存」を押します。
4. 「テキスト入力」を押して文章を入力するか、「テキストファイル読込」から `.txt` ファイルを読み込みます。
5. 音声モデル、保存形式、話速、ピッチ、音量を選択します。
6. 1つの音声ファイルを作る場合は保存先ファイルを選び、「音声生成」を押します。
7. 行ごとに音声ファイルを作る場合は保存フォルダを選び、「行ごと音声生成」を押します。

## 今後の予定

- exe配布手順の整理
- GitHub Releases への配布ファイル登録
- Azure Speech SDK 版への移行検討
- 複数テキストファイルの一括読み込み
- 音声プレビュー再生機能
- 設定画面の分離
- 自動テストの追加

## 注意事項

APIキーや `.env` はGitHubへアップロードしないでください。商用利用する場合は、Microsoft Azure の利用規約、料金、音声モデルの利用条件を必ず確認してください。
