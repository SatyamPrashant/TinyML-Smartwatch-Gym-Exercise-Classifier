"""
Companion Audio Bridge for Smartwatch Gym Classifier
Connects to 'GymWatch_S3' over Bluetooth Low Energy (BLE) and speaks
each detected exercise aloud via Windows System.Speech (zero COM conflicts).

Run:
  python speaker_bridge.py
"""

import asyncio
import queue
import subprocess
import threading
from bleak import BleakClient, BleakScanner

DEVICE_NAME = "GymWatch_S3"
CHAR_UUID   = "19B10001-E8F2-537E-4F6C-D104768A1214"

SPEECH_MAP = {
    "bicep_curls":    "Bicep curls",
    "jumping_jacks":  "Jumping jacks",
    "shoulder_press": "Shoulder press",
    "squats":         "Squats",
    "rest":           "Resting",
}

speech_queue = queue.Queue()


def tts_worker():
    while True:
        phrase = speech_queue.get()
        if phrase is None:
            break
        # Drain older queued phrases so audio always stays live
        while not speech_queue.empty():
            try:
                nxt = speech_queue.get_nowait()
                if nxt is None:
                    return
                phrase = nxt
            except queue.Empty:
                break
        print(f"[AUDIO] Speaking: {phrase}")
        ps_cmd = (
            "Add-Type -AssemblyName System.Speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{phrase}')"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


last_spoken_label = None


def on_notify(_sender, data: bytearray):
    global last_spoken_label
    raw = data.decode("utf-8", errors="ignore").strip()
    label = raw.split(":", 1)[0]
    if label != last_spoken_label:
        last_spoken_label = label
        phrase = SPEECH_MAP.get(label, label.replace("_", " "))
        speech_queue.put(phrase)


async def main():
    threading.Thread(target=tts_worker, daemon=True).start()
    print(f"Scanning for '{DEVICE_NAME}' over BLE...")
    device = await BleakScanner.find_device_by_name(DEVICE_NAME, timeout=15.0)
    if not device:
        print("Watch not found! Make sure the watch is powered on and laptop Bluetooth is ON.")
        return

    print(f"Connected to {device.name} ({device.address})")
    speech_queue.put("Smartwatch connected")

    async with BleakClient(device) as client:
        await client.start_notify(CHAR_UUID, on_notify)
        print("Listening for exercise predictions... (Press Ctrl+C to quit)")
        while client.is_connected:
            await asyncio.sleep(0.5)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")
