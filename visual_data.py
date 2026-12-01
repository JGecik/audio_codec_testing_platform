import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
import subprocess
import os
import json


def get_audio_bitrate(file_path):
    print(f"DEBUG: Kontrolujem súbor pre bitrate: {file_path}, Existuje? {os.path.exists(file_path)}")

    if not os.path.exists(file_path):
        return "Neznámy"

    # 1. Pokus cez ffprobe
    try:
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", file_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        data = json.loads(result.stdout)

        if 'format' in data and 'bitrate' in data['format']:
            bitrate_bps = int(data['format']['bitrate'])
            return str(round(bitrate_bps / 1000))
    except Exception as e:
        print(f"DEBUG ffprobe zlyhal: {e}")

    # 2. Záložný matematický výpočet
    try:
        file_size_bytes = os.path.getsize(file_path)
        cmd_dur = [
            "ffprobe", "-v", "quiet",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", file_path
        ]
        res_dur = subprocess.run(cmd_dur, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        duration = float(res_dur.stdout.strip())

        if duration > 0:
            bitrate_kbps = (file_size_bytes * 8) / (duration * 1000)
            return str(round(bitrate_kbps))
    except Exception as e:
        print(f"DEBUG fallback výpočet zlyhal: {e}")

    return "Zas unknown"


def audio_data(file_path):
    y, sr = librosa.load(file_path, sr=None)

    duration = librosa.get_duration(y=y, sr=sr)
    bitrate = get_audio_bitrate(file_path)

    hop_length = max(len(y) // 400, 1)
    waveforms = [float(np.max(np.abs(y[i:i + hop_length]))) for i in range(0, len(y), hop_length)]

    max_val = max(waveforms) if waveforms else 1.0
    if max_val > 0:
        waveforms = [w / max_val for w in waveforms]

    plt.figure(figsize=(10, 3), facecolor='#111827')
    ax = plt.axes()
    ax.set_facecolor('#111827')

    D = librosa.stft(y)
    S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)

    librosa.display.specshow(S_db, sr=sr, x_axis='time', y_axis='log', cmap='coolwarm')

    plt.title('Spectogram', color='white', fontsize=10)
    plt.xlabel('Time (s)', color='#9ca3af', fontsize=8)
    plt.ylabel('Frequency (Hz)', color='#9ca3af', fontsize=8)
    ax.tick_params(colors='#9ca3af', labelsize=8)

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, facecolor=plt.gcf().get_facecolor(), edgecolor='none')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close()

    spectrogram_url = f"data:image/png;base64,{img_base64}"

    return {
        "duration": float(duration),
        "sample_rate": int(sr),
        "bitrate": bitrate,
        "waveforms": waveforms,
        "spectrogram": spectrogram_url
    }