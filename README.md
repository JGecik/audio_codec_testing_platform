# audio_codec_testing_platform
## Spustenie aplikácie

Pred spustením je potrebné mať nainštalovaný interpret jazyka Python (>= 3.9) a nástroj FFmpeg (s ffprobe). V koreňovom adresári projektu `audio_codec_testing_platform-main` je možné nainštalovať závislosti a spustiť server pomocou nástroja uv:

```bash
uv sync
uv run python main.py
