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

## Win4Wine の追加機能

通知領域の Wi-Fi・Bluetooth、音量ミキサーと出力先の変更、タスクバーの固定は Win4Wine の拡張です。Win2k のセッション設定 `win2k-session.json` で `"win2k_tray": false` にすると、次回ログオンからこれらを無効にできます。「ネットワークとダイヤルアップ接続」はその場合もコンパネから開けます。XP の追加素材を使う場合はセットアップ時に `--xp-tray-media <XP の ISO>` を指定します。Win2k メディアだけでも利用できます。

Wi-Fi の一覧から無線の有効・無効を変更できます。音量アイコンはシングルクリックで全体音量、ダブルクリックでミキサーを開きます。出力先を変えると、同じカードのスピーカー・ヘッドホンの切り替えや、再生中のアプリの移動も行います。Bluetooth の右クリックメニューではアダプターごとの電源とペアリング済み機器の接続・切断を操作できます。新しい機器のペアリングは「Bluetooth の設定」から Blueman、KDE または GNOME の設定アプリで行います。Bluetooth の基本操作には BlueZ、Wi-Fi には NetworkManager、ミキサーには PulseAudio または PipeWire の PulseAudio 互換サービスが必要です。

「Win4Wine 設定」からスナップを切り替えられます。ログオン画面の文言・太字・斜体や、登録済みの起動画面を変更するには `--system-settings` を指定してシステム設定ヘルパーを導入します。設定の変更には polkit で管理者認証が必要です。自動ログオンを許可できるのは本人の Win2k prefix に限り、LightDM の起動前に許可を再確認します。`greeter/install-settings.sh --remove` でこのヘルパーと Win4Wine が管理する自動ログオンを取り除けます。

## 起動・終了画面と音

Fedora の dracut・GRUB 構成では、標準の起動画面を `--plymouth` で導入できます。素材は利用者の Windows 2000 ISO のカーネルからインストール時に取り出します。**黒翼猫版のカーネルロード画面には、利用者が用意した黒翼猫の拡張コアが必要です。** WLU・EXE、または展開済みのカーネルを渡すと、インストーラがビットマップを抽出し、テーマと initramfs を更新します。

```sh
./scripts/setup.sh --shell win2k --media localres/media/ja_win2000_pro_sp4.iso --plymouth
./boot/install.sh --style blackwingcat --media localres/extended-core/Windows2000-KB979683-v14b-JPN.wlu
```

セットアップから黒翼猫版を直接選ぶ場合は `--blackwingcat-core <配布ファイル>` を指定します。起動時の出力モードは KMS ドライバーとモニターにも依存します。DP 接続で 3000×2000 のパネルに起動画面が映らなかった構成があり、この構成でのネイティブ解像度表示は未解決です。

Fedora Cloud などで起動メッセージだけが見える場合は、GRUB の起動項目でグラフィカル起動（`rhgb quiet`）が有効か、シリアルコンソールが優先されていないかを確認してください。テーマのインストールはコンソールの選択を保持します。

Fedora 44 の QEMU 標準 VGA（bochs）では、終了時に Xorg から Plymouth に切り替わる途中で、60 fps の録画に黒い画面が 3 フレーム残りました。同じ VM の virtio-vga ではこの区間の暗転は再現せず、録画末尾の電源断に伴う黒画面だけを確認しました。

起動・ログオフ音の通常再生はユーザーの PulseAudio または PipeWire の PulseAudio 互換サーバーを使います。`--shutdown-audio` は電源断・再起動の終了音に限り、選択済みサウンドカードへのアクセスを再生終了まで保持する追加サービスを導入します。PipeWire が終了音の再生中にカード全体を取り外さないよう、選択したカードの制御・PCM（録音端子を含む）・圧縮デバイスについて、現在の席が既に許可したアクセスを一時的に保持します。対象はそのユーザーだけのグループで、再生プロセスの終了、シャットダウンの取り消し、または6秒の上限で解除します。通常のログオフや起動音のために ALSA の権限を変更することはありません。

日本語版 SP4 の初期設定では「Windows の終了」のサウンドは「なし」です。終了音を使うには、コントロール パネルの「サウンドとマルチメディア」で、このイベントにメディアから導入された `Windows ログオフ.wav` を選びます。

Fedora で `boot/install.sh` を単独で使う場合は、`python3-pillow`、`7zip`、`cabextract`、`plymouth-plugin-script`、`plymouth-plugin-label`、`grubby`、`dracut` が必要です。終了音用サービスの単独導入には `acl` と `pulseaudio-utils` を使用します。
