from pathlib import Path
import os
import subprocess
import urllib.request
import zlib

ROOT = Path(__file__).resolve().parent
SERVER = "https://www.plantuml.com/plantuml/png/"
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"


def encode6bit(value: int) -> str:
    return ALPHABET[value & 0x3F]


def append3bytes(b1: int, b2: int, b3: int) -> str:
    c1, c2, c3 = b1 >> 2, ((b1 & 0x3) << 4) | (b2 >> 4), ((b2 & 0xF) << 2) | (b3 >> 6)
    return "".join(map(encode6bit, (c1, c2, c3, b3 & 0x3F)))


def plantuml_encode(text: str) -> str:
    compressor = zlib.compressobj(9, zlib.DEFLATED, -15)
    data = compressor.compress(text.encode("utf-8")) + compressor.flush()
    encoded = []
    for index in range(0, len(data), 3):
        chunk = data[index:index + 3]
        encoded.append(append3bytes(chunk[0], chunk[1] if len(chunk) > 1 else 0, chunk[2] if len(chunk) > 2 else 0))
    return "".join(encoded)


for source in sorted(ROOT.glob("Task*/diagrams/*.puml")):
    target = source.with_suffix(".png")
    if target.exists() and target.stat().st_mtime >= source.stat().st_mtime:
        continue
    jar = os.environ.get("PLANTUML_JAR")
    if jar:
        # Локальный рендер: исходники схем не уходят на внешний сервер.
        result = subprocess.run(
            ["java", "-jar", jar, "-tpng", "-charset", "UTF-8", "-pipe"],
            input=source.read_bytes(), capture_output=True, check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"{source}: {result.stderr.decode('utf-8', 'replace')}")
        payload = result.stdout
        error = None
    else:
        url = SERVER + plantuml_encode(source.read_text(encoding="utf-8"))
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = response.read()
            error = response.headers.get("X-PlantUML-Diagram-Error")
    if error:
        raise RuntimeError(f"{source}: {error}")
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError(f"{source}: server returned non-PNG content")
    target.write_bytes(payload)
    print(f"Rendered {source.relative_to(ROOT)} -> {target.name} ({len(payload)} bytes)")
