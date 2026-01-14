import sys
import requests
from PyQt6.QtWidgets import QApplication, QWidget, QLabel
from PyQt6.QtCore import Qt, QTimer

CRYPTO_LIST = ["bitcoin", "ethereum", "monero", "solana"]
SHORT_NAMES = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "monero": "XMR"}
KUCOIN_SYMBOLS = {
    "bitcoin": "BTC-USDT",
    "ethereum": "ETH-USDT",
    "solana": "SOL-USDT",
    "monero": "XMR-USDT"
}

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080

class CryptoOverlay(QWidget):
    def __init__(self):
        super().__init__()

        # Frameless, always-on-top, transparent, click-through
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.setGeometry(0, 20, 400, 30)

        self.labels = []
        self.last_prices = {crypto: 0.0 for crypto in CRYPTO_LIST}

        for crypto in CRYPTO_LIST:
            label = QLabel(self)
            label.setStyleSheet("color: white; font-size: 10pt;")
            label.setText(f"{SHORT_NAMES[crypto]}: --")
            label.adjustSize()
            self.labels.append(label)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_prices)
        self.timer.start(5000)

        self.update_prices()

    def update_prices(self):
        x_offset = 0
        spacing = 15
        for i, crypto in enumerate(CRYPTO_LIST):
            symbol = KUCOIN_SYMBOLS[crypto]
            url = f"https://api.kucoin.com/api/v1/market/orderbook/level1?symbol={symbol}"
            try:
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                data = response.json()
                price = float(data["data"]["price"])
                self.last_prices[crypto] = price
                self.labels[i].setText(f"{SHORT_NAMES[crypto]}: ${price:,.0f}")
            except Exception:
                # Keep last known price if API fails
                price = self.last_prices[crypto]
                self.labels[i].setText(f"{SHORT_NAMES[crypto]}: ${price:,.0f}")

            self.labels[i].adjustSize()
            self.labels[i].move(x_offset, 0)
            x_offset += self.labels[i].width() + spacing

        # Move overlay to top-right
        total_width = x_offset - spacing
        self.move(SCREEN_WIDTH - total_width - 2, 0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    overlay = CryptoOverlay()
    overlay.show()
    sys.exit(app.exec())
