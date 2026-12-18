"""Genera assets/encabezado.svg: retrato de puntos verdes que se arma al azar + datos de perfil.

Uso:  python scripts/encabezado.py
El retrato sale de scripts/retrato_mapa.png (escala de grises: 0 = sin punto, 1-255 = brillo).
"""
import random
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PASO = 2.25            # separación entre puntos (antes 3.55): más pequeño = más puntos
GRUPOS = 72            # cada grupo llega desde una dirección y a un tiempo distintos
SEMILLA = 7
VERDES = ('#196c2e', '#238636', '#2ea043', '#3fb950', '#56d364', '#7ee787', '#aff5b4')

rnd = random.Random(SEMILLA)
mapa = np.asarray(Image.open(RAIZ / 'scripts' / 'retrato_mapa.png'), dtype=float)
alto, ancho = mapa.shape
esc = 3.55 / PASO
nx, ny = int(round(ancho * esc)), int(round(alto * esc))

mascara = np.asarray(Image.fromarray(((mapa > 0) * 255).astype('uint8')).resize((nx, ny), Image.BILINEAR)) > 110
luz_img = Image.fromarray(np.clip(mapa - 1, 0, 254).astype('uint8')).resize((nx, ny), Image.BICUBIC)
luz = np.clip(np.asarray(luz_img, dtype=float) / 254, 0, 1)

# los puntos, repartidos al azar en grupos
grupos = [[] for _ in range(GRUPOS)]
for i in range(ny):
    for j in range(nx):
        if not mascara[i, j]:
            continue
        l = luz[i, j] ** 0.85
        x = 40 + j * PASO + 0.6
        y = 32 + i * PASO + 0.6
        r = 0.42 + 0.78 * l
        c = min(len(VERDES) - 1, int(l * len(VERDES)))
        grupos[rnd.randrange(GRUPOS)].append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" class="v{c}"/>')
total = sum(len(g) for g in grupos)

css_grupos = []
svg_grupos = []
for k, g in enumerate(grupos):
    ang = rnd.uniform(0, 6.283)
    dist = rnd.uniform(25, 90)
    dx, dy = dist * np.cos(ang), dist * np.sin(ang)
    retraso = 0.1 + rnd.random() ** 1.4 * 1.5
    dur = rnd.uniform(0.9, 1.4)
    css_grupos.append(
        f'.g{k}{{animation:a{k} {dur:.2f}s cubic-bezier(.16,.84,.24,1) {retraso:.2f}s both}}'
        f'@keyframes a{k}{{from{{opacity:0;transform:translate({dx:.0f}px,{dy:.0f}px) scale(.6)}}'
        f'60%{{opacity:1}}to{{opacity:1;transform:none}}}}')
    svg_grupos.append(f'<g class="g{k}">' + ''.join(g) + '</g>')

colores = ''.join(f'.v{n}{{fill:{c}}}' for n, c in enumerate(VERDES))
fin = 1.75  # cuando termina de armarse el retrato

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="300" viewBox="0 0 840 300">
<defs>
<linearGradient id="barrido" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fb950" stop-opacity="0"/><stop offset=".85" stop-color="#3fb950" stop-opacity=".16"/><stop offset="1" stop-color="#aff5b4" stop-opacity=".55"/></linearGradient>
<radialGradient id="halo" cx=".5" cy=".42" r=".55"><stop offset="0" stop-color="#2ea043" stop-opacity=".16"/><stop offset="1" stop-color="#2ea043" stop-opacity="0"/></radialGradient>
<clipPath id="marco"><rect x="32" y="24" width="224" height="252"/></clipPath>
<pattern id="rejilla" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="#3fb950" stroke-opacity=".05"/></pattern>
</defs>
<style>
text{{font-family:ui-monospace,'JetBrains Mono','Cascadia Code',Consolas,'Courier New',monospace;fill:#e6edf3}}
.s{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}}
.k{{fill:#3fb950}} .k2{{fill:#2ea043}}
{colores}
.in{{opacity:0;animation:aparece .6s cubic-bezier(.2,.7,.2,1) forwards}}
.sube{{opacity:0;animation:sube .7s cubic-bezier(.2,.7,.2,1) forwards}}
.cursor{{animation:parpadea 1.05s steps(1) infinite}}
.barra{{transform-box:fill-box;transform:scaleX(0);animation:crece .8s cubic-bezier(.2,.7,.2,1) .7s forwards}}
.scan{{animation:scan 4.5s cubic-bezier(.45,0,.55,1) {fin:.2f}s infinite;opacity:0}}
@keyframes aparece{{to{{opacity:1}}}}
@keyframes sube{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes parpadea{{50%{{opacity:0}}}}
@keyframes crece{{to{{transform:scaleX(1)}}}}
@keyframes scan{{0%{{opacity:0;transform:translateY(-40px)}}10%{{opacity:1}}75%{{opacity:1}}100%{{opacity:0;transform:translateY(252px)}}}}
{''.join(css_grupos)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important;transform:none!important}}.scan{{opacity:0!important}}}}
</style>
<rect x="0.5" y="0.5" width="839" height="299" rx="10" fill="#0d1117" stroke="#21262d"/>
<rect x="32" y="24" width="224" height="252" fill="url(#rejilla)"/>
<rect x="32" y="24" width="224" height="252" fill="url(#halo)"/>
<g stroke="#3fb950" stroke-width="2" fill="none" class="in" style="animation-delay:.05s"><path d="M32 46V24H54"/><path d="M234 24H256V46"/><path d="M32 254V276H54"/><path d="M234 276H256V254"/></g>
{''.join(svg_grupos)}
<g clip-path="url(#marco)"><rect class="scan" x="32" y="0" width="224" height="40" fill="url(#barrido)"/></g>
<text x="300" y="62" font-size="12" class="k in" style="animation-delay:.2s">~/perfil <tspan class="k2">$</tspan> whoami<tspan class="cursor"> ▌</tspan></text>
<text x="300" y="104" font-size="34" font-weight="700" class="s sube" style="animation-delay:.35s">Josué Pacheco</text>
<rect x="300" y="120" width="56" height="3" rx="1.5" fill="#3fb950" class="barra"/>
<rect x="360" y="120" width="8" height="3" rx="1.5" fill="#2ea043" class="in" style="animation-delay:1.4s"/>
<rect x="372" y="120" width="4" height="3" rx="1.5" fill="#196c2e" class="in" style="animation-delay:1.55s"/>
'''
filas = [('formación', 'Ingeniería Mecatrónica · IPN UPIIH'),
         ('enfoque', 'automatización · embebidos · robótica'),
         ('busco', 'prácticas o puesto de ingeniero jr.'),
         ('ubicación', 'Estado de México · puedo reubicarme')]
for n, (k, v) in enumerate(filas):
    y = 160 + 30 * n
    svg += (f'<g class="sube" style="animation-delay:{0.9 + 0.25 * n:.2f}s">'
            f'<text x="300" y="{y}" font-size="12" class="k"><tspan class="k2">›</tspan> {k}</text>'
            f'<text x="410" y="{y}" font-size="13">{v}</text></g>\n')
svg += '</svg>\n'

(RAIZ / 'assets' / 'encabezado.svg').write_text(svg, encoding='utf-8')
print(f'{total} puntos, {len(svg.encode()) / 1024:.0f} KB')
