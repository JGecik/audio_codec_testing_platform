# audio_codec_testing_platform
## Spustenie aplikácie

Pred spustením je potrebné mať nainštalovaný interpret jazyka Python (>= 3.9) a nástroj FFmpeg (s ffprobe). V koreňovom adresári projektu `audio_codec_testing_platform-main` je možné nainštalovať závislosti a spustiť server pomocou nástroja uv:

```bash
uv sync
uv run python main.py

pip install fastapi uvicorn python-multipart ffmpeg-python librosa matplotlib numpy scipy soundfile
python main.py

'''

Po spustení servera je aplikácia dostupná vo webovom prehliadači na adrese http://localhost:8000.
