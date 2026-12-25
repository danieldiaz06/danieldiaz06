"""Genera las imágenes animadas del perfil (../img/*.svg).

Son SVG independientes: animación con CSS, letras y capturas incrustadas, sin servicios de terceros.
Con «reducir movimiento» activado, la versión suave: sin balanceos ni ampliaciones.

Letras: Outfit e Inter (licencia OFL). Logotipos: Simple Icons (CC0).

    pip install fonttools brotli
    python generador/generar.py
"""
import base64
import io
import re
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

AQUI = Path(__file__).parent
SALIDA = AQUI.parent / "img"
NOCHE, TINTA, LINEA, LAVANDA, BRUMA, NIEVE, TEXTO = "#16152B", "#1F1E3A", "#34325E", "#7B7BC4", "#B9B8E8", "#EEEDF8", "#CFCDE8"
FUENTES = {"T6": ("outfit", 600), "C4": ("inter", 430), "C6": ("inter", 620)}
_cortes = {}


def fuente(clave):
    if clave not in _cortes:
        archivo, peso = FUENTES[clave]
        f = TTFont(AQUI / "fuentes" / f"{archivo}.woff2")
        f = instancer.instantiateVariableFont(f, {a.axisTag: peso if a.axisTag == "wght" else a.defaultValue for a in f["fvar"].axes})
        b = io.BytesIO(); f.flavor = None; f.save(b); _cortes[clave] = b.getvalue()
    return TTFont(io.BytesIO(_cortes[clave]))


def ancho(texto, clave, px):
    f = fuente(clave); mapa, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[mapa[ord(c)]][0] for c in texto) * px / f["head"].unitsPerEm


def foto(nombre):
    return "data:image/webp;base64," + base64.b64encode((AQUI / "fotos" / f"{nombre}.webp").read_bytes()).decode()


def texto(x, y, t, clave="C4", px=20, color=TEXTO, extra=""):
    return f'<text x="{x}" y="{y}" class="{clave}" font-size="{px}" fill="{color}" {extra}>{escape(t)}</text>'


