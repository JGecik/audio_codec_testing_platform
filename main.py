import os
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from typing import List
import json
import traceback

from visual_data import audio_data, get_audio_bitrate
from convert_audio import convert_audio_file

app = FastAPI(title="Audio Codec Testing Platform")

UPLOAD_FOLDER = "converted_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def read_index():
    if os.path.exists("templates/webapp2.html"):
        with open("templates/webapp2.html", "r", encoding="utf-8") as f:
            return f.read()
    elif os.path.exists("webapp2.html"):
        with open("webapp2.html", "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Audio codec tester</h1><p>Webapp not found</p>"

@app.post("/convert")
async def convert_audio(
    file: UploadFile = File(...),
    codecs: List[str] = Form(default=["mp3", "flac", "opus", "wav"]),
    codec_params: str = Form(default="{}")
):
    try:
        ext = os.path.splitext(file.filename)[1].lower()
        lossy_extensions = ['.mp3', '.aac', '.ogg', '.wma', '.m4a', '.opus']

        if ext in lossy_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Conversion rejected: uploaded file is already lossy."
            )

        input_path = os.path.join(UPLOAD_FOLDER, file.filename)
        contents = await file.read()
        with open(input_path, "wb") as f:
            f.write(contents)

        base_name = os.path.splitext(file.filename)[0]

        try:
            params_dict = json.loads(codec_params)
        except Exception:
            params_dict = {}

        original_info = audio_data(input_path)
        original_size_kb = round(os.path.getsize(input_path) / 1024, 2)
        original_bitrate = get_audio_bitrate(input_path)

        download_links = convert_audio_file(
            input_path=input_path,
            output_folder=UPLOAD_FOLDER,
            base_filename=base_name,
            selected_codecs=codecs,
            codec_params=params_dict
        )

        return {
            "original": {
                "name": file.filename,
                "size_kb": original_size_kb,
                "duration": original_info["duration"],
                "sample_rate": original_info["sample_rate"],
                "bitrate": original_bitrate,
                "waveforms": original_info["waveforms"],
                "spectrogram": original_info["spectrogram"],
                "algorithmic_latency": "0 ms",
                "format": ext.lstrip('.'),
                "codec_key": "original",
                "codec_name": "Original",
                "type": "lossless",
                "savings_percent": 0.0,
                "url": f"/download/{file.filename}"
            },
            "links": download_links
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=filename)
    raise HTTPException(status_code=404, detail="File not found")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)