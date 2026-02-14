import time

LED_PIN = 21

try:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(LED_PIN, GPIO.OUT)
    GPIO_AVAILABLE = True
except Exception:
    GPIO_AVAILABLE = False


class LedNotice:
    def __init__(self):
        pass

    def _on(self):
        if GPIO_AVAILABLE:
            GPIO.output(LED_PIN, GPIO.HIGH)

    def _off(self):
        if GPIO_AVAILABLE:
            GPIO.output(LED_PIN, GPIO.LOW)

    def wait(self):
        self._on()

    def command_ok(self):
        self._on()
        time.sleep(0.2)
        self._off()
        time.sleep(0.3)
        self._on()
        time.sleep(1.0)
        self._off()

    def command_ng(self):
        for _ in range(3):
            self._on()
            time.sleep(0.1)
            self._off()
            time.sleep(0.05)

    def end(self):
        if GPIO_AVAILABLE:
            GPIO.cleanup()
