"""Leitura de texto igual em qualquer sistema (Git guarda LF)."""


def canonical_text_bytes(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")