def guardar(nombre, w, h, cuerpo, css="", titulo="", fondo=True):
    """Envuelve el dibujo, incrusta solo las letras que usa y lo escribe."""
    caras = ""
    for clave in FUENTES:
        letras = "".join(re.findall(rf'class="{clave}[^"]*"[^>]*>([^<]*)<', cuerpo))
        if not letras:
            continue
        f = fuente(clave)
        op = subset.Options(); op.flavor = "woff2"; op.layout_features = ["kern", "liga"]
        s = subset.Subsetter(op); s.populate(text=letras + " &'"); s.subset(f)
        b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
        caras += f'@font-face{{font-family:{clave};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}.{clave}{{font-family:{clave},system-ui,sans-serif}}'
    # con «reducir movimiento» se quedan los trazos, la escritura y los fundidos; nada se balancea ni crece
    if css:
        css += "@media (prefers-reduced-motion:reduce){.deriva,.i{animation:none}.nombre{animation-name:entra}}"
    if fondo:
        cuerpo = f'<clipPath id="marco"><rect width="{w}" height="{h}" rx="22"/></clipPath><g clip-path="url(#marco)"><rect width="{w}" height="{h}" fill="{NOCHE}"/>{cuerpo}</g>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(titulo)}</title><style>{caras}{css}</style>{cuerpo}</svg>'
    (SALIDA / f"{nombre}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"{nombre}.svg  {len(svg) // 1024} KB")


# ------------------------------------------------------------------ cabecera: el Reloj, con el nombre en lugar de la hora

def cabecera(nombre, w, h, px, y, rol, movil=False):
    def ola(puntos, cierre, relleno, trazo, n, op=1):
        return (f'<g class="deriva d{n}"><path class="masa m{n}" d="{puntos}{cierre}" fill="{relleno}" opacity="{op}"/>'
                f'<path class="borde b{n}" pathLength="1" d="{puntos}" fill="none" stroke="url(#luz)" stroke-width="{trazo}"/></g>')
    X, Y = lambda v: round(v * w), lambda v: round(v * h)
    p1 = f"M{X(.40)} {Y(-.05)}C{X(.24)} {Y(.12)} {X(.16)} {Y(.55)} {X(-.05)} {Y(.72)}"
    p2 = f"M{X(1.05)} {Y(.06)}C{X(.80)} {Y(.34)} {X(.56)} {Y(.40)} {X(.34)} {Y(1.05)}"
    p3 = f"M{X(1.05)} {Y(.42)}C{X(.92)} {Y(.56)} {X(.80)} {Y(.66)} {X(.72)} {Y(1.05)}"
    # la de delante: tapa un poco el pie de las últimas letras
    c = y / h
    pf = f"M{X(-.05)} {Y(c + .17)}C{X(.22)} {Y(c + .13)} {X(.42)} {Y(c + .06)} {X(.60)} {Y(c + .02)}S{X(.88)} {Y(c - .045)} {X(1.05)} {Y(c - .17)}"
    lineas = ["Daniel", "Díaz"] if movil else ["Daniel Díaz"]
    nombre_svg = "".join(f'<text x="{w / 2}" y="{y - (len(lineas) - 1 - i) * px * .92}" text-anchor="middle" class="T6" font-size="{px}" letter-spacing="{-px * .025}" fill="url(#hora)">{l}</text>' for i, l in enumerate(lineas))
    fecha_y = y - (len(lineas) - 1) * px * .92 - px * .88
    cuerpo = f'''<defs>
<linearGradient id="luz"><stop offset="0" stop-color="#8E8CE0" stop-opacity=".2"/><stop offset=".5" stop-color="#C3C1FF"/><stop offset="1" stop-color="#8E8CE0" stop-opacity=".3"/></linearGradient>
<linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2B2850"/><stop offset="1" stop-color="#3D3A70"/></linearGradient>
<linearGradient id="g2" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#1B1A36"/><stop offset="1" stop-color="#34335F"/></linearGradient>
<linearGradient id="g3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#25234A"/><stop offset="1" stop-color="#181730"/></linearGradient>
<linearGradient id="hora" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B4B2F2"/><stop offset="1" stop-color="#7B7BC4"/></linearGradient>
<radialGradient id="azul" cx="1" cy=".75" r=".6"><stop offset="0" stop-color="#6E82C8" stop-opacity=".45"/><stop offset="1" stop-color="#6E82C8" stop-opacity="0"/></radialGradient></defs>
{ola(p1, f"L{X(-.05)} {Y(-.05)}Z", "url(#g1)", 2, 1, .9)}
{ola(p2, f"L{X(1.05)} {Y(1.05)}Z", "url(#g2)", 2, 2, .9)}
{ola(p3, f"L{X(1.05)} {Y(1.05)}Z", "#3A4374", 1.6, 3, .55)}
<rect width="{w}" height="{h}" fill="url(#azul)"/>
<g class="nombre"><text x="{w / 2}" y="{fecha_y}" text-anchor="middle" class="T6" font-size="{px * .16:.0f}" fill="#A5A4E0">Administración de sistemas, en Madrid</text>{nombre_svg}</g>
{ola(pf, f"L{X(1.05)} {Y(1.05)}L{X(-.05)} {Y(1.05)}Z", "url(#g3)", 2.6, 4)}
<g class="rol">{"".join(texto(w / 2, h - (len(rol) - 1 - i) * 40 - (56 if not movil else 64), l, "C4", 25 if not movil else 28, NIEVE, 'text-anchor="middle"') for i, l in enumerate(rol))}</g>'''
    css = f'''.borde{{stroke-dasharray:1;animation:traza 1.9s cubic-bezier(.6,0,.2,1) both}}.masa{{animation:entra 1.6s .5s ease-out both}}
.b2,.b3{{animation-delay:.2s}}.b4{{animation-delay:.1s}}.m4{{animation:entra .8s .1s ease-out both}}
.nombre{{animation:sube 1.5s 1s cubic-bezier(.16,1,.3,1) both}}.rol{{animation:entra 1s 2s ease-out both}}
.deriva{{animation:deriva 15s 2.5s ease-in-out infinite alternate}}.d2{{animation-duration:19s;animation-name:deriva2}}.d3{{animation-duration:13s}}.d4{{animation-duration:17s;animation-name:deriva4}}
@keyframes traza{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}@keyframes entra{{from{{opacity:0}}}}
@keyframes sube{{from{{transform:translateY({px * 1.1:.0f}px);opacity:0}}}}
@keyframes deriva{{to{{transform:translate({X(.025)}px,{Y(.03)}px)}}}}@keyframes deriva2{{to{{transform:translate({X(-.03)}px,{Y(-.03)}px)}}}}@keyframes deriva4{{to{{transform:translate({X(.03)}px,{Y(.022)}px)}}}}'''
    guardar(nombre, w, h, cuerpo, css, "Daniel Díaz. " + " ".join(rol))


# ------------------------------------------------------------------ el Dock: un SVG por icono, para que cada uno lleve su enlace

def dock():
    apps = [("calendario", "Calendario"), ("recordatorios", "Recordatorios"), ("notas", "Notas"), ("dock", "Dock"), ("reloj", "Reloj"),
            ("listpack", "ListPack"), ("gymnotes", "GymNotes"), ("modotermico", "Modo térmico"), ("monitor", "Monitor"), ("juegos", "Juegos")]
    for i, (id_, nombre) in enumerate(apps):
        # estos dos llenan todo su lienzo: un poco más pequeños para igualarlos a los demás
        lado, radio = (67, 15) if id_ in ("listpack", "gymnotes") else (72, 0)
        x = (104 - lado) / 2
        y = 96 - lado - (72 - lado) / 2
        cuerpo = (f'<clipPath id="c"><rect x="{x}" y="{y}" width="{lado}" height="{lado}" rx="{radio}"/></clipPath>'
                  f'<g class="i"><image href="{foto("icono-" + id_)}" x="{x}" y="{y}" width="{lado}" height="{lado}" clip-path="url(#c)"/></g>'
                  + texto(52, 116, nombre, "C6", 12.5, "#7C7AC6", 'text-anchor="middle"'))
        # la ampliación recorre el Dock de izquierda a derecha y descansa
        css = (f".i{{transform-origin:52px 93px;animation:amplia 7s {1.2 + i * .13:.2f}s infinite}}"
               "@keyframes amplia{0%{transform:scale(1);animation-timing-function:cubic-bezier(.3,0,.3,1)}5%{transform:scale(1.32);animation-timing-function:cubic-bezier(.3,0,.3,1)}11%,100%{transform:scale(1)}}")
        guardar(f"dock-{id_}", 104, 124, cuerpo, css, nombre, fondo=False)


# ------------------------------------------------------------------ hablar con una IA

class Guion:
    """Una línea de tiempo en bucle: cada cosa aparece en su segundo y todo se recoge al final."""

    def __init__(self, total, fin):
        self.t, self.fin, self.css, self.n = total, fin, "", 0

    def p(self, s):
        return f"{100 * s / self.t:.2f}%"

    def aparece(self, s, dentro="opacity:0", dura=.45, fin=None):
        self.n += 1; k = f"k{self.n}"; fin = fin or self.fin
        self.css += (f".{k}{{animation:{k} {self.t}s infinite}}@keyframes {k}{{0%,{self.p(s)}{{{dentro};animation-timing-function:cubic-bezier(.16,1,.3,1)}}"
                     f"{self.p(s + dura)},{self.p(fin)}{{opacity:1;transform:none}}{self.p(fin + .4)},100%{{opacity:0;transform:none}}}}")
        return k

    def escribe(self, x, y, t, inicio, clave, px, color, ritmo=.045):
        """Letra a letra, con el cursor detrás."""
        out, dx, pasos = "", 0, [(0, 0)]
        for i, c in enumerate(t):
            s = inicio + i * ritmo
            if c != " ":
                self.n += 1; k = f"k{self.n}"
                self.css += f".{k}{{animation:{k} {self.t}s step-end infinite}}@keyframes {k}{{0%{{opacity:0}}{self.p(s)}{{opacity:1}}{self.p(self.fin + .3)},100%{{opacity:0}}}}"
                out += f'<text x="{x + dx:.1f}" y="{y}" class="{clave} {k}" font-size="{px}" fill="{color}">{escape(c)}</text>'
            dx += ancho(c, clave, px)
            pasos.append((s, dx))
        self.n += 1; k = f"k{self.n}"; acaba = inicio + len(t) * ritmo + .35
        mov = "".join(f"{self.p(s)}{{transform:translateX({d:.1f}px);opacity:{1 if s else 0}}}" for s, d in pasos)
        self.css += f".{k}{{animation:{k} {self.t}s step-end infinite}}@keyframes {k}{{{mov}{self.p(acaba)},100%{{opacity:0}}}}"
        return out + f'<rect class="{k}" x="{x + 2}" y="{y - px * .85:.0f}" width="2.5" height="{px * 1.1:.0f}" rx="1" fill="{NIEVE}" opacity="0"/>'


def ia(nombre, w, h, chat, cal, rec, ancho_col):
    g = Guion(13, 12)
    frase1, frase2 = "Ponme gimnasio el jueves a las 18:00", "Y recuérdame comprar pan"
    PX = 21

    def burbuja(y, frase, s):
        an = ancho(frase, "C4", PX) + 44
        return (f'<g class="{g.aparece(s - .35)}"><rect x="{ancho_col - an:.0f}" y="{y}" width="{an:.0f}" height="54" rx="20" fill="#3B3970"/></g>'
                + g.escribe(ancho_col - an + 22, y + 34, frase, s, "C4", PX, NIEVE))

    def respuesta(y, t, s):
        return (f'<g class="{g.aparece(s, "opacity:0;transform:translateY(8px)")}"><circle cx="14" cy="{y - 7}" r="14" fill="{LINEA}"/>'
                f'<path d="M8 {y - 7}l4.5 4.5 8-9" fill="none" stroke="{BRUMA}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>{texto(42, y, t, "C4", PX, TEXTO)}</g>')
    izquierda = (texto(0, 34, "Mis apps también se usan hablando", "T6", 31, NIEVE)
                 + texto(0, 74, "Un conector MCP propio las une con Claude o ChatGPT.", "C4", 19, "#A9A7D6")
                 + burbuja(118, frase1, .9) + respuesta(212, "Hecho: jueves, de 18:00 a 19:00.", 3.2)
                 + burbuja(252, frase2, 5.0) + respuesta(346, "Apuntado en tu lista Casa.", 6.9))

    # Calendario: la semana, con el evento nuevo el jueves
    dias = [("lun", 7), ("mar", 8), ("mié", 9), ("jue", 10), ("vie", 11)]
    cw, izq = (ancho_col - 66) / 5, 52
    semana = f'<rect width="{ancho_col}" height="300" rx="16" fill="#141416" stroke="{LINEA}"/>' + texto(22, 36, "Calendario", "C6", 20, "#F2F2F4")
    for i, (d, n) in enumerate(dias):
        cx = izq + cw * i + cw / 2
        if n == 8:
            semana += f'<rect x="{cx + 7:.0f}" y="52" width="24" height="22" rx="7" fill="#FF453A"/>'
        semana += texto(f"{cx - 4:.0f}", 68, d, "C4", 14, "#9A9AA0", 'text-anchor="end"') + texto(f"{cx + 19:.0f}", 68, str(n), "C6", 14, "#F2F2F4", 'text-anchor="middle"')
    for i, hora in enumerate(["10:00", "12:00", "14:00", "16:00", "18:00"]):
        y = 104 + i * 39
        semana += texto(44, y + 4, hora, "C4", 11.5, "#77777D", 'text-anchor="end"') + f'<path d="M{izq} {y}H{ancho_col - 14}" stroke="#2A2A2E"/>'

    def evento(dia, y, alto, t, color, fondo, clase=""):
        x = izq + cw * dia + 3
        return f'<g class="{clase}" style="transform-box:fill-box;transform-origin:center"><rect x="{x:.0f}" y="{y}" width="{cw - 6:.0f}" height="{alto}" rx="6" fill="{fondo}"/><rect x="{x:.0f}" y="{y}" width="3.5" height="{alto}" rx="1.7" fill="{color}"/>{texto(f"{x + 11:.0f}", y + 18, t, "C6", 13, color)}</g>'
    semana += (evento(0, 112, 34, "Clase", "#64B5FF", "#12304F") + evento(1, 104, 30, "Reunión", "#64B5FF", "#12304F") + evento(2, 184, 38, "Comida", "#5BE07A", "#143B20")
               + evento(4, 124, 44, "Dentista", "#FF7A72", "#4A1D1B")
               + evento(3, 260, 32, "Gimnasio", "#FFB340", "#4D3208", g.aparece(3.2, "opacity:0;transform:scale(.6)", .6)))

    def tarea(y, t, clase=""):
        return f'<g class="{clase}"><circle cx="34" cy="{y - 6}" r="9" fill="none" stroke="#6E6E73" stroke-width="1.8"/>{texto(56, y, t, "C4", 18, "#F2F2F4")}{texto(ancho_col - 22, y, "Casa", "C4", 14, "#30D158", "text-anchor=&quot;end&quot;".replace("&quot;", chr(34)))}</g>'
    lista = (f'<rect width="{ancho_col}" height="128" rx="16" fill="#141416" stroke="{LINEA}"/>' + texto(22, 36, "Recordatorios", "C6", 20, "#F2F2F4")
             + tarea(74, "Regar las plantas") + tarea(106, "Comprar pan", g.aparece(6.9, "opacity:0;transform:translateX(-14px)", .6)))
    cuerpo = "".join(f'<g transform="translate({x} {y})">{c}</g>' for (x, y), c in ((chat, izquierda), (cal, semana), (rec, lista)))
    guardar(nombre, w, h, cuerpo, g.css, "Pido por escrito «Ponme gimnasio el jueves a las 18:00» y «recuérdame comprar pan», y aparecen en Calendario y Recordatorios")


# ------------------------------------------------------------------ el escritorio, con el menú del Dock (capturas reales)

def escritorio():
    w, h, mw = 1100, 730, 600
    mh = mw * 879 / 980
    x, y = (w - mw) / 2, 730 - 47 - mh + 14
    t = 11
    p = lambda s: f"{100 * s / t:.2f}%"
    css = (f".menu{{animation:menu {t}s infinite}}.a{{animation:a {t}s step-end infinite}}.b{{animation:b {t}s step-end infinite}}"
           f"@keyframes menu{{0%,{p(1.8)}{{opacity:0;transform:translateY(14px);animation-timing-function:cubic-bezier(.16,1,.3,1)}}{p(2.15)},{p(9.2)}{{opacity:1;transform:none;animation-timing-function:ease-in}}{p(9.4)},100%{{opacity:0;transform:translateY(10px)}}}}"
           f"@keyframes a{{0%{{opacity:1}}{p(5.4)},100%{{opacity:0}}}}@keyframes b{{0%{{opacity:0}}{p(5.4)},100%{{opacity:1}}}}")
    cuerpo = (f'<image href="{foto("escritorio")}" width="{w}" height="{h}"/><g class="menu"><image class="a" href="{foto("menu")}" x="{x}" y="{y:.0f}" width="{mw}" height="{mh:.0f}"/>'
              f'<image class="b" opacity="0" href="{foto("menu-buscar")}" x="{x}" y="{y:.0f}" width="{mw}" height="{mh:.0f}"/></g>')
    guardar("escritorio", w, h, cuerpo, css, "Mi escritorio de Windows con el Reloj en el fondo y el menú de apps del Dock abriéndose y buscando")


# ------------------------------------------------------------------ lo que uso, y los botones

def herramientas(nombre, columnas, w):
    grupos = [("Sistemas", [("linux", "Linux"), ("windows", "Windows"), ("docker", "Docker"), ("powershell", "PowerShell"), ("gnubash", "Bash"), ("git", "Git")]),
              ("Desarrollo", [("flutter", "Flutter"), ("csharp", "C#"), ("rust", "Rust"), ("kotlin", "Kotlin"), ("typescript", "TypeScript"), ("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("githubactions", "GitHub Actions")]),
              ("IA", [("anthropic", "Claude Code"), ("modelcontextprotocol", "MCP")])]
    cuerpo, y, m = "", 34, 40
    cw = (w - 2 * m) / columnas
    for titulo, cosas in grupos:
        cuerpo += texto(m, y + 24, titulo, "T6", 23, NIEVE)
        y += 46
        for i, (logo, n) in enumerate(cosas):
            x, fy = m + cw * (i % columnas), y + (i // columnas) * 50
            d = re.search(r'<path d="([^"]+)"', (AQUI / "logos" / f"{logo}.svg").read_text(encoding="utf-8")).group(1)
            cuerpo += f'<path transform="translate({x:.0f} {fy + 6})" d="{d}" fill="{BRUMA}"/>' + texto(f"{x + 35:.0f}", fy + 25, n, "C4", 18, TEXTO)
        y += ((len(cosas) - 1) // columnas + 1) * 50 + 16
    guardar(nombre, w, y + 12, cuerpo, "", "Lo que uso. " + ". ".join(f"{t}: {', '.join(n for _, n in c)}" for t, c in grupos))


def boton(nombre, t, lleno):
    w = round(ancho(t, "C6", 17) + 48)
    guardar(nombre, w, 46, f'<rect x="1" y="1" width="{w - 2}" height="44" rx="14" fill="{BRUMA if lleno else NOCHE}" stroke="{BRUMA if lleno else "#5A58A0"}" stroke-width="1.5"/>'
            + texto(w / 2, 29, t, "C6", 17, NOCHE if lleno else NIEVE, 'text-anchor="middle"'), "", t, fondo=False)


SALIDA.mkdir(exist_ok=True)
cabecera("cabecera", 1200, 520, 190, 300, ["Automatizo tareas y creo herramientas que resuelven", "problemas reales, con la IA como compañera de trabajo."])
cabecera("cabecera-movil", 720, 760, 200, 440, ["Automatizo tareas y creo", "herramientas que resuelven", "problemas reales, con ayuda de la IA."], True)
dock()
ia("ia", 1200, 560, (52, 60), (620, 48), (620, 372), 528)
ia("ia-movil", 640, 960, (40, 48), (40, 464), (40, 788), 560)
escritorio()
herramientas("herramientas", 6, 1200)
herramientas("herramientas-movil", 2, 560)
boton("boton-web", "Ver mi web", True)
boton("boton-linkedin", "Hablamos en LinkedIn", False)
