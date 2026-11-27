from pathlib import Path
from cryptography.fernet import Fernet

BASE_DIR = Path(__file__).resolve().parent.parent
TARGET_DIR = BASE_DIR / "arquivos_teste"
KEY_FILE = Path(__file__).resolve().parent / "chave_simulacao.key"


def carregar_chave() -> bytes:
    if not KEY_FILE.exists():
        raise FileNotFoundError(f"Chave não encontrada em: {KEY_FILE}")
    return KEY_FILE.read_bytes()


def descriptografar_arquivos(chave: bytes) -> list[str]:
    if not TARGET_DIR.exists() or not TARGET_DIR.is_dir():
        raise FileNotFoundError(f"Diretório alvo não encontrado: {TARGET_DIR}")

    fernet = Fernet(chave)
    restaurados = []

    for item in TARGET_DIR.iterdir():
        if item.is_file() and item.name != "LEIAME_RESGATE.txt":
            dados_criptografados = item.read_bytes()
            dados_originais = fernet.decrypt(dados_criptografados)
            item.write_bytes(dados_originais)
            restaurados.append(item.name)

    nota = TARGET_DIR / "LEIAME_RESGATE.txt"
    if nota.exists():
        nota.unlink()

    return restaurados


if __name__ == "__main__":
    chave = carregar_chave()
    arquivos_restaurados = descriptografar_arquivos(chave)
    print(f"[OK] {len(arquivos_restaurados)} arquivo(s) restaurado(s) em: {TARGET_DIR}")