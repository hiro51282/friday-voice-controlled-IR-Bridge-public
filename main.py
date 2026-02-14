from led_notice import LedNotice
from home_automation import HomeAutomation
from read_properties import ReadProperties
import os
global led_notice
led_notice = LedNotice()

# スクリプトのディレクトリを基準にした絶対パスを取得
global script_dir
script_dir = os.path.dirname(os.path.abspath(__file__))
global model_path
model_path = os.path.join(script_dir, "vosk/vosk-model-small-ja-0.22")
global property_path
property_path = os.path.join(script_dir, "code.property")

if not os.path.exists(model_path):
    print(f"モデルパスが見つかりません: {model_path}")
    exit(1)
if not os.path.exists(property_path):
    print(f"プロパティパスが見つかりません: {property_path}")
    exit(1)

if __name__ == "__main__":
    properties = ReadProperties()
    properties.read(property_path)
    automation = HomeAutomation(properties)
    automation.run()
    led_notice.end()
