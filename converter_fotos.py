"""
Converte fotos .CR2 da câmera para .JPG otimizado para web.
Salva na pasta 'galeria-transforma-lider/' e atualiza o index.html automaticamente.
"""

import os
import re
from pathlib import Path
from PIL import Image

PASTAS_ORIGEM = [
    r"D:\DCIM\101CANON",
]
PASTA_DESTINO = Path(__file__).parent
MAX_LARGURA   = 1920
QUALIDADE_JPG = 80
EXTENSOES     = {".cr2", ".cr3", ".nef", ".arw", ".raf", ".jpg", ".jpeg", ".png"}


def converter():
    arquivos = []
    for pasta in PASTAS_ORIGEM:
        p = Path(pasta)
        if not p.exists():
            print(f"  [aviso] Pasta nao encontrada: {pasta}")
            continue
        for f in sorted(p.iterdir()):
            if f.suffix.lower() in EXTENSOES:
                arquivos.append(f)

    total = len(arquivos)
    print(f"\n{total} foto(s) encontrada(s). Iniciando conversao...\n")

    convertidos = []
    for i, src in enumerate(arquivos, 1):
        destino = PASTA_DESTINO / (src.stem + ".jpg")
        if destino.exists():
            print(f"  [{i:04}/{total}] ja existe, pulando: {destino.name}")
            convertidos.append(destino.name)
            continue

        try:
            img = Image.open(src)
            if img.mode != "RGB":
                img = img.convert("RGB")

            w, h = img.size
            if w > MAX_LARGURA or h > MAX_LARGURA:
                ratio = MAX_LARGURA / max(w, h)
                img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

            img.save(destino, "JPEG", quality=QUALIDADE_JPG, optimize=True)
            kb = destino.stat().st_size // 1024
            print(f"  [{i:04}/{total}] {src.name} -> {destino.name} ({kb} KB)")
            convertidos.append(destino.name)

        except Exception as e:
            print(f"  [{i:04}/{total}] ERRO em {src.name}: {e}")

    print(f"\nConversao concluida: {len(convertidos)} arquivo(s) na pasta.")
    atualizar_html(convertidos)


def atualizar_html(nomes):
    html_path = PASTA_DESTINO / "index.html"
    if not html_path.exists():
        print("[aviso] index.html nao encontrado.")
        return

    lista = ",\n    ".join(f'"{n}"' for n in nomes)
    novo_bloco = f"  const fotos = [\n    {lista},\n  ];"

    html = html_path.read_text(encoding="utf-8")
    html = re.sub(r"const fotos\s*=\s*\[.*?\];", novo_bloco, html, flags=re.DOTALL)
    html_path.write_text(html, encoding="utf-8")
    print(f"index.html atualizado com {len(nomes)} foto(s).")


if __name__ == "__main__":
    converter()
