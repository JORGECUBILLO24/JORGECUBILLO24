"""Dibuja una batiseñal por proyecto en assets/caso-*.svg.

Para añadir un caso: súmalo a CASOS, dibuja su símbolo en SIMBOLOS y corre
    python scripts/casos.py
"""

from batordenador import AMBAR, ASSETS, CLARO, fuente

# Cada símbolo se centra en (0, 0). "s" pinta la silueta y "r" le recorta luz.
SIMBOLOS = {
    # Mancuerna con un murciélago entre los discos.
    "mancuerna": """
<path class="s" d="M-84 -6H84V6H-84ZM-57 -41H-51Q-46 -41 -46 -36V36Q-46 41 -51 41H-57Q-62 41 -62 36V-36Q-62 -41 -57 -41ZM51 -41H57Q62 -41 62 -36V36Q62 41 57 41H51Q46 41 46 36V-36Q46 -41 51 -41Z"/>
<path class="s" d="M-73 -28H-69Q-66 -28 -66 -25V25Q-66 28 -69 28H-73Q-77 28 -77 24V-24Q-77 -28 -73 -28ZM69 -28H73Q77 -28 77 -24V24Q77 28 73 28H69Q66 28 66 25V-25Q66 -28 69 -28Z"/>
<path class="s" d="M-47 -6C-34 -6 -22 -8 -15 -15L-13 -36L-5 -22H5L13 -36L15 -15C22 -8 34 -6 47 -6V30Q37 14 24 27Q14 15 0 40Q-14 15 -24 27Q-37 14 -47 30Z"/>""",
    # La letra pi con alas y orejas.
    "pi": """
<path class="s" d="M-88 -24C-70 -42 -44 -44 -17 -36L-13 -56L-5 -43H5L13 -56L17 -36C44 -44 70 -42 88 -24C77 -23 69 -15 66 -2C59 -15 50 -18 40 -14V20C40 31 47 34 57 27V42C42 53 20 48 20 25V-14C10 -20 -8 -20 -18 -14C-18 12 -24 33 -34 48H-57C-43 28 -38 8 -38 -14C-49 -18 -59 -15 -66 -2C-69 -15 -77 -23 -88 -24Z"/>""",
    # Un batimóvil de perfil: aletas altas, cabina atrás y capó largo.
    "auto": """
<path class="s" d="M-99 17C-100 9 -98 3 -94 -2L-108 -50C-98 -34 -91 -28 -82 -26L-83 -42C-75 -28 -66 -21 -56 -19C-48 -30 -34 -36 -18 -36C-4 -36 6 -30 14 -18C44 -19 76 -13 96 -3C103 1 105 9 103 17Z"/>
<path class="r" d="M-44 -20C-38 -28 -29 -31 -20 -31V-20ZM-14 -31C-7 -30 0 -26 5 -20H-14ZM14 -9H21L17 3H10ZM25 -9H32L28 3H21Z"/>
<circle class="r" cx="-59" cy="17" r="24"/><circle class="r" cx="66" cy="17" r="24"/>
<circle class="s" cx="-59" cy="17" r="19"/><circle class="s" cx="66" cy="17" r="19"/>
<circle class="r" cx="-59" cy="17" r="7"/><circle class="r" cx="66" cy="17" r="7"/>""",
    # Una portátil que es la máscara de Batman.
    "portatil": """
<path class="s" d="M-52 -26L-45 -62L-25 -40H25L45 -62L52 -26V20Q52 25 47 25H-47Q-52 25 -52 20Z"/>
<path class="r" d="M-37 -17L-8 -6C-11 6 -31 7 -37 -17ZM37 -17L8 -6C11 6 31 7 37 -17Z"/>
<path class="s" d="M-72 32H72L80 41Q80 46 75 46H-75Q-80 46 -80 41Z"/>
<path class="r" d="M-13 32H13L10 37H-10Z"/>""",
}

