# sudo apt update
# sudo apt install pigpio python3-pigpio
# sudo systemctl enable pigpiod
# sudo systemctl start pigpiod

import pigpio
import time

# GPIOピン番号を指定 (例: GPIO 14)
IR_PIN = 14


# 家製協 (AEHA) フォーマットの定義
LEADER_PULSE = 3400  # リーダコードのパルス時間
LEADER_SPACE = 1700  # リーダコードのスペース時間
BIT_PULSE = 450  # データビットのパルス時間
BIT_0_SPACE = 375  # ビット0のスペース時間
BIT_1_SPACE = 1250  # ビット1のスペース時間
FRAME1_SIZE = 20
FRAME2_SIZE = 19

def judge_bit(pulse_duration, space_duration):
    ret = []
    if (
        pulse_duration >= BIT_PULSE - 100
        and pulse_duration <= BIT_PULSE + 100
        and space_duration >= BIT_0_SPACE - 100
        and space_duration <= BIT_0_SPACE + 100
    ):
        ret.append(0)  # ビット0
    elif (
        pulse_duration >= BIT_PULSE - 100
        and pulse_duration <= BIT_PULSE + 100
        and space_duration >= BIT_1_SPACE - 100
        and space_duration <= BIT_1_SPACE + 100
    ):
        ret.append(1)  # ビット1
    elif (
        pulse_duration >= BIT_PULSE - 100
        and pulse_duration <= BIT_PULSE + 100
        and space_duration >= 27500 - 7500
        and space_duration <= 27500 + 7500
    ):
        ret.append(0)
        ret.append("L")
    elif (
        pulse_duration >= 3500 - 400
        and pulse_duration <= 3500 + 400
        and space_duration >= 1500 - 200
        and space_duration <= 1500 + 200
    ):
        ret.append("D")
    else:
        ret.append(pulse_duration)
        ret.append(space_duration)
    return ret


def is_frame0(bit_data):
    if bit_data.count("D") == 0:
        return True
    else:
        return False


def is_frame1(bit_data):
    if bit_data.count("D") == 1:
        return True
    else:
        return False


def is_frame2(bit_data):
    if bit_data.count("D") == 2:
        return True
    else:
        return False


def comvert_to_bitdata(rawData):
    # ビットデータを保存するリスト
    bit_data = []
    buffer = []

    frame1_count = 0
    frame2_count = 0

    index = 0
    # #LSB→MSBでチェックサムを算出するため8bitで反転が正解
    # データビットの解析
    while index < len(rawData) - 1:
        pulse_duration = rawData[index]
        space_duration = rawData[index + 1]
        for i in judge_bit(pulse_duration, space_duration):
            if is_frame0(bit_data):
                bit_data.append(i)
            elif is_frame1(bit_data):
                buffer.append(i)
                if len(buffer) == 8:
                    for b in reversed(buffer):
                        bit_data.append(b)
                    buffer = []
                    frame1_count += 1
                elif frame1_count >= FRAME1_SIZE:
                    bit_data.append(i)
                    buffer = []
            elif is_frame2(bit_data):
                buffer.append(i)
                if len(buffer) == 8:
                    for b in reversed(buffer):
                        bit_data.append(b)
                    buffer = []
                    frame2_count += 1
                elif frame2_count >= FRAME2_SIZE:
                    bit_data.append(i)
                    buffer = []

        # 次のパルスとスペースを参照
        index += 2

    return bit_data


# #ビットデータを8ビット単位に分割する
def split_bits(bits):
    split_data = []
    buffer = []

    for bit in bits:
        buffer.append(bit)

        # 'L' の次に 'D' が来た場合、これまでのビットを処理して新しいビットに分ける
        if len(buffer) >= 2 and buffer[-2] == "L" and buffer[-1] == "D":
            split_data.append("".join(map(str, buffer[:-2])))  # 'LD' 以外を追加
            split_data.append("LD")  # 'LD' 自体を追加
            buffer = []  # バッファをリセット

        # ８ビットに達したら、それを追加してバッファをリセット
        if len(buffer) == 8:
            split_data.append("".join(map(str, buffer)))
            buffer = []

    # 最後に4ビットに満たない場合は0で埋めて追加
    if len(buffer) > 0:
        while len(buffer) < 8:
            buffer.append(0)
        split_data.append("".join(map(str, buffer)))

    return "\n".join(split_data)  # 改行で縦に表示する


