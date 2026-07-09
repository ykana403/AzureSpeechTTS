# Codex Notes

## プロジェクトの目的

Azure AI Speech Text to Speech を使い、日本語テキストを高品質な音声ファイルとして保存する Windows 向けデスクトップアプリを作成する。

## 現在の完成度

約85%。主要なGUI機能、Azure連携、単体生成、行ごと一括生成、exe化設定、アイコン設定、GitHubへの初回アップロードは完了済み。

## 実装済み機能

- `customtkinter` による日本語GUI
- Azure Speech キー、リージョンの入力欄
- ユーザーごとの設定保存: `%APPDATA%\AzureSpeechTTS\.env`
- `.env` 読み込み
- テキスト入力欄の表示、非表示
- テキストファイル読み込み
- 音声モデル選択
- 話速、ピッチ、音量のスライダー調整
- MP3 / WAV 出力
- 単一音声ファイル生成
- 改行ごとの音声ファイル生成
- SSML生成
- REST API による Azure Speech TTS 呼び出し
- SSL証明書対策として `truststore` を利用
- 処理中のボタン無効化
- エラーダイアログ、完了ダイアログ
- Windows二重起動防止
- アプリアイコン設定
- PyInstaller用 `AzureSpeechTTS.spec`

## 未実装機能

- 複数テキストファイルを同時に読み込む機能
- 生成前の音声プレビュー再生
- 生成履歴
- ユーザー設定画面の分離
- 自動テスト
- CI/CD
- GitHub Releases へのexe配布

## 現在の課題

- `app.py` 内の一部コメントが文字化けしている可能性がある。
- 現在の実装は Azure Speech SDK ではなく REST API を使っている。
- OneDrive配下の `.git` が壊れやすく、通常のGit操作に失敗することがある。
- exeの単体配布では証明書、ネットワーク、会社PCのプロキシ設定に影響される可能性がある。
- 自動テストが未整備。

## 設計方針

- 初心者でも起動、設定、音声生成ができるシンプルなWindows GUIにする。
- APIキーはGit管理せず、環境変数またはユーザーごとの `.env` に保存する。
- Azureへ送る音声設定は SSML の `prosody` で表現する。
- GUIのフリーズを避けるため、音声生成は別スレッドで実行する。
- 配布時はexe化できるよう、アイコンなどのリソースは `icon/` に集約する。

## フォルダ構成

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
```

Git管理対象外の主なフォルダ:

- `.venv/`
- `.venv312/`
- `build/`
- `dist/`
- `distribute/`
- `release*/`
- `manual/`
- `github_upload/`
- `github_repo/`

## 使用ライブラリ

- `customtkinter`: GUI
- `python-dotenv`: `.env` 読み込み
- `requests`: Azure Speech REST API 呼び出し
- `truststore`: Windows証明書ストア利用

## API一覧

### Azure Speech Text to Speech REST API

エンドポイント形式:

```text
https://{region}.tts.speech.microsoft.com/cognitiveservices/v1
```

主なHTTPヘッダー:

- `Ocp-Apim-Subscription-Key`
- `Content-Type: application/ssml+xml`
- `X-Microsoft-OutputFormat`
- `User-Agent`

出力形式:

- MP3: `audio-24khz-160kbitrate-mono-mp3`
- WAV: `riff-24khz-16bit-mono-pcm`

## 環境変数一覧

- `AZURE_SPEECH_KEY`
- `AZURE_SPEECH_REGION`

値はこのファイルに書かないこと。

## 注意事項

- `.env` と実APIキーは絶対にGitHubへアップロードしない。
- 以前ユーザーがチャット上にキーを貼り付けているため、実運用前にAzure Portalでキーの再生成を推奨する。
- OneDrive配下ではGitの `.git` がロックまたはReparsePoint化して失敗することがある。安定運用するなら `C:\Projects\AzureSpeechTTS` などOneDrive外にcloneする。
- `github_repo/` は過去のアップロード用コピーであり、通常の開発本体はプロジェクト直下。
- exeはGitHubの通常コミットではなく、GitHub Releasesで配布するのが望ましい。

## 次回優先して行う作業

1. `app.py` の文字化けコメントを日本語UTF-8で修正する。
2. OneDrive外に正式なGit作業フォルダを作り、GitHubリポジトリと同期する。
3. READMEと管理ドキュメントをGitHubへpushする。
4. exe配布方法をGitHub Releasesへ整理する。

## Codexへ引き継ぐ内容

- GitHubリポジトリ: `https://github.com/ykana403/AzureSpeechTTS.git`
- 直近の初回pushは一時フォルダ `%TEMP%\AzureSpeechTTS_github_repo` から実施した。
- GitHub Desktop同梱Gitのパス例: `%LOCALAPPDATA%\GitHubDesktop\app-3.6.2\resources\app\git\cmd\git.exe`
- プロジェクト直下の `.git` は壊れている可能性があるため、安易に削除しない。削除や再初期化はユーザー確認後に行う。
- 実キーは `.env` にある可能性があるが、読まない、保存しない、アップロードしない。

## 今後の改善案

- Azure Speech SDKを使う版とREST API版のどちらを正式採用するか決める。
- 生成ファイル名のカスタマイズ機能を追加する。
- 行ごと生成時の進捗バーを追加する。
- プレビュー再生、停止ボタンを追加する。
- 設定保存先をUI上に表示する。
- PyInstallerビルド手順をPowerShellスクリプト化する。
- READMEにスクリーンショットを追加する。