# archivo, título, para qué, símbolo, escala, cielo (arriba, horizonte), edificios (x, ancho, techo)
CASOS = [
    ("saasgym", "SaasGym", "para gimnasios", "mancuerna", 1.04, ("#0A1119", "#3B6073"),
     [(-6, 46, 176), (38, 36, 208), (214, 38, 196), (250, 58, 162)]),
    ("mathpro", "MathPro", "para cálculos", "pi", 1.0, ("#100D19", "#655070"),
     [(-6, 38, 200), (30, 44, 170), (220, 36, 208), (254, 54, 184)]),
    ("autocare", "AutoCare", "para tu carro", "auto", 0.83, ("#14090B", "#8E3320"),
     [(-6, 54, 162), (46, 32, 202), (212, 46, 178), (256, 52, 204)]),
    ("inventario", "Inventario", "para equipos", "portatil", 0.92, ("#170A08", "#C2601F"),
     [(-6, 40, 204), (32, 42, 184), (210, 38, 204), (246, 62, 166)]),
]

SUELO, NEGRO = 240, "#07080B"


def edificio(x, ancho, techo):
    escalon = ancho // 6
    return (
        f"M{x} {SUELO}V{techo + 12}h{escalon}v-12h{escalon}v-9h{ancho - 4 * escalon}"
        f"v9h{escalon}v12h{escalon}V{SUELO}Z"
    )


def ventanas(edificios):
    trazos = []
    for n, (x, ancho, techo) in enumerate(edificios):
        for fila, y in enumerate(range(techo + 20, SUELO - 8, 13)):
            for columna, vx in enumerate(range(max(x + 7, 8), min(x + ancho - 9, 288), 11)):
                if (n * 5 + fila * 3 + columna * 7) % 5 < 2:
                    trazos.append(f"M{vx} {y}h4v6h-4Z")
    return "".join(trazos)


def dibujar(orden, titulo, para_que, simbolo, escala, cielo, edificios):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 330" role="img" aria-labelledby="t">
<title id="t">{titulo}, {para_que}</title>
<style>{fuente()}
.s{{fill:#fff}}.r{{fill:#000}}.b{{animation:b 7s ease-in-out -{orden * 1.7:.1f}s infinite}}@keyframes b{{50%{{opacity:.55}}}}
@media (prefers-reduced-motion:reduce){{.b{{animation:none}}}}</style>
<defs>
<clipPath id="c"><rect width="300" height="330" rx="16"/></clipPath>
<linearGradient id="cielo" x2="0" y2="1"><stop stop-color="{cielo[0]}"/><stop offset=".74" stop-color="{cielo[1]}"/></linearGradient>
<radialGradient id="halo"><stop offset=".45" stop-color="#FFD76A" stop-opacity=".5"/><stop offset="1" stop-color="#FFD76A" stop-opacity="0"/></radialGradient>
<linearGradient id="haz" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#FFE39A" stop-opacity=".75"/><stop offset="1" stop-color="#FFE39A" stop-opacity=".12"/></linearGradient>
<radialGradient id="luz"><stop stop-color="#FFE08A"/><stop offset="1" stop-color="{AMBAR}"/></radialGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="-120" y="-75" width="240" height="150">{SIMBOLOS[simbolo]}</mask>
</defs>
<g clip-path="url(#c)">
<rect width="300" height="330" fill="url(#cielo)"/>
<g class="b"><ellipse cx="150" cy="94" rx="172" ry="112" fill="url(#halo)"/><path d="M137 212L40 94H260L163 212Z" fill="url(#haz)"/></g>
<ellipse cx="150" cy="94" rx="114" ry="72" fill="url(#luz)"/>
<g transform="translate(150 95) scale({escala})"><rect x="-120" y="-75" width="240" height="150" fill="#120B08" mask="url(#m)"/></g>
<path d="{''.join(edificio(*e) for e in edificios)}M104 {SUELO}V226H136L132 211H168L164 226H196V{SUELO}Z" fill="{NEGRO}"/>
<ellipse cx="150" cy="211" rx="18" ry="3.5" fill="#FFE39A"/>
<path d="{ventanas(edificios)}" fill="#FFD76A"/>
<rect y="{SUELO - 1}" width="300" height="{331 - SUELO}" fill="{NEGRO}"/>
<g text-anchor="middle"><text x="150" y="279" font-size="37" fill="{AMBAR}">{titulo}</text>
<text x="150" y="312" font-size="24" fill="{CLARO}">{para_que}</text></g>
</g></svg>
"""


def main():
    for orden, (archivo, *caso) in enumerate(CASOS):
        svg = dibujar(orden, *caso)
        (ASSETS / f"caso-{archivo}.svg").write_text(svg, encoding="utf-8", newline="\n")
        print(f"caso-{archivo}.svg", len(svg), "bytes")


if __name__ == "__main__":
    main()
