"""Dibuja las estadísticas del perfil en assets/gotham.svg y assets/batordenador.svg.

Usa solo la biblioteca estándar. Para correrlo a mano:
    GITHUB_TOKEN=$(gh auth token) python scripts/batordenador.py
"""

import base64
import json
import math
import os
import random
import re
import urllib.request
from pathlib import Path

USUARIO = "JORGECUBILLO24"
RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
MESES = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()

AMBAR = "#F5B301"
CLARO = "#F3E9DC"

CONSULTA = """
query($usuario: String!) {
  user(login: $usuario) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks { firstDay contributionDays { contributionCount } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes { languages(first: 20) { edges { size node { name } } } }
    }
  }
}
"""


def pedir_datos():
    peticion = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": CONSULTA, "variables": {"usuario": USUARIO}}).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "User-Agent": "batordenador",
        },
    )
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        cuerpo = json.load(respuesta)
    if cuerpo.get("errors"):
        raise SystemExit(f"GitHub respondió con errores: {cuerpo['errors']}")
    return cuerpo["data"]["user"]


def fuente():
    datos = base64.b64encode((RAIZ / "scripts" / "fuente.woff").read_bytes()).decode()
    return (
        "@font-face{font-family:Bat;src:url(data:font/woff;base64," + datos + ")}"
        "text{font-family:Bat,Verdana,sans-serif;font-weight:700}"
    )


def trazo(archivo):
    return re.search(r' d="([^"]+)"', (ASSETS / archivo).read_text(encoding="utf-8")).group(1)


def emblema(x, y, ancho):
    """El emblema completo: las dos mitades del README, juntas."""
    escala = ancho / 738
    return (
        f'<g transform="translate({x} {y}) scale({escala:.4f})" fill="{AMBAR}" fill-rule="evenodd">'
        f'<path transform="translate(-36 -106)" d="{trazo("emblema-superior.svg")}"/>'
        f'<path transform="translate(-34.5 201)" d="{trazo("emblema-inferior.svg")}"/></g>'
    )


