import argparse
import shutil
import subprocess
from pathlib import Path


def verificar_ffmpeg():
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg não encontrado. Instale o FFmpeg e adicione ao PATH do sistema."
        )


def remover_audio(video: str, saida: str):
    verificar_ffmpeg()

    video_path = Path(video).expanduser().resolve()
    saida_path = Path(saida).expanduser().resolve()

    if not video_path.exists():
        raise FileNotFoundError(f"Vídeo não encontrado: {video_path}")

    comando = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-c", "copy",
        "-an",
        str(saida_path),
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
            "Erro ao remover áudio do vídeo:\n"
            + processo.stderr[-3000:]
        )

    print(f"Vídeo sem áudio gerado em: {saida_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Gerar uma cópia do vídeo sem áudio."
    )

    parser.add_argument("--video", required=True, help="Caminho do vídeo de entrada.")
    parser.add_argument("--saida", required=True, help="Caminho do vídeo de saída sem áudio.")

    args = parser.parse_args()

    remover_audio(args.video, args.saida)


if __name__ == "__main__":
    main()
