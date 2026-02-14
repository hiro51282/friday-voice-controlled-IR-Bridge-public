# Friday – Voice Controlled IR Bridge

ローカル音声認識を用いた IR 制御ブリッジ実験。

本プロジェクトは Raspberry Pi 上で動作し、
音声入力を IR ノード（Karen）へ橋渡しすることを目的としています。

製品用途ではなく、層分離と構造検証のための実験コードです。

---

## 目的

- Vosk を用いたローカル音声認識の検証
- 音声コマンド → IR 制御への変換実験
- クラウド非依存のローカル完結型制御

---

## アーキテクチャ

```

Microphone
↓
Vosk Speech Recognition
↓
Command Mapping
↓
HTTP Request
↓
Karen (ESP32 IR Node)

````

Friday は入力層、
Karen は物理層として分離しています。

---

## 実行環境

- Raspberry Pi
- Python 3.11+
- PortAudio
- Vosk 日本語モデル

---

## セットアップ

### 1. OS依存パッケージ

```bash
sudo apt install portaudio19-dev python3-dev build-essential
````

### 2. 仮想環境

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Vosk モデル取得

```bash
mkdir vosk
cd vosk
wget https://alphacephei.com/vosk/models/vosk-model-small-ja-0.22.zip
unzip vosk-model-small-ja-0.22.zip
```

---

## 実行

```bash
python main.py
```

---

## LED通知について

GPIO が利用可能な Raspberry Pi 環境では、
音声認識結果に応じて LED で通知します。

GPIO が利用できない環境では自動的に無効化されます。

---

## 制約

* 自然言語解析は行っていません
* 高度な状態管理は未実装
* LAN内での IR ノード接続を前提としています

---

## 関連プロジェクト

* Karen – ESP32 IR Experimental Node

---

## ライセンス

MIT License