# #16進データに変換
def convert_to_hex(bits):
    byte_data = []
    buffer = []

    for bit in bits:
        buffer.append(bit)

        # 'L'の次に'D'が来たらバッファをリセットして新しいバイトに
        if len(buffer) >= 2 and buffer[-2] == "L" and buffer[-1] == "D":
            # 'L', 'D'を扱い、これまでのバッファを処理して16進数に変換
            byte_data.append("".join(map(str, buffer[:-2])))
            byte_data.append("LD")  # 'LD'自体を追加
            buffer = []

        # バッファが8ビットに達したら、バイトに変換して追加
        if len(buffer) == 8:
            hex_value = "".join(map(str, buffer))
            byte_data.append(format(int(hex_value, 2), "02X"))
            buffer = []

    # 最後に4ビットに満たない場合、0で埋めてバイトに変換
    if len(buffer) > 0:
        while len(buffer) < 8:
            buffer.append(0)
        hex_value = "".join(map(str, buffer))
        byte_data.append(format(int(hex_value, 2), "02X"))

    return byte_data

raw_data = []  # 空のリストとして初期化
is_receiving = False  # 初期状態をFalseに設定

def ir_callback(gpio, level, tick):
    global last_tick, is_receiving

    # 最初の信号が来たときに受信フラグをセット
    if not is_receiving:
        is_receiving = True
        raw_data.clear()  # 新しい信号の受信に備えてリセット

    if level == 1 or level == 0:
        if last_tick is not None:
            pulse_length = pigpio.tickDiff(last_tick, tick)
            raw_data.append(pulse_length)
        last_tick = tick


def main():
    global last_tick, is_receiving
    last_tick = None
    pi = pigpio.pi()
    if not pi.connected:
        print("pigpioに接続できません")
        return

    try:
        # IR_PINを監視
        pi.set_mode(IR_PIN, pigpio.INPUT)
        pi.callback(IR_PIN, pigpio.EITHER_EDGE, ir_callback)

        print(
            "赤外線信号を常に受信待機しています。停止するには Ctrl+C を押してください。"
        )
        print(
            "Ctrl+Shift+P Set Fixed Dimentions:colmn=5000,row=blank enter"
        )
        while True:
            time.sleep(5)

            # 信号が受信されたら生データを出力し、フラグをリセット
            if is_receiving:
                print("len     :" , len(raw_data))
                print("受信した赤外線の生データ:")
                print(raw_data)
                if len(raw_data) == 643 :
                    print("DAIKINフォーマット:")
                    bit_data = []
                if raw_data[0] > 600:
                    del raw_data[0]
                    bit_data = comvert_to_bitdata(raw_data)
                    print("Byte data: ", convert_to_hex(bit_data))
                    # with open("bitdata.txt", "a") as o:
                    #     print("Bit  data: ", split_bits(bit_data), file=o)
                    #     print("Byte data: ", convert_to_hex(bit_data), file=o)
                elif len(raw_data) == 644 :
                    print("DAIKINフォーマット(スペースあり):")
                    bit_data = []
                    raw_dataTemp = raw_data[1:]
                    bit_data = comvert_to_bitdata(raw_dataTemp)
                    print("Byte data: ", convert_to_hex(bit_data))
                    # with open("bitdata.txt", "a") as o:
                    #     print("Bit  data: ", split_bits(bit_data), file=o)
                    #     print("Byte data: ", convert_to_hex(bit_data), file=o)
                else:
                    print("不明フォーマット:")

                is_receiving = False  # 受信完了後にフラグをリセット
                raw_data.clear()  # 次の受信に備えてデータをクリア

    except KeyboardInterrupt:
        print("\nプログラムを終了します。")

    finally:
        # pigpioを終了
        pi.stop()


if __name__ == "__main__":
    main()
