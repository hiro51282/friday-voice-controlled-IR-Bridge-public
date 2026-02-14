import requests
import socket


class IRCommandSender:
    def __init__(self, host="esp32.local", timeout=2.0):
        self.host = host
        self.timeout = timeout
        self.esp_ip = None

    def _resolve_host(self):
        try:
            self.esp_ip = socket.gethostbyname(self.host)
            return True
        except socket.gaierror:
            self.esp_ip = None
            return False

    def _build_base_url(self):
        if not self.esp_ip:
            return None
        return f"http://{self.esp_ip}"

    def send_command(self, command):
        # 送信前に名前解決を試みる
        if not self.esp_ip:
            if not self._resolve_host():
                print("IRノードが見つかりません（mDNS解決失敗）")
                return False

        base_url = self._build_base_url()
        if not base_url:
            print("IRノードIP未取得")
            return False

        url = f"{base_url}{command}"

        try:
            response = requests.get(url, timeout=self.timeout)
            print(f"送信コマンド: {command}, レスポンス: {response.text}")
            return True
        except requests.RequestException as e:
            print(f"リクエストエラー: {e}")
            return False
