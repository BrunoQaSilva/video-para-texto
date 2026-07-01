import threading
import traceback
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from transcrever_video import transcrever_video


class AppTranscricao:
    def __init__(self, root):
        self.root = root
        self.root.title("Video para Texto Local")
        self.root.geometry("700x430")
        self.root.resizable(False, False)

        self.video_var = tk.StringVar()
        self.saida_var = tk.StringVar()
        self.modelo_var = tk.StringVar(value="small")
        self.idioma_var = tk.StringVar(value="pt")
        self.device_var = tk.StringVar(value="auto")

        self.criar_interface()

    def criar_interface(self):
        padding = {"padx": 12, "pady": 8}

        titulo = ttk.Label(
            self.root,
            text="Converter vídeo em texto",
            font=("Segoe UI", 16, "bold")
        )
        titulo.pack(anchor="w", padx=12, pady=(14, 4))

        subtitulo = ttk.Label(
            self.root,
            text="Transcrição local usando Whisper. Gera TXT, SRT e JSON.",
            font=("Segoe UI", 10)
        )
        subtitulo.pack(anchor="w", padx=12, pady=(0, 10))

        frame = ttk.Frame(self.root)
        frame.pack(fill="x", **padding)

        ttk.Label(frame, text="Vídeo:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.video_var, width=72).grid(row=1, column=0, sticky="w")
        ttk.Button(frame, text="Selecionar", command=self.selecionar_video).grid(row=1, column=1, padx=8)

        ttk.Label(frame, text="Pasta de saída:").grid(row=2, column=0, sticky="w", pady=(12, 0))
        ttk.Entry(frame, textvariable=self.saida_var, width=72).grid(row=3, column=0, sticky="w")
        ttk.Button(frame, text="Selecionar", command=self.selecionar_saida).grid(row=3, column=1, padx=8)

        opcoes = ttk.Frame(self.root)
        opcoes.pack(fill="x", **padding)

        ttk.Label(opcoes, text="Modelo:").grid(row=0, column=0, sticky="w")
        ttk.Combobox(
            opcoes,
            textvariable=self.modelo_var,
            values=["tiny", "base", "small", "medium", "large-v3"],
            width=15,
            state="readonly"
        ).grid(row=1, column=0, sticky="w", padx=(0, 18))

        ttk.Label(opcoes, text="Idioma:").grid(row=0, column=1, sticky="w")
        ttk.Combobox(
            opcoes,
            textvariable=self.idioma_var,
            values=["pt", "en", "es", "auto"],
            width=15,
            state="readonly"
        ).grid(row=1, column=1, sticky="w", padx=(0, 18))

        ttk.Label(opcoes, text="Device:").grid(row=0, column=2, sticky="w")
        ttk.Combobox(
            opcoes,
            textvariable=self.device_var,
            values=["auto", "cpu", "cuda"],
            width=15,
            state="readonly"
        ).grid(row=1, column=2, sticky="w")

        self.botao = ttk.Button(
            self.root,
            text="Transcrever vídeo",
            command=self.iniciar_transcricao
        )
        self.botao.pack(anchor="w", padx=12, pady=10)

        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(fill="x", padx=12, pady=(0, 8))

        ttk.Label(self.root, text="Log:").pack(anchor="w", padx=12)

        self.log = tk.Text(self.root, height=9, width=85)
        self.log.pack(padx=12, pady=(4, 10))

    def selecionar_video(self):
        caminho = filedialog.askopenfilename(
            title="Selecione um vídeo",
            filetypes=[
                ("Vídeos", "*.mp4 *.mkv *.mov *.avi *.webm *.m4v"),
                ("Todos os arquivos", "*.*"),
            ]
        )
        if caminho:
            self.video_var.set(caminho)
            if not self.saida_var.get():
                self.saida_var.set(str(Path(caminho).parent))

    def selecionar_saida(self):
        caminho = filedialog.askdirectory(title="Selecione a pasta de saída")
        if caminho:
            self.saida_var.set(caminho)

    def escrever_log(self, mensagem):
        self.log.insert("end", mensagem + "\n")
        self.log.see("end")
        self.root.update_idletasks()

    def iniciar_transcricao(self):
        video = self.video_var.get().strip()
        saida = self.saida_var.get().strip()

        if not video:
            messagebox.showwarning("Atenção", "Selecione um vídeo.")
            return

        if not saida:
            messagebox.showwarning("Atenção", "Selecione uma pasta de saída.")
            return

        self.botao.config(state="disabled")
        self.progress.start(10)
        self.log.delete("1.0", "end")
        self.escrever_log("Iniciando transcrição...")

        thread = threading.Thread(target=self.executar_transcricao, daemon=True)
        thread.start()

    def executar_transcricao(self):
        try:
            idioma = self.idioma_var.get()
            if idioma == "auto":
                idioma = None

            resultado = transcrever_video(
                video=self.video_var.get(),
                saida=self.saida_var.get(),
                modelo=self.modelo_var.get(),
                idioma=idioma,
                device=self.device_var.get(),
                compute_type="auto",
            )

            self.escrever_log("Concluído com sucesso.")
            self.escrever_log(f"TXT: {resultado['txt']}")
            self.escrever_log(f"SRT: {resultado['srt']}")
            self.escrever_log(f"JSON: {resultado['json']}")

            messagebox.showinfo("Concluído", "Transcrição finalizada com sucesso.")

        except Exception as erro:
            self.escrever_log("Erro durante a transcrição.")
            self.escrever_log(str(erro))
            self.escrever_log(traceback.format_exc())
            messagebox.showerror("Erro", str(erro))

        finally:
            self.progress.stop()
            self.botao.config(state="normal")


def main():
    root = tk.Tk()
    app = AppTranscricao(root)
    root.mainloop()


if __name__ == "__main__":
    main()
