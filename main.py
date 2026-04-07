import threading
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
import keyboard
import pyperclip


MAX_LINHAS = 12


class ClipboardHotkeyApp:
    def __init__(self, root: ctk.CTk) -> None:
        self.root = root
        self.root.title("Clipboard F1-F12")
        self.root.geometry("720x560")
        self.root.minsize(640, 500)

        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")

        self.modo_ativo = False
        self.valores = [""] * MAX_LINHAS
        self.status_text = tk.StringVar(value="Modo inativo")
        self.info_text = tk.StringVar(
            value="Cole ate 12 linhas. ALT+Q alterna o modo global e ESC cola."
        )
        self.linhas_vars = [
            tk.StringVar(value=f"F{i + 1} -> vazio") for i in range(MAX_LINHAS)
        ]

        self._build_layout()
        self._bind_events()
        self.registrar_hotkeys()
        self.atualizar_lista()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_layout(self) -> None:
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        container = ctk.CTkFrame(self.root, corner_radius=16)
        container.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(container, fg_color="transparent")
        header.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="Clipboard rapido F1-F12",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        title.grid(row=0, column=0, sticky="w")

        self.status_badge = ctk.CTkLabel(
            header,
            textvariable=self.status_text,
            corner_radius=999,
            width=120,
            fg_color="#6b7280",
            text_color="white",
            padx=14,
            pady=6,
        )
        self.status_badge.grid(row=0, column=1, padx=(12, 0), sticky="e")

        subtitle = ctk.CTkLabel(
            container,
            textvariable=self.info_text,
            anchor="w",
            justify="left",
            text_color=("gray20", "gray80"),
            font=ctk.CTkFont(size=13),
        )
        subtitle.grid(row=1, column=0, padx=16, pady=(0, 8), sticky="ew")

        content = ctk.CTkFrame(container, fg_color="transparent")
        content.grid(row=2, column=0, padx=16, pady=(0, 16), sticky="nsew")
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        entrada_frame = ctk.CTkFrame(content, corner_radius=14)
        entrada_frame.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        entrada_frame.grid_columnconfigure(0, weight=1)
        entrada_frame.grid_rowconfigure(1, weight=1)

        entrada_label = ctk.CTkLabel(
            entrada_frame,
            text="Texto de entrada",
            font=ctk.CTkFont(size=17, weight="bold"),
        )
        entrada_label.grid(row=0, column=0, padx=14, pady=(14, 8), sticky="w")

        self.textbox = ctk.CTkTextbox(
            entrada_frame,
            wrap="none",
            corner_radius=12,
            font=ctk.CTkFont(size=15),
        )
        self.textbox.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="nsew")

        lista_frame = ctk.CTkFrame(content, corner_radius=14)
        lista_frame.grid(row=0, column=1, padx=(8, 0), sticky="nsew")
        lista_frame.grid_columnconfigure(0, weight=1)

        lista_label = ctk.CTkLabel(
            lista_frame,
            text="Mapa das teclas",
            font=ctk.CTkFont(size=17, weight="bold"),
        )
        lista_label.grid(row=0, column=0, padx=14, pady=(14, 10), sticky="w")

        for index, linha_var in enumerate(self.linhas_vars):
            label = ctk.CTkLabel(
                lista_frame,
                textvariable=linha_var,
                anchor="w",
                justify="left",
                corner_radius=10,
                fg_color=("gray92", "gray18"),
                padx=10,
                pady=8,
                font=ctk.CTkFont(size=14),
            )
            label.grid(row=index + 1, column=0, padx=14, pady=4, sticky="ew")

        footer = ctk.CTkFrame(self.root, corner_radius=16)
        footer.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="ew")
        footer.grid_columnconfigure(0, weight=1)
        footer.grid_columnconfigure(1, weight=1)

        toggle_button = ctk.CTkButton(
            footer,
            text="Alternar modo (ALT+Q)",
            command=self.toggle_modo,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        toggle_button.grid(row=0, column=0, padx=14, pady=14, sticky="ew")

        limpar_button = ctk.CTkButton(
            footer,
            text="Limpar",
            command=self.limpar_texto,
            height=40,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
        )
        limpar_button.grid(row=0, column=1, padx=(0, 14), pady=14, sticky="ew")

    def _bind_events(self) -> None:
        self.textbox.bind("<<Modified>>", self._on_text_modified)

    def _on_text_modified(self, _event=None) -> None:
        if not self.textbox.edit_modified():
            return
        self.textbox.edit_modified(False)
        self.atualizar_lista()

    def get_linhas(self) -> list[str]:
        conteudo = self.textbox.get("1.0", "end-1c")
        if not conteudo:
            return []

        linhas = [linha.rstrip("\r") for linha in conteudo.split("\n")]
        return linhas[:MAX_LINHAS]

    def atualizar_lista(self) -> None:
        linhas = self.get_linhas()
        self.valores = linhas + [""] * (MAX_LINHAS - len(linhas))

        for index in range(MAX_LINHAS):
            valor = self.valores[index]
            preview = valor if valor else "vazio"
            if len(preview) > 32:
                preview = f"{preview[:29]}..."
            self.linhas_vars[index].set(f"F{index + 1} -> {preview}")

        usados = len(linhas)
        self.info_text.set(
            f"{usados}/{MAX_LINHAS} linhas carregadas. ALT+Q alterna o modo global e ESC cola."
        )

    def copiar_linha(self, index: int) -> None:
        if not self.modo_ativo:
            return

        if index < 0 or index >= len(self.valores):
            return

        valor = self.valores[index]
        if not valor:
            return

        try:
            pyperclip.copy(valor)
            self.root.after(
                0,
                lambda: self.info_text.set(
                    f"Copiado: F{index + 1} com {len(valor)} caractere(s)."
                ),
            )
        except pyperclip.PyperclipException as exc:
            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "Erro ao copiar",
                    f"Nao foi possivel copiar o valor para a area de transferencia.\n\n{exc}",
                ),
            )

    def toggle_modo(self) -> None:
        self.modo_ativo = not self.modo_ativo
        self.root.attributes("-topmost", self.modo_ativo)

        if self.modo_ativo:
            self.status_text.set("Modo ativo")
            self.status_badge.configure(fg_color="#16a34a")
            self.info_text.set("Modo ativo. F1-F12 copiam globalmente e ESC cola.")
            self.root.after(0, self._mostrar_janela)
        else:
            self.status_text.set("Modo inativo")
            self.status_badge.configure(fg_color="#6b7280")
            self.info_text.set("Modo inativo. ALT+Q reativa as hotkeys.")

    def colar_clipboard(self) -> None:
        if not self.modo_ativo:
            return

        try:
            keyboard.send("ctrl+v")
            self.root.after(
                0,
                lambda: self.info_text.set("Colagem enviada com ESC."),
            )
        except Exception as exc:  # pragma: no cover - depende do ambiente
            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "Erro ao colar",
                    f"Nao foi possivel enviar o atalho de colar.\n\n{exc}",
                ),
            )

    def _mostrar_janela(self) -> None:
        self.root.deiconify()
        self.root.lift()

    def _toggle_modo_threadsafe(self) -> None:
        self.root.after(0, self.toggle_modo)

    def registrar_hotkeys(self) -> None:
        def registrar() -> None:
            try:
                keyboard.add_hotkey("alt+q", self._toggle_modo_threadsafe, suppress=False)
                keyboard.add_hotkey(
                    "esc",
                    self.colar_clipboard,
                    suppress=True,
                )
                for index in range(MAX_LINHAS):
                    keyboard.add_hotkey(
                        f"f{index + 1}",
                        lambda i=index: self.copiar_linha(i),
                        suppress=False,
                    )
            except Exception as exc:  # pragma: no cover - depende do ambiente
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "Hotkeys indisponiveis",
                        "Nao foi possivel registrar as hotkeys globais.\n\n"
                        f"Detalhes: {exc}\n\n"
                        "No Windows, execute o app com permissao adequada se necessario.",
                    ),
                )

        threading.Thread(target=registrar, daemon=True).start()

    def limpar_texto(self) -> None:
        self.textbox.delete("1.0", "end")
        self.atualizar_lista()

    def on_close(self) -> None:
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        self.root.destroy()


def main() -> None:
    root = ctk.CTk()
    ClipboardHotkeyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
