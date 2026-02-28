import requests
from playwright.sync_api import sync_playwright
import time

# --- 設定 ---
LINE_TOKEN = "L885TWUbLDdRpdYIYrlzk9w+Kx56QQWl61x9Y9RCpP6CtytzgGjKBMIzJyFwdLQ21d6YgHfr0kMRdisSj1seCcSg/fuQNLDAIZ6KE5gab35qW3bClUK5H77m7Y8NsMMuBp71wRa6nznt0ePCGokbcQdB04t89/1O/w1cDnyilFU="
USER_ID = "U28a339dc62866d2db23fbf8955fc3005"

TARGETS = ["カーメスト新高円寺", "コーシャハイム方南町ガーデン"]
URL = "https://jhomes.to-kousya.or.jp/search/jkknet/service/akiyaJyoukenRef"

def send_line(message):
    line_url = "https://api.line.me/v2/bot/message/push"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {LINE_TOKEN}"}
    data = {"to": USER_ID, "messages": [{"type": "text", "text": message}]}
    r = requests.post(line_url, headers=headers, json=data)
    print(f"LINE送信結果: {r.status_code}")

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)")
        page = context.new_page()
        
        print("JKK Netにアクセス中...")
        try:
            page.goto(URL, wait_until="networkidle", timeout=60000)
            
            # ページ内の全フレームから「杉並区」を探してチェック
            found_suginami = False
            for frame in page.frames:
                suginami_checkbox = frame.locator("input[type='checkbox'][value='15']") # 杉並区の値
                if suginami_checkbox.count() > 0:
                    suginami_checkbox.check()
                    frame.locator("text=検索する").first.click()
                    found_suginami = True
                    break
            
            if not found_suginami:
                # すでに検索結果画面（画像の状態）にいる場合の処理
                print("検索ボタンは見つかりませんでした（すでに結果画面の可能性があります）")
            
            time.sleep(3) # 読み込み待ち
            
            # 全フレームの内容を合算して判定
            full_content = ""
            for frame in page.frames:
                full_content += frame.content()
            
            # 物件名が含まれているかチェック
            found_list = [name for name in TARGETS if name in full_content]
            
            if found_list:
                msg = f"【JKK空き発見！】\n" + "\n".join(found_list) + f"\n\n予約はこちら: {URL}"
                send_line(msg)
                print(f"発見しました！通知済み: {found_list}")
            else:
                # 動作確認のため、この実行だけはLINEを送る設定にします
                send_line("JKK監視システム：チェック完了。現在、杉並区に対象物件の空きはありません。")
                print("現在、対象物件の空きはありません。")

        except Exception as e:
            print(f"エラー発生: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    main()
