# Video para Texto Local

Sistema local em Python para converter vídeos em texto usando transcrição automática de fala.

Ele:
- Extrai o áudio do vídeo com FFmpeg.
- Transcreve as falas localmente usando `faster-whisper`.
- Gera arquivos `.txt`, `.srt` e `.json`.
- Possui modo terminal e interface gráfica simples com Tkinter.
- Não usa API externa para transcrever. O modelo é baixado na primeira execução e depois fica salvo em cache.

---

## 1. Requisitos

### Python
Recomendado: Python 3.10 ou superior.

### FFmpeg
O FFmpeg precisa estar instalado e acessível pelo terminal.

#### Windows
Baixe em:

https://www.gyan.dev/ffmpeg/builds/

Depois adicione a pasta `bin` do FFmpeg no PATH do Windows.

Para testar:

```bash
ffmpeg -version
```

Se aparecer a versão, está correto.

---

## 2. Instalação

Entre na pasta do projeto:

```bash
cd video_para_texto_local
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

---

## 3. Rodar pela interface gráfica

```bash
python app_gui.py
```

Na tela:
1. Selecione o vídeo.
2. Escolha a pasta de saída.
3. Escolha o modelo.
4. Clique em "Transcrever vídeo".

---

## 4. Rodar pelo terminal

Exemplo básico:

```bash
python transcrever_video.py --video "C:\caminho\video.mp4" --saida "C:\caminho\saida"
```

Escolhendo modelo:

```bash
python transcrever_video.py --video "video.mp4" --saida "saida" --modelo small
```

Informando idioma português:

```bash
python transcrever_video.py --video "video.mp4" --saida "saida" --modelo small --idioma pt
```

---

## 5. Modelos disponíveis

Modelos comuns:

- `tiny`: mais rápido, menor precisão.
- `base`: rápido, precisão razoável.
- `small`: bom equilíbrio.
- `medium`: melhor precisão, mais pesado.
- `large-v3`: alta precisão, exige mais máquina.

Para notebook comum, comece com:

```bash
--modelo small
```

Se ficar lento, use:

```bash
--modelo base
```

---

## 6. Saídas geradas

Para um vídeo chamado:

```text
meu_video.mp4
```

O sistema gera:

```text
meu_video_transcricao.txt
meu_video_legenda.srt
meu_video_segmentos.json
```

---

## 7. Observações importantes

Este sistema não remove o áudio original do vídeo. Ele extrai as falas e transforma em texto.

Se você quiser também gerar uma cópia do vídeo sem áudio, use:

```bash
python remover_audio_video.py --video "video.mp4" --saida "video_sem_audio.mp4"
```

---

## 8. Estrutura do projeto

```text
video_para_texto_local/
│
├── app_gui.py
├── transcrever_video.py
├── remover_audio_video.py
├── requirements.txt
└── README.md
```
