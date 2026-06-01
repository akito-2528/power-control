from winring_loader import WinRing0Speaker

with WinRing0Speaker() as sp:
    sp.play_tone(1000, 200)