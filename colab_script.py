# ==============================================================================
# AI動画ルーティン 1日分一括生成プログラム (Google Colab用)
# 目的: Googleの無料GPUを使って、24時間分のルーティン動画(24本)を一気に生成する
# ==============================================================================

import os
import time
import torch
from google.colab import drive
from diffusers import LTXPipeline
from diffusers.utils import export_to_video, load_image

# 1. Google Driveのマウント（動画の保存先・画像の読み込み先として使用）
print("📂 Google Driveを接続します。許可を求めるポップアップが出たら承認してください。")
drive.mount('/content/drive')

# Google Drive内の作業用フォルダを作成
WORK_DIR = "/content/drive/MyDrive/AI_Routine_Videos"
os.makedirs(WORK_DIR, exist_ok=True)

# 参照画像のパス（ご自身のDriveの同じ場所に画像をアップロードしてください）
IMAGE_PATH = f"{WORK_DIR}/reference_woman.jpg"

if not os.path.exists(IMAGE_PATH):
    print(f"⚠️ エラー: {IMAGE_PATH} に画像が見つかりません！")
    print("Google Driveを開き、「AI_Routine_Videos」フォルダ内に画像をアップロードしてから再実行してください。")
    raise FileNotFoundError("Image not found in Google Drive")

# 2. モデルの準備 (LTX-Video)
print("📦 AIモデル(LTX-Video)をダウンロード・セットアップ中... (初回は数分かかります)")
pipe = LTXPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.float16)
pipe = pipe.to("cuda") # 無料のT4 GPUを使用

# 3. 24時間分のルーティン・プロンプト定義
# ※働く女性の1日を24本の動画で表現します
ROUTINE_PROMPTS = {
    0: "A woman sleeping peacefully in a cozy bed, dark room with soft moonlight",
    1: "A woman sleeping deeply, dreaming, quiet night atmosphere",
    2: "A woman turning over in bed, comfortable night",
    3: "A woman fast asleep, peaceful breathing, dark bedroom",
    4: "A woman sleeping, early morning darkness outside",
    5: "A woman waking up slowly, early morning dim light",
    6: "A woman stretching in bed, morning sunlight streaming through the window, highly detailed",
    7: "A woman making breakfast in a modern kitchen, pouring coffee into a mug, morning routine",
    8: "A woman eating breakfast at a dining table, checking her smartphone, natural morning light",
    9: "A woman commuting to work, walking down a busy city street, stylish business casual, cinematic lighting",
    10: "A woman working at a modern office desk, typing on a laptop, focused expression",
    11: "A woman attending an online meeting on her laptop, talking and smiling",
    12: "A woman having lunch at an outdoor cafe terrace, eating a healthy salad, sunny day",
    13: "A woman reading documents at her desk, afternoon sunlight",
    14: "A woman in a business meeting, standing and pointing at a whiteboard, professional",
    15: "A woman taking a coffee break by the office window, looking outside, relaxed",
    16: "A woman working on a laptop, highly focused and productive, afternoon light",
    17: "A woman packing her bag to leave the office, end of workday",
    18: "A woman leaving the office, walking down a street during golden hour sunset",
    19: "A woman arriving at home, unlocking the door, relaxed expression, warm indoor lighting",
    20: "A woman cooking dinner in a cozy kitchen, chopping vegetables",
    21: "A woman eating dinner while watching TV in a dimly lit living room, comfortable",
    22: "A woman relaxing on a sofa, reading a book, warm lamp light",
    23: "A woman getting into bed, turning off the bedside lamp, ready to sleep"
}

print("🎬 24時間分の動画生成を開始します！")
reference_image = load_image(IMAGE_PATH)

for hour in range(24):
    prompt = ROUTINE_PROMPTS[hour]
    output_filename = f"{WORK_DIR}/routine_{hour:02d}00.mp4"
    
    # すでに生成済みの場合はスキップ（途中でエラーになっても再開可能にするため）
    if os.path.exists(output_filename):
        print(f"⏩ {hour}時台の動画はすでに存在するためスキップします。")
        continue
        
    print(f"\n[{hour:02d}:00] の動画を生成中... (プロンプト: {prompt})")
    
    try:
        # 動画生成（T4 GPUでメモリ不足にならないよう、フレーム数などを控えめに設定）
        # ※ ColabのT4 GPU (16GB) でImage-to-Videoを行うための設定
        video = pipe(
            prompt=prompt,
            image=reference_image,
            num_frames=25,       # 1秒弱の短い動画
            num_inference_steps=20, # 推論回数（少ないほど速いが画質低下）
        ).frames[0]
        
        # Google Driveに直接保存
        export_to_video(video, output_filename, fps=8)
        print(f"✅ 生成完了: {output_filename}")
        
    except Exception as e:
        print(f"❌ エラーが発生しました ({hour}時): {e}")
        print("一時的なメモリ不足の可能性があります。次の時間帯に進みます...")

print("\n🎉 すべての処理が完了しました！Google Driveの「AI_Routine_Videos」フォルダを確認してください。")
