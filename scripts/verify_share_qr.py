"""Decode the generated QR PNGs with OpenCV and compare against the intended URLs.

Confirms the printed codes actually scan before they go to a printer.
"""
import sys
from pathlib import Path

try:
    import cv2
except ImportError:
    sys.exit("OpenCV is not installed; install opencv-python-headless to verify QR codes.")

TARGETS = {
    'collection': 'https://nevisan.in/',
    'checkout': 'https://nevisan.in/checkout/',
    'quiz': 'https://nevisan.in/quiz/',
    'compare': 'https://nevisan.in/compare/',
    'journal': 'https://nevisan.in/journal/',
    'bulk': 'https://nevisan.in/bulk/',
    'whatsapp': 'https://wa.me/919864245687?text=Hi%20Nevisan%2C%20I%27d%20like%20to%20order%20some%20tea.',
    'review': 'https://nevisan.in/reviews/',
}

ROOT = Path(__file__).resolve().parents[1] / 'share' / 'qr'
detector = cv2.QRCodeDetector()
failures = 0
for name, expected in TARGETS.items():
    image = cv2.imread(str(ROOT / f'{name}.png'))
    decoded, _, _ = detector.detectAndDecode(image)
    ok = decoded == expected
    failures += not ok
    print(('OK   ' if ok else 'FAIL ') + name + ': ' + (decoded or '(not decoded)'))
raise SystemExit(1 if failures else 0)
