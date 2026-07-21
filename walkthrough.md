# Image-to-Video GitHub Actions のセットアップ完了 🚀

要求に沿って、1時間ごとに自動でルーティン動画を生成する仕組みを構築しました。
**「働く女性」**の1日のルーティンに合わせて、時間帯ごとに異なる指示（起床、通勤、オフィスワーク、リラックスタイムなど）が自動的に選ばれるようになっています。

## 💡 今後の手順 (Next Steps)

PCに負荷をかけずにGitHub上で24時間動かすためには、以下の手順でご自身のGitHubへアップロード（プッシュ）する必要があります。

### 1. 参照画像の保存
添付いただいた女性の画像を、今回の作業フォルダ（`ai-movie`）内に新しく作成した `assets` フォルダへコピーし、ファイル名を **`reference_woman.jpg`** に変更して保存してください。
※ `assets/reference_woman.jpg` という名前になっているか必ず確認してください。

### 2. GitHubへのプッシュ
ターミナルで以下のコマンドを実行し、GitHubのリポジトリへアップロードします。
※あらかじめご自身のGitHub上で空のリポジトリを作成しておいてください。

```bash
git commit -m "Initial commit for AI Video Bot"
git branch -M main
git remote add origin https://github.com/あなたのユーザー名/リポジトリ名.git
git push -u origin main
```

### 3. APIキー（Secrets）の設定
GitHubにコードが上がったら、Hugging FaceのAPIを動かすための設定を行います。
1. GitHubリポジトリの **[Settings]** > **[Secrets and variables]** > **[Actions]** を開きます。
2. **「New repository secret」** をクリックします。
3. Nameに `HF_TOKEN` 、Secretに **Hugging Faceのアクセストークン** を貼り付けて保存します。

---

> [!TIP]
> **動作確認について**
> 設定が完了すると、自動的に毎時0分に動画生成がスタートします。今すぐ試したい場合は、GitHubの **[Actions]** タブから「AI Routine Video Generator」を選び、**「Run workflow」**ボタンを押すことで強制的に実行させることができます。完成した動画は自動的に `output_videos/` フォルダに追加されていくため、ローカルのPCに `git pull` で引っ張ってくることが可能です。
