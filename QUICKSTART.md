# Quickstart

## Requisitos

- Python 3.11+ instalado
- Windows recomendado para hotkeys globais com `keyboard`

## Como executar

```bat
install_and_run.bat
```

Ou manualmente:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Como usar

1. Cole ate 12 linhas no bloco de texto.
2. Confira a associacao automatica entre `F1` e `F12`.
3. Pressione `ALT + Q` para ativar o modo global.
4. Com o modo ativo, use `F1` ate `F12` em qualquer tela para copiar o valor correspondente.
5. Pressione `ESC` para colar rapidamente o conteudo atual do clipboard.
6. Pressione `ALT + Q` novamente para desativar.

## Observacoes

- Linhas acima da decima segunda sao ignoradas.
- Linhas vazias nao recebem atalho.
- Em alguns ambientes Windows, o registro de hotkeys globais pode exigir permissao elevada.
