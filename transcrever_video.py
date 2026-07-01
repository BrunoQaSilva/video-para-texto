import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Optional

from faster_whisper import WhisperModel


def verificar_ffmpeg() -> None:
    """
    Verifica se o FFmpeg está disponível no PATH.
    """
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg não encontrado. Instale o FFmpeg e adicione ao PATH do sistema."
        )


def formatar_tempo_srt(segundos: float) -> str:
    """
    Converte segundos para o formato SRT: HH:MM:SS,mmm
    """
    if segundos < 0:
        segundos = 0

    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    seg = int(segundos % 60)
    milissegundos = int((segundos - int(segundos)) * 1000)

    return f"{horas:02}:{minutos:02}:{seg:02},{milissegundos:03}"


def extrair_audio(video: Path, audio_saida: Path) -> None:
    """
    Extrai áudio do vídeo em WAV mono 16kHz, formato adequado para transcrição.
    """
    comando = [
        "ffmpeg",
        "-y",
        "-i", str(video),
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        str(audio_saida),
    ]

    processo = subprocess.run(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if processo.returncode != 0:
        raise RuntimeError(
            "Erro ao extrair áudio com FFmpeg:\n"
            + processo.stderr[-3000:]
        )


def salvar_txt(segmentos: List[Dict], caminho: Path) -> None:
    texto = "\n".join(seg["text"].strip() for seg in segmentos if seg["text"].strip())
    caminho.write_text(texto, encoding="utf-8")


def salvar_srt(segmentos: List[Dict], caminho: Path) -> None:
    linhas = []

    for indice, seg in enumerate(segmentos, start=1):
        inicio = formatar_tempo_srt(seg["start"])
        fim = formatar_tempo_srt(seg["end"])
        texto = seg["text"].strip()

        linhas.append(str(indice))
        linhas.append(f"{inicio} --> {fim}")
        linhas.append(texto)
        linhas.append("")

    caminho.write_text("\n".join(linhas), encoding="utf-8")


def salvar_json(segmentos: List[Dict], caminho: Path) -> None:
    caminho.write_text(
        json.dumps(segmentos, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def transcrever_video(
    video: str,
    saida: str,
    modelo: str = "small",
    idioma: Optional[str] = None,
    device: str = "auto",
    compute_type: str = "auto",
) -> Dict[str, str]:
    """
    Transcreve um vídeo e salva TXT, SRT e JSON.

    Args:
        video: caminho do vídeo.
        saida: pasta de saída.
        modelo: tiny, base, small, medium, large-v3 etc.
        idioma: exemplo: pt, en, es. Se None, detecta automaticamente.
        device: auto, cpu ou cuda.
        compute_type: auto, int8, float16 etc.

    Returns:
        Dicionário com caminhos dos arquivos gerados.
    """
    verificar_ffmpeg()

    video_path = Path(video).expanduser().resolve()
    saida_path = Path(saida).expanduser().resolve()
    saida_path.mkdir(parents=True, exist_ok=True)

    if not video_path.exists():
        raise FileNotFoundError(f"Vídeo não encontrado: {video_path}")

    nome_base = video_path.stem

    txt_path = saida_path / f"{nome_base}_transcricao.txt"
    srt_path = saida_path / f"{nome_base}_legenda.srt"
    json_path = saida_path / f"{nome_base}_segmentos.json"

    with tempfile.TemporaryDirectory() as temp_dir:
        audio_path = Path(temp_dir) / "audio_extraido.wav"

        print("Extraindo áudio do vídeo...")
        extrair_audio(video_path, audio_path)

        print(f"Carregando modelo Whisper: {modelo}")
        whisper = WhisperModel(
            modelo,
            device=device,
            compute_type=compute_type,
        )

        print("Transcrevendo áudio...")
        segmentos_resultado, info = whisper.transcribe(
            str(audio_path),
            language=idioma,
            vad_filter=True,
            beam_size=5,
        )

        segmentos = []
        for seg in segmentos_resultado:
            segmentos.append({
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": seg.text.strip(),
            })

    salvar_txt(segmentos, txt_path)
    salvar_srt(segmentos, srt_path)
    salvar_json(segmentos, json_path)

    print("Transcrição concluída.")
    print(f"TXT:  {txt_path}")
    print(f"SRT:  {srt_path}")
    print(f"JSON: {json_path}")

    return {
        "txt": str(txt_path),
        "srt": str(srt_path),
        "json": str(json_path),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Converter vídeo em texto localmente usando faster-whisper."
    )

    parser.add_argument("--video", required=True, help="Caminho do vídeo de entrada.")
    parser.add_argument("--saida", required=True, help="Pasta onde os arquivos serão salvos.")
    parser.add_argument("--modelo", default="small", help="Modelo Whisper. Ex: tiny, base, small, medium, large-v3.")
    parser.add_argument("--idioma", default=None, help="Idioma do áudio. Ex: pt, en, es. Se vazio, detecta automático.")
    parser.add_argument("--device", default="auto", help="auto, cpu ou cuda.")
    parser.add_argument("--compute-type", default="auto", help="auto, int8, float16 etc.")

    args = parser.parse_args()

    transcrever_video(
        video=args.video,
        saida=args.saida,
        modelo=args.modelo,
        idioma=args.idioma,
        device=args.device,
        compute_type=args.compute_type,
    )


if __name__ == "__main__":
    main()
