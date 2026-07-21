import time
import os
import requests
import base64
from datetime import datetime, timezone, timedelta

# ==============================================================================
# AI動画 24時間ルーティン自動生成プログラム (Image-to-Video / GitHub Actions用)
# ==============================================================================

# 設定
API_URL = "https://api-inference.huggingface.co/models/Lightricks/LTX-Video"
HF_TOKEN = os.environ.get("HF_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}
IMAGE_PATH = "assets/reference_woman.jpg"
OUTPUT_DIR = "output_videos"

# 時間帯別のルーティン・プロンプト（働く女性）
# キーは時間(hour)、バリューはその時間帯のプロンプト
ROUTINE_PROMPTS = {
    6: "A woman waking up in a cozy bed, morning sunlight streaming through the window, stretching, natural lighting, highly detailed",
    7: "A woman making breakfast in a modern kitchen, pouring coffee into a mug, morning routine, soft lighting",
    8: "A woman eating breakfast at a dining table, checking her smartphone, natural morning light",
    9: "A woman commuting to work, walking down a busy city street, wearing stylish business casual clothes, cinematic lighting",
    10: "A woman working at a modern office desk, typing on a laptop, focused expression, bright office lighting",
    12: "A woman having lunch at an outdoor cafe terrace, eating a salad, sunny day, relaxed atmosphere",
    14: "A woman in a business meeting, standing and pointing at a whiteboard, professional office environment",
    16: "A woman working on a laptop at a desk, drinking coffee, focused and productive, afternoon light",
    18: "A woman leaving the office, walking down a street during golden hour sunset, beautiful sunset lighting",
    19: "A woman arriving at home, unlocking the door, relaxed expression, warm indoor lighting",
    20: "A woman relaxing on a sofa in a cozy living room, reading a book, warm lamp light",
    21: "A woman watching TV in a dimly lit living room, comfortable and relaxed",
    23: "A woman sleeping peacefully in a cozy bed, dark room with soft moonlight"
}

def get_current_prompt():
    """現在時刻（日本時間）に合わせて適切なプロンプトを取得する"""
    # GitHub ActionsはUTC(協定世界時)で動くため、日本時間(JST)に変換
    jst = timezone(timedelta(hours=9))
    now = datetime.now(jst)
    current_hour = now.hour
    
    # 現在時刻以下の最も近い時間帯のプロンプトを探す
    applicable_hour = max([h for h in ROUTINE_PROMPTS.keys() if h <= current_hour] or [23])
    base_prompt = ROUTINE_PROMPTS[applicable_hour]
    
    print(f"🕒 現在の日本時間: {now.strftime('%Y-%m-%d %H:%M:%S')} (時刻: {current_hour}時)")
    print(f"🎬 適用されるルーティン: {base_prompt}")
    
    return base_prompt

def image_to_base64(image_path):
    """画像をBase64形式に変換する"""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"参照画像が見つかりません: {image_path}")
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def generate_video_api(prompt, output_filename):
    """APIを使用して画像+プロンプトから動画を生成する"""
    if not HF_TOKEN:
        print("⚠️ エラー: HF_TOKEN環境変数が設定されていません。")
        return False
        
    try:
        base64_image = image_to_base64(IMAGE_PATH)
    except Exception as e:
        print(e)
        return False

    print(f"🚀 APIへリクエストを送信中...")
    
    # ※API側の仕様に合わせてペイロードの形式を調整してください。
    # LTX-VideoなどのI2V（Image-to-Video）に対応しているエンドポイントを想定
    payload = {
        "inputs": prompt,
        "image": base64_image, # I2V用の初期画像データ
        "parameters": {
            "num_inference_steps": 25,
            "num_frames": 24
        }
    }
    
    try:
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        session = requests.Session()
        # リトライ設定（DNSエラーなどの一時的なネットワークエラーに対して最大3回再試行）
        retries = Retry(total=3, backoff_factor=2, status_forcelist=[500, 502, 503, 504])
        session.mount('https://', HTTPAdapter(max_retries=retries))
        
        response = session.post(API_URL, headers=HEADERS, json=payload, timeout=600)
        
        if response.status_code == 200:
            with open(output_filename, 'wb') as f:
                f.write(response.content)
            print(f"✅ 生成成功: {output_filename}")
            return True
        elif response.status_code == 503:
            print("⏳ サーバー側でモデルをロード中です（503 Error）。後ほど再試行されます。")
        elif response.status_code == 429:
            print("⚠️ 無料APIのレート制限に達しました（429 Error）。1時間後の実行で回復しているか確認します。")
        else:
            print(f"❌ エラー ({response.status_code}): {response.text}")
            
    except Exception as e:
        print(f"❌ ネットワークエラー: {e}")
        print("💡 Hugging Face APIがGitHub Actionsからのアクセスを一時的にブロックしているか、名前解決エラーが発生しました。")
    
    return False

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # GitHub Actionsで1時間に1回実行される想定のため、ループさせずに1回だけ実行して終了する
    prompt = get_current_prompt()
    timestamp = int(time.time())
    output_file = os.path.join(OUTPUT_DIR, f"routine_video_{timestamp}.mp4")
    
    generate_video_api(prompt, output_file)

if __name__ == "__main__":
    main()
