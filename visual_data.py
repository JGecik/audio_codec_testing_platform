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
    if not os.path.exists(file_path):
        return "Unknown"

    try:
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", file_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        data = json.loads(result.stdout)

        if 'format' in data and 'bitrate' in data['format']:
            return str(round(int(data['format']['bitrate']) / 1000))
    except Exception:
        pass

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
            return str(round((file_size_bytes * 8) / (duration * 1000)))
    except Exception:
        pass

    return "Unknown"

def audio_data(file_path):
    y, sr = librosa.load(file_path, sr=22050, mono=True)
    duration = librosa.get_duration(y=y, sr=sr)
    bitrate = get_audio_bitrate(file_path)

    hop_length = max(len(y) // 400, 512)
    waveforms = [float(np.max(np.abs(y[i:i + hop_length]))) for i in range(0, len(y), hop_length)]

    max_val = max(waveforms) if waveforms else 1.0
    if max_val > 0:
        waveforms = [w / max_val for w in waveforms]

    spectrogram_url = generate_ffmpeg_spectrogram(file_path)

    return {
        "duration": float(duration),
        "sample_rate": int(sr),
        "bitrate": bitrate,
        "waveforms": waveforms,
        "spectrogram": spectrogram_url
    }

def generate_ffmpeg_spectrogram(file_path):
    temp_img = file_path + "_spec.png"
    try:
        cmd = [
            "ffmpeg", "-y", "-i", file_path,
            "-lavfi", "showspectrumpic=s=1200x500:mode=combined:color=intensity:scale=log",
            "-frames:v", "1", temp_img
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

        if os.path.exists(temp_img):
            with open(temp_img, "rb") as f:
                encoded = base64.b64encode(f.read()).decode('utf-8')
            os.remove(temp_img)
            return f"data:image/png;base64,{encoded}"
    except Exception:
        if os.path.exists(temp_img):
            os.remove(temp_img)

    plt.figure(figsize=(10, 4), facecolor='#111827')
    ax = plt.axes()
    ax.set_facecolor('#111827')
    y, sr = librosa.load(file_path, sr=22050, mono=True)
    D = librosa.stft(y, n_fft=2048, hop_length=512)
    S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
    librosa.display.specshow(S_db, sr=sr, hop_length=512, x_axis='time', y_axis='log', cmap='coolwarm')
    plt.title('Spectrogram Analysis', color='white', fontsize=10)
    plt.xlabel('Time (s)', color='#9ca3af', fontsize=9)
    plt.ylabel('Frequency (Hz)', color='#9ca3af', fontsize=9)
    ax.tick_params(colors='#9ca3af', labelsize=8)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, facecolor=plt.gcf().get_facecolor(), edgecolor='none')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close()
    return f"data:image/png;base64,{img_base64}"