def dibujar_gotham(calendario):
    ancho, alto, suelo = 1000, 440, 392
    azar = random.Random(24)  # semilla fija: la ciudad de fondo no cambia entre semanas
    semanas = [
        (s["firstDay"], sum(d["contributionCount"] for d in s["contributionDays"]))
        for s in calendario["weeks"]
    ]
    tope = max(max(n for _, n in semanas), 1)
    paso = (ancho - 60) / len(semanas)

    fondo, x = [], -10
    while x < ancho:
        w, h = azar.randint(38, 84), azar.randint(50, 150)
        y = suelo - h
        escalon = azar.randint(6, 12)
        fondo.append(
            f"M{x} {suelo}V{y}h{escalon}v-12h{escalon}v-10h{w - 4 * escalon}v10h{escalon}v12h{escalon}V{suelo}Z"
        )
        x += w + azar.randint(-6, 8)

    edificios, ventanas, titilan, meses = [], [], [], []
    mes_anterior, ultima_etiqueta = None, -100
    for i, (dia, n) in enumerate(semanas):
        x, w = 30 + i * paso, paso - 2.5
        # Raíz cuadrada: una semana enorme no aplasta a las demás.
        h = 6 + 206 * math.sqrt(n / tope) if n else 6
        y = suelo - h
        if h > 90:
            edificios.append(
                f"M{x:.1f} {suelo}V{y + 14:.1f}h3v-14h{w - 6:.1f}v14h3V{suelo}Z"
            )
        else:
            edificios.append(f"M{x:.1f} {suelo}V{y:.1f}h{w:.1f}V{suelo}Z")
        fila = y + (22 if h > 90 else 7)
        while n and fila < suelo - 8:
            for columna in (0.24, 0.58):
                if azar.random() < 0.72:
                    v = f"M{x + w * columna:.1f} {fila:.1f}h3v5h-3Z"
                    (titilan if azar.random() < 0.12 else ventanas).append(v)
            fila += 11
        mes = int(dia[5:7])
        if mes != mes_anterior and x - ultima_etiqueta > 100 and x < ancho - 60:
            if mes_anterior is not None or int(dia[8:10]) <= 7:
                meses.append(f'<text x="{x:.0f}" y="425">{MESES[mes - 1]}</text>')
                ultima_etiqueta = x
        mes_anterior = mes

    total = calendario["totalContributions"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" role="img" aria-labelledby="t d">
<title id="t">Gotham, construida con {total} contribuciones</title>
<desc id="d">Cada edificio es una semana del último año: cuantas más contribuciones, más alto.</desc>
<style>{fuente()}
.t{{animation:t 5s steps(1) infinite}}.b{{animation:b 7s ease-in-out infinite}}
@keyframes t{{0%,62%{{opacity:1}}63%,90%{{opacity:.15}}}}@keyframes b{{50%{{opacity:.6}}}}
@media (prefers-reduced-motion:reduce){{.t,.b{{animation:none}}}}</style>
<defs>
<clipPath id="c"><rect width="{ancho}" height="{alto}" rx="12"/></clipPath>
<linearGradient id="cielo" x2="0" y2="1"><stop stop-color="#170A08"/><stop offset=".45" stop-color="#4A180C"/><stop offset=".9" stop-color="#B4501E"/></linearGradient>
<radialGradient id="nube"><stop stop-color="#E0702A" stop-opacity=".55"/><stop offset="1" stop-color="#E0702A" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#FFD76A" stop-opacity=".42"/><stop offset="1" stop-color="#FFD76A" stop-opacity="0"/></radialGradient>
<linearGradient id="haz" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#FFE39A" stop-opacity=".5"/><stop offset="1" stop-color="#FFE39A" stop-opacity=".08"/></linearGradient>
<linearGradient id="acero" gradientUnits="userSpaceOnUse" x1="0" y1="180" x2="0" y2="{suelo}"><stop stop-color="#7FB0C6"/><stop offset="1" stop-color="#1C2E3B"/></linearGradient>
</defs>
<g clip-path="url(#c)">
<rect width="{ancho}" height="{alto}" fill="url(#cielo)"/>
<ellipse cx="250" cy="300" rx="260" ry="130" fill="url(#nube)"/><ellipse cx="690" cy="330" rx="330" ry="120" fill="url(#nube)"/>
<g class="b"><path d="M560 300L578 120L742 120Z" fill="url(#haz)"/><ellipse cx="660" cy="100" rx="170" ry="100" fill="url(#halo)"/></g>
{emblema(570, 50, 180)}
<path d="{''.join(fondo)}" fill="#0B0D12"/>
<path d="{''.join(edificios)}" fill="url(#acero)"/>
<path d="{''.join(ventanas)}" fill="#FFD76A"/><path class="t" d="{''.join(titilan)}" fill="#FFD76A"/>
<rect y="{suelo}" width="{ancho}" height="{alto - suelo}" fill="#07080B"/>
<g font-size="24" fill="#A9B7C0">{''.join(meses)}</g>
<text x="36" y="92" font-size="72" fill="{AMBAR}">{total}</text>
<text x="38" y="130" font-size="28" fill="{CLARO}">contribuciones</text>
<text x="38" y="164" font-size="28" fill="{CLARO}">en el último año</text>
</g></svg>
"""


def dibujar_batordenador(usuario):
    actividad, repos = usuario["contributionsCollection"], usuario["repositories"]
    bytes_por_lenguaje = {}
    for repo in repos["nodes"]:
        for arista in repo["languages"]["edges"]:
            nombre = arista["node"]["name"]
            bytes_por_lenguaje[nombre] = bytes_por_lenguaje.get(nombre, 0) + arista["size"]
    total = sum(bytes_por_lenguaje.values()) or 1
    lenguajes = sorted(bytes_por_lenguaje.items(), key=lambda par: -par[1])[:5]

    cifras = [
        (actividad["totalCommitContributions"], "commits en 12 meses"),
        (actividad["totalPullRequestContributions"], "pull requests"),
        (repos["totalCount"], "repos públicos"),
    ]
    izquierda = "".join(
        f'<text x="48" y="{112 + i * 116}" font-size="54" fill="{AMBAR}">{n}</text>'
        f'<text x="50" y="{146 + i * 116}" font-size="26" fill="{CLARO}">{texto}</text>'
        for i, (n, texto) in enumerate(cifras)
    )
    derecha = "".join(
        f'<text x="436" y="{116 + i * 62}" font-size="26" fill="{CLARO}">{nombre}</text>'
        f'<text x="952" y="{116 + i * 62}" font-size="26" fill="{AMBAR}" text-anchor="end">'
        f'{f"{100 * n / total:.1f}".replace(".", ",")}%</text>'
        f'<rect x="436" y="{126 + i * 62}" width="516" height="12" rx="2" fill="#1C2E3B"/>'
        f'<rect x="436" y="{126 + i * 62}" width="{516 * n / total:.0f}" height="12" rx="2" fill="{AMBAR}"/>'
        for i, (nombre, n) in enumerate(lenguajes)
    )
    resumen = ", ".join(f"{nombre} {100 * n / total:.0f} %" for nombre, n in lenguajes)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 420" role="img" aria-labelledby="t d">
<title id="t">Estadísticas del Batordenador</title>
<desc id="d">{'; '.join(f'{n} {texto}' for n, texto in cifras)}. Lenguajes: {resumen}.</desc>
<style>{fuente()}</style>
<rect x="1.5" y="1.5" width="997" height="417" rx="12" fill="#0B0D12" stroke="#2C4454" stroke-width="3"/>
<path d="M394 44V376" stroke="#2C4454" stroke-width="2"/>
<text x="436" y="64" font-size="24" fill="#A9B7C0">Lenguajes en mis repos públicos</text>
{izquierda}{derecha}</svg>
"""


def main():
    usuario = pedir_datos()
    calendario = usuario["contributionsCollection"]["contributionCalendar"]
    dibujos = {
        "gotham.svg": dibujar_gotham(calendario),
        "batordenador.svg": dibujar_batordenador(usuario),
    }
    for nombre, svg in dibujos.items():
        (ASSETS / nombre).write_text(svg, encoding="utf-8", newline="\n")
        print(nombre, len(svg), "bytes")


if __name__ == "__main__":
    main()
