from speech_recognizer import SpeechRecognizer
from ir_command_sender import IRCommandSender
import re

wake_up = False


class HomeAutomation:
    def __init__(self, _props):
        from main import led_notice
        self.led_notice = led_notice
        global count_dic
        count_dic = {
            "いち": 1,
            "に": 2,
            "さん": 3,
            "よん": 4,
            "ご": 5,
            "ろく": 6,
        }

        word_list = [
            "フライデー",
            "テレビ",
            "エアコン",
            "リビング",
            "ダイニング",
            "ライト",
            "ボリューム",
            "上げて",
            "下げて",
            "つけて",
            "消して",
            "サブメニュー",
            "入力",
            "切替",
            "録画",
            "リスト",
            "番組",
            "戻る",
            "終了",
            "上",
            "左",
            "下",
            "右",
            "1",
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8",
            "9",
            "10",
            "11",
            "12",
            "チャンネル",
            "メニュー",
            "黄色",
            "再生",
            "一時",
            "停止",
            "少し",
            "進む",
            "タイマー",
            "お好み",
            "明るく",
            "暗く",
            "ミニ",
            "フル",
            "イン",
            "アウト",
            "いち",
            "に",
            "さん",
            "よん",
            "ご",
            "ろく",
        ]
        model_path = "./vosk/vosk-model-small-ja-0.22"
        self.props = _props.get_codelist()
        self.recognizer = SpeechRecognizer(model_path, word_list)
        self.ir_sender = IRCommandSender()

    def run(self):
        print("音声認識を開始しました。マイクに話しかけてください。")
        try:
            while True:
                result = self.recognizer.recognize()
                if result:
                    print(f"認識結果: {result}")
                    self.handle_command(result)
        except KeyboardInterrupt:
            print("音声認識を終了します")
        finally:
            self.recognizer.close()

    def handle_command(self, command):
        global wake_up
        if "フライデー 停止" == command:
            raise KeyboardInterrupt  
        
        if "フライデー" in command:
            wake_up = True
            print("ウェイクアップワードが認識されました。コマンドをどうぞ。")
            self.led_notice.wait()
        elif wake_up:

            # 回数の抽出
            for com in command.split():
                if com in count_dic:
                    count = count_dic[com]
                    command = command.replace(com + " ", "")
                    command = command.replace(" " + com, "")
                    break
                else:
                    count = 1  # 指定がなければ1回

            if command in self.props:

                print("コマンドを認識しました。")
                print("method is " + self.props[command].method)
                print("format is " + self.props[command].format)
                print("code   is " + self.props[command].code)
                print("count  is " + str(count))
                success = True

                if "nec" == self.props[command].format:
                    for _ in range(count):
                        result = self.ir_sender.send_command(
                            "/IR_NEC?code=" + self.props[command].code
                        )
                        if not result:
                            success = False

                elif "daikin" == self.props[command].format:
                    for _ in range(count):
                        result = self.ir_sender.send_command(
                            "/IR_AIR_DAIKIN?code=0x41B6659A"
                        )
                        if not result:
                            success = False

                elif "unknown" == self.props[command].format:
                    for _ in range(count):
                        result = self.ir_sender.send_command(
                            "/IR_UNKNOWN?data=" + self.props[command].code
                        )
                        if not result:
                            success = False

                if success:
                    self.led_notice.command_ok()
                else:
                    self.led_notice.command_ng()

                wake_up = False
            else:
                print("コマンドが認識できなかった:" + command)
                self.led_notice.command_ng()
                wake_up = False
        else:
            print("ウェイクアップワードが認識できなかった:" + command)
            wake_up = False
