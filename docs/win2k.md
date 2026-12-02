# Windows 2000 のシェル

Windows 2000 Professional SP4（32 ビット）の ISO またはインストール済みの Windows フォルダを用意します。Linux のログインユーザーで、リポジトリのトップから実行します。

```sh
scripts/setup.sh --shell win2k --media localres/ja_win2000_pro_sp4.iso
```

メディアから Explorer、コントロール パネル、ログオン画面の素材、カーソル、フォント、サウンドを `.local/assets-win2k` に抽出します。専用の Wine は `.local/wine-install-win2k`、prefix は `.local/prefix-win2k` に作ります。セットアップ後、ログイン画面で **Windows 2000 Shell (Wine, X11)** を選びます。

`--greeter` を指定すると、LightDM が利用者の `msgina.dll` にあるダイアログ、文字列、画像から Windows 2000 のログオン画面を描画します。**オプション → セッション** で別のインストール済みシェルも選べます。LightDM がログイン前に素材を読めるよう、Win2k の素材だけを `/usr/local/share/win4wine/greeter/.local/win2k` に配置します。

コントロール パネルの「システム」は、利用者の `sysdm.cpl` を専用プロセスで開きます。「ネットワークとダイヤルアップ接続」は Win4Wine のネットワーク接続画面を開きます。両方の項目名、説明、アイコンはメディアから読みます。フォルダーの Web 表示には同じメディアの HTML エンジンとテンプレートを使います。

Win2k では `--wine-install` にこのチェックアウトの `win2k` プロファイルのビルドを指定できます。セットアップは記録されたパッチのダイジェストを確認します。共通ビルドとの取り違えをここで検出すると、Win2k 専用 API が足りない状態で prefix を作らずに済みます。

セッションの起動状況は `~/.local/state/win4wine/status.json`、セットアップ時のログは `.local/prefix-win2k.log` にあります。
