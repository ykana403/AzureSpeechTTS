# Azure AI Speech TTS デスクトップアプリ

Windows 向けの Python 製 TTS アプリです。Azure AI Speech を使い、入力した日本語テキストを MP3 または WAV の音声ファイルとして保存できます。

## 1. インストール方法

Python 3.11 または 3.12 をインストールしてください。

> Python 3.14 では `azure-cognitiveservices-speech` の対応パッケージが見つからない場合があります。Windows では Python 3.12 の利用を推奨します。

```powershell
py -3.12 --version
```

仮想環境を作成して有効化します。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

必要なライブラリをインストールします。

```powershell
pip install -r requirements.txt
```

## 2. .env の設定方法

`.env.example` をコピーして `.env` を作成します。

```powershell
Copy-Item .env.example .env
```

作成した `.env` を開き、Azure Speech のキーとリージョンを設定します。

```env
AZURE_SPEECH_KEY=your_actual_key_here
AZURE_SPEECH_REGION=japaneast
```

## 3. Azure Speech のキーとリージョンの入力方法

Azure Portal で Azure AI Speech リソースを作成し、リソース画面の「キーとエンドポイント」から次の値を確認します。

- `AZURE_SPEECH_KEY`: キー 1 またはキー 2
- `AZURE_SPEECH_REGION`: リージョン名。東日本の場合は `japaneast`

`.env` の `your_actual_key_here` を実際のキーに置き換えてください。

## 4. 起動方法

仮想環境を有効化した状態で、次のコマンドを実行します。

```powershell
python app.py
```

## 5. 使い方

1. 読み上げたいテキストを入力します。
2. テキストファイルを使う場合は「テキストファイル読込」から `.txt` ファイルを選択します。
3. 音声モデルを選択します。
4. 話速、ピッチ、音量を調整します。
5. 保存形式として `mp3` または `wav` を選択します。
6. 「保存先選択」から保存するファイル名を指定します。
7. 「音声生成」を押します。
8. 生成が完了すると、指定した場所に音声ファイルが保存されます。

## 6. 商用利用時の注意

商用利用する場合は、Microsoft Azure の利用規約、Azure AI Speech の価格、ライセンス、音声モデルの利用条件を必ず確認してください。

## 動作確認手順

1. `py -3.12 --version` で Python 3.12 が使えることを確認します。
2. `py -3.12 -m venv .venv` で仮想環境を作成します。
3. `.\.venv\Scripts\Activate.ps1` で仮想環境を有効化します。
4. `pip install -r requirements.txt` で依存ライブラリをインストールします。
5. `Copy-Item .env.example .env` で `.env` を作成します。
6. `.env` に Azure Speech のキーとリージョンを設定します。
7. `python app.py` でアプリを起動します。
8. テキスト欄に `こんにちは。Azure AI Speech の動作確認です。` と入力します。
9. テキストファイル読込を確認する場合は、`.txt` ファイルを作成して「テキストファイル読込」から選択します。
10. 音声モデル、話速、ピッチ、音量、保存形式を選択します。
11. 保存先を選び、「音声生成」を押します。
12. 完了メッセージが表示され、指定した MP3 または WAV ファイルが再生できることを確認します。
