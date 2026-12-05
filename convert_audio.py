import os
import ffmpeg
from visual_data import audio_data, get_audio_bitrate

SUPPORTED_CODECS = {
    'mp3': {'name': 'MP3', 'codec': 'libmp3lame', 'default_container': 'mp3', 'type': 'lossy', 'algorithmic_latency': '30-50 ms', 'allowed_containers': ['mp3', 'm4a', 'ogg']},
    'flac': {'name': 'FLAC', 'codec': 'flac', 'default_container': 'flac', 'type': 'lossless', 'algorithmic_latency': '0 ms', 'allowed_containers': ['flac', 'm4a', 'ogg']},
    'opus': {'name': 'Opus', 'codec': 'libopus', 'default_container': 'ogg', 'type': 'lossy', 'algorithmic_latency': '5-26.5 ms', 'allowed_containers': ['ogg', 'm4a', 'mp3']},
    'wav': {'name': 'WAV', 'codec': 'pcm_s16le', 'default_container': 'wav', 'type': 'lossless', 'algorithmic_latency': '0 ms', 'allowed_containers': ['wav', 'mp3', 'flac', 'm4a', 'ogg']},
    'aac': {'name': 'AAC', 'codec': 'aac', 'default_container': 'm4a', 'type': 'lossy', 'algorithmic_latency': '100-200 ms', 'allowed_containers': ['m4a', 'mp3', 'ogg']},
    'wma': {'name': 'WMA', 'codec': 'wmav2', 'default_container': 'wma', 'type': 'lossy', 'algorithmic_latency': '40-100 ms', 'allowed_containers': ['wma', 'mp3']}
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

        if container not in cfg['allowed_containers']:
            continue

        codec_to_use = cfg['codec']
        file_type = cfg['type']

        # Fallbacks for cross-container compatibility
        if container == 'mp3' and codec_key != 'mp3':
            if codec_key in ['wav', 'flac']:
                codec_to_use = 'libmp3lame'
                file_type = 'lossy'
            elif codec_key == 'aac':
                codec_to_use = 'libmp3lame'
            elif codec_key == 'opus':
                codec_to_use = 'libmp3lame'
        elif container == 'm4a' and codec_key == 'opus':
            codec_to_use = 'aac' # M4A natively expects AAC
        elif container == 'ogg' and codec_key == 'aac':
            codec_to_use = 'libopus' # OGG container natively expects Opus/Vorbis

        output_name = f"{base_filename}_{codec_key}_output.{container}"
        output_path = os.path.join(output_folder, output_name)

        output_args = {'acodec': codec_to_use}
        if bitrate and file_type == 'lossy':
            output_args['audio_bitrate'] = f"{bitrate}k"
        if sample_rate:
            output_args['ar'] = sample_rate

        try:
            out = ffmpeg.output(stream, output_path, **output_args)
            out.run(capture_stdout=True, capture_stderr=True, overwrite_output=True)
        except ffmpeg.Error as e:
            print(f"FFmpeg conversion error for {codec_key} in .{container}: {e.stderr.decode() if e.stderr else e}")
            continue

        if not os.path.exists(output_path):
            continue

        output_size = os.path.getsize(output_path)
        file_size_kb = round(output_size / 1024, 2)
        savings_percent = round((1 - (output_size / original_size)) * 100, 1)
        if savings_percent < 0:
            savings_percent = 0.0

        audio_info = audio_data(output_path)
        display_bitrate = bitrate if (bitrate and file_type == 'lossy') else get_audio_bitrate(output_path)

        download_links.append({
            'format': container,
            'codec_key': codec_key,
            'codec_name': cfg['name'],
            'type': file_type,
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