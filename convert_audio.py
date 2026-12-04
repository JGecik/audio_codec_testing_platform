import os
import ffmpeg
from visual_data import audio_data, get_audio_bitrate

SUPPORTED_CODECS = {
    'mp3': {'name': 'MP3', 'codec': 'libmp3lame', 'default_container': 'mp3', 'type': 'lossy', 'algorithmic_latency': '30-50 ms'},
    'flac': {'name': 'FLAC', 'codec': 'flac', 'default_container': 'flac', 'type': 'lossless', 'algorithmic_latency': '0 ms'},
    'opus': {'name': 'Opus', 'codec': 'libopus', 'default_container': 'ogg', 'type': 'lossy', 'algorithmic_latency': '5-26.5 ms'},
    'wav': {'name': 'WAV', 'codec': 'pcm_s16le', 'default_container': 'wav', 'type': 'lossless', 'algorithmic_latency': '0 ms'},
    'aac': {'name': 'AAC', 'codec': 'aac', 'default_container': 'm4a', 'type': 'lossy', 'algorithmic_latency': '100-200 ms'},
    'wma': {'name': 'WMA', 'codec': 'wmav2', 'default_container': 'wma', 'type': 'lossy', 'algorithmic_latency': '40-100 ms'}
}

def convert_audio_file(input_path, output_folder, base_filename, selected_codecs, codec_params=None):
    if codec_params is None:
        codec_params = {}

    stream = ffmpeg.input(input_path)
    original_size = os.path.getsize(input_path)
    download_links = []

    for codec_key in selected_codecs:
        if codec_key not in SUPPORTED_CODECS:
            continue

        cfg = SUPPORTED_CODECS[codec_key]
        params = codec_params.get(codec_key, {})
        container = params.get('container', cfg['default_container'])
        bitrate = params.get('bitrate', None)
        sample_rate = params.get('sample_rate', None)

        output_name = f"{base_filename}_{codec_key}_output.{container}"
        output_path = os.path.join(output_folder, output_name)

        output_args = {'acodec': cfg['codec']}
        if bitrate and cfg['type'] == 'lossy':
            output_args['audio_bitrate'] = f"{bitrate}k"
        if sample_rate:
            output_args['ar'] = sample_rate

        try:
            out = ffmpeg.output(stream, output_path, **output_args)
            out.run(capture_stdout=True, capture_stderr=True, overwrite_output=True)
        except ffmpeg.Error:
            continue

        if not os.path.exists(output_path):
            continue

        output_size = os.path.getsize(output_path)
        file_size_kb = round(output_size / 1024, 2)
        savings_percent = round((1 - (output_size / original_size)) * 100, 1)
        if savings_percent < 0:
            savings_percent = 0.0

        audio_info = audio_data(output_path)
        display_bitrate = bitrate if (bitrate and cfg['type'] == 'lossy') else get_audio_bitrate(output_path)

        download_links.append({
            'format': container,
            'codec_key': codec_key,
            'codec_name': cfg['name'],
            'type': cfg['type'],
            'url': f"/download/{output_name}",
            'filename': output_name,
            'waveforms': audio_info['waveforms'],
            'spectrogram': audio_info['spectrogram'],
            'duration': audio_info['duration'],
            'sample_rate': audio_info['sample_rate'],
            'size_kb': file_size_kb,
            'savings_percent': savings_percent,
            'bitrate': display_bitrate,
            'algorithmic_latency': cfg['algorithmic_latency']
        })

    return download_links