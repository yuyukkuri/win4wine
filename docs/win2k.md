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

通知領域の Wi-Fi・Bluetooth、音量ミキサーと出力先の変更、タスクバーの固定は Win4Wine の拡張です。Win2k のセッション設定 `win2k-session.json` で `"win2k_tray": false` にすると、次回ログオンからこれらを無効にできます。「ネットワークとダイヤルアップ接続」はその場合もコンパネから開けます。XP の追加素材を使う場合はセットアップ時に `--xp-tray-media <XP の ISO>` を指定します。Win2k メディアだけでも利用できます。

Wi-Fi の一覧から無線の有効・無効を変更できます。音量アイコンはシングルクリックで全体音量、ダブルクリックでミキサーを開きます。出力先を変えると、同じカードのスピーカー・ヘッドホンの切り替えや、再生中のアプリの移動も行います。Bluetooth の右クリックメニューではアダプターごとの電源とペアリング済み機器の接続・切断を操作できます。新しい機器のペアリングは「Bluetooth の設定」から Blueman、KDE または GNOME の設定アプリで行います。Bluetooth の基本操作には BlueZ、Wi-Fi には NetworkManager、ミキサーには PulseAudio または PipeWire の PulseAudio 互換サービスが必要です。
