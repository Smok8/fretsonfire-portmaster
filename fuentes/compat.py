#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Capa de compatibilidad PortMaster para el Frets on Fire ORIGINAL.

El juego que corre es el codigo original de Unreal Voodoo en su
revival Python 3 (sildur/fretsonfire 1.6.1, GPL-2.0+), sin tocar su
logica. Lo unico que hace este modulo es darle, en el runtime
Ren'Py de PortMaster (Python 3.12 + pygame_sdl2), las piezas que
ese runtime no trae y que en un PC dan pygame/PyPI:

- pygame.font: ausente en pygame_sdl2. Se sustituye por una fuente
  bitmap pre-renderizada en el host desde las .ttf originales del
  juego (default/title/international a 22 y 108 px, los dos unicos
  tamanos que usa Data.py), con la misma interfaz que usa Font.py.
- pygame.mixer: ausente. Se sustituye por SDL2_mixer directo por
  ctypes (la libreria viaja en el runtime Ren'Py), con la interfaz
  que usa Audio.py: music + Channel + Sound.
- numpy: solo se usa como cache de vertices/colores para
  glVertexPointer/glColorPointer. Sustituto minimo con respaldo
  ctypes (float32) y asignacion por filas.
- PIL/Pillow: solo se usa para abrir PNG y convertir modos.
  Sustituto minimo con decodificador PNG propio (zlib).
- asyncore: retirado de Python 3.12; solo lo usa la red. Stub con
  la interfaz minima para que el juego arranque sin red.
- OpenGL.GLU: gluPerspective/gluLookAt/gluOrtho2D en Python puro
  (matrices), gluBuild2DMipmaps via glGenerateMipmap de gl4es.
  Asi no hace falta libGLU ni una segunda instancia GL.

Si la pieza real existe (PC de desarrollo), se usa la real, salvo
que FOF_FORCE_SHIMS=1 fuerce los sustitutos para probar en el host
el camino exacto de la consola.
"""
import ctypes
import os
import time
import struct
import sys
import builtins
builtins.unicode = str
builtins.xrange = range
import types
import zlib

FORCE = os.environ.get("FOF_FORCE_SHIMS") == "1"
AQUI = os.path.dirname(os.path.abspath(__file__))


def log(*args):
    print("[compat]", *args, flush=True)


# ---------------------------------------------------------------- numpy
class _Fila:
    """Vista de una fila de la cache, asignable como tupla."""

    def __init__(self, arr, i):
        self._arr, self._i = arr, i

    def __iter__(self):
        a, i = self._arr, self._i
        return iter(a._buf[i * a._cols:(i + 1) * a._cols])

    def __len__(self):
        return self._arr._cols


class _ArrayFalso:
    """numpy.empty((filas, cols), float32) minimo con respaldo ctypes."""

    def __init__(self, filas, cols):
        self._filas, self._cols = filas, cols
        self._buf = (ctypes.c_float * (filas * cols))()

    def __len__(self):
        return self._filas

    def __getitem__(self, i):
        if isinstance(i, slice):
            filas = range(*i.indices(self._filas))
            nuevo = _ArrayFalso(len(list(filas)), self._cols)
            for n, f in enumerate(range(*i.indices(self._filas))):
                nuevo[n] = tuple(self[f])
            return nuevo
        return _Fila(self, i)

    def __setitem__(self, i, valores):
        base = i * self._cols
        for n, v in enumerate(valores):
            self._buf[base + n] = float(v)

    # PyOpenGL acepta el objeto si expone la interfaz de array:
    def __array_interface__(self):
        return {
            "shape": (self._filas, self._cols),
            "typestr": "<f4",
            "data": (ctypes.addressof(self._buf), False),
            "version": 3,
        }


def _instalar_numpy():
    if not FORCE:
        try:
            import numpy  # noqa
            log("numpy real presente")
            return
        except Exception:
            pass
    mod = types.ModuleType("numpy")
    mod.float32 = "float32"
    mod.empty = lambda shape, dtype=None: _ArrayFalso(shape[0], shape[1])

    def _array(origen, dtype=None):
        if dtype is not None and not isinstance(origen, _ArrayFalso):
            # PyOpenGL prueba numpy.array([1,2,3,4],'i') al cargar su
            # handler numpy; sin numpy real debe caer al handler ctypes.
            raise ImportError("numpy sustituido: sin handler numpy")
        filas = len(origen)
        cols = origen._cols if isinstance(origen, _ArrayFalso) else len(origen[0])
        nuevo = _ArrayFalso(filas, cols)
        for i in range(filas):
            nuevo[i] = tuple(origen[i])
        return nuevo

    mod.array = _array
    sys.modules["numpy"] = mod
    log("numpy sustituido por cache ctypes float32")


# ---------------------------------------------------------------- asyncore
def _instalar_asyncore():
    """asyncore real minimo: el juego lo usa hasta en solitario
    (servidor local en localhost:12345 + cliente)."""
    if not FORCE:
        try:
            import asyncore  # noqa
            return
        except Exception:
            pass
    import select
    import socket as _socket

    mod = types.ModuleType("asyncore")
    socket_map = {}
    mod.socket_map = socket_map

    class dispatcher:
        def __init__(self, sock=None, map=None):
            self._map = socket_map if map is None else map
            self.socket = None
            self.connected = False
            self.accepting = False
            self.connecting = False
            if sock is not None:
                self.set_socket(sock)
                self.connected = True

        def set_socket(self, sock):
            self.socket = sock
            sock.setblocking(False)
            self._map[sock.fileno()] = self

        def create_socket(self, family=_socket.AF_INET,
                          type=_socket.SOCK_STREAM):
            self.set_socket(_socket.socket(family, type))

        def set_reuse_addr(self):
            self.socket.setsockopt(_socket.SOL_SOCKET,
                                   _socket.SO_REUSEADDR, 1)

        def bind(self, addr):
            self.socket.bind(addr)

        def listen(self, backlog=5):
            self.accepting = True
            self.socket.listen(backlog)

        def accept(self):
            try:
                return self.socket.accept()
            except (BlockingIOError, InterruptedError):
                return None

        def connect(self, addr):
            self.connecting = True
            try:
                self.socket.connect(addr)
            except (BlockingIOError, InterruptedError):
                pass
            except OSError:
                self.handle_close()
                raise

        def send(self, datos):
            try:
                return self.socket.send(datos)
            except (BlockingIOError, InterruptedError):
                return 0

        def recv(self, n):
            try:
                datos = self.socket.recv(n)
            except (BlockingIOError, InterruptedError):
                return b""
            if not datos:
                self.handle_close()
                return b""
            return datos

        def close(self):
            if self.socket is not None:
                self._map.pop(self.socket.fileno(), None)
                try:
                    self.socket.close()
                except Exception:
                    pass
                self.socket = None
            self.connected = False
            self.accepting = False

        def readable(self):
            return True

        def writable(self):
            return True

        def handle_read(self):
            pass

        def handle_write(self):
            pass

        def handle_accept(self):
            pass

        def handle_connect(self):
            pass

        def handle_close(self):
            self.close()

        def handle_error(self):
            raise

    def poll(timeout=0.0, map=None):
        mapa = socket_map if map is None else map
        if not mapa:
            return
        lectores = [d.socket for d in list(mapa.values())
                    if d.socket is not None and d.readable()]
        escritores = [d.socket for d in list(mapa.values())
                      if d.socket is not None and d.writable()]
        if not lectores and not escritores:
            return
        try:
            r, w, _ = select.select(lectores, escritores, [], timeout)
        except (OSError, ValueError):
            return
        for sock in r:
            d = mapa.get(sock.fileno())
            if d is None:
                continue
            if d.accepting:
                d.handle_accept()
            elif not d.connected:
                d.connected = True
                d.connecting = False
                d.handle_connect()
            else:
                d.handle_read()
        for sock in w:
            d = mapa.get(sock.fileno())
            if d is None or d.accepting:
                continue
            if not d.connected:
                d.connected = True
                d.connecting = False
                d.handle_connect()
            d.handle_write()

    mod.dispatcher = dispatcher
    mod.poll = poll
    mod.loop = lambda timeout=30.0, map=None: poll(timeout, map)
    mod.close_all = lambda map=None: [d.close() for d in
                                      list((socket_map if map is None
                                            else map).values())]
    sys.modules["asyncore"] = mod
    log("asyncore sustituido por implementacion propia (red local)")


# ---------------------------------------------------------------- PIL
class _Imagen:
    """Imagen minima estilo PIL: mode, size, transpose, convert, tobytes."""

    FLIP_TOP_BOTTOM = 1
    FLIP_LEFT_RIGHT = 2
    LANCZOS = 3
    NEAREST = 0
    BILINEAR = 2

    def __init__(self, mode, size, datos):
        self.mode = mode
        self.size = size
        self._datos = bytes(datos)

    @property
    def _canales(self):
        return {"L": 1, "LA": 2, "RGB": 3, "RGBA": 4}[self.mode]

    def load(self):
        return self

    def transpose(self, metodo):
        w, h = self.size
        c = self._canales
        fila = w * c
        if metodo == self.FLIP_TOP_BOTTOM:
            datos = b"".join(self._datos[y * fila:(y + 1) * fila]
                             for y in range(h - 1, -1, -1))
            return _Imagen(self.mode, self.size, datos)
        return self

    def convert(self, mode):
        if mode == self.mode:
            return self
        w, h = self.size
        src, dst = self._canales, {"L": 1, "RGB": 3, "RGBA": 4}[mode]
        salida = bytearray(w * h * dst)
        for i in range(w * h):
            p = self._datos[i * src:(i + 1) * src]
            if src == 1:
                r = g = b = p[0]
                a = 255
            elif src == 2:
                r = g = b = p[0]
                a = p[1]
            elif src == 3:
                r, g, b = p
                a = 255
            else:
                r, g, b, a = p
            if mode == "L":
                salida[i] = (r * 299 + g * 587 + b * 114) // 1000
            elif mode == "RGB":
                salida[i * 3:i * 3 + 3] = bytes((r, g, b))
            else:
                salida[i * 4:i * 4 + 4] = bytes((r, g, b, a))
        return _Imagen(mode, self.size, salida)

    def resize(self, size, filtro=None):
        w, h = self.size
        nw, nh = size
        c = self._canales
        salida = bytearray(nw * nh * c)
        for y in range(nh):
            sy = min(h - 1, y * h // nh)
            for x in range(nw):
                sx = min(w - 1, x * w // nw)
                o = (sy * w + sx) * c
                d = (y * nw + x) * c
                salida[d:d + c] = self._datos[o:o + c]
        return _Imagen(self.mode, size, salida)

    def tobytes(self, *args):
        # PIL: tobytes('raw', mode, 0, -1) vuelca las filas al reves;
        # Texture.loadImage depende de ello tras transpose().
        if len(args) >= 4 and args[3] == -1:
            w, h = self.size
            fila = w * self._canales
            return b"".join(self._datos[y * fila:(y + 1) * fila]
                            for y in range(h - 1, -1, -1))
        return self._datos

    tostring = tobytes


def _suma_bytes(a, b):
    """Suma byte a byte modulo 256 sin acarreo entre bytes."""
    n = len(a)
    mascara = int.from_bytes(b"\x7f" * n, "little")
    alto = int.from_bytes(b"\x80" * n, "little")
    x = int.from_bytes(a, "little")
    y = int.from_bytes(b, "little")
    return (((x & mascara) + (y & mascara)) ^ ((x ^ y) & alto)).to_bytes(n, "little")


def _suma_prefija(datos, bpp):
    """Deshace el filtro Sub: cada byte suma el de bpp atras."""
    paso = bpp
    while paso < len(datos):
        datos = datos[:paso] + _suma_bytes(datos[paso:], datos[:-paso])
        paso *= 2
    return datos


def _decodificar_png(datos):
    """Decodificador PNG (8 bits, tipos 0/2/3/4/6, con o sin Adam7 no:
    los PNG del juego y de las canciones son no entrelazados)."""
    if datos[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("no es PNG")
    pos = 8
    idat = bytearray()
    paleta = None
    trns = None
    w = h = profundidad = tipo = entrelazado = None
    while pos < len(datos):
        largo, = struct.unpack(">I", datos[pos:pos + 4])
        tipo_chunk = datos[pos + 4:pos + 8]
        cuerpo = datos[pos + 8:pos + 8 + largo]
        pos += 12 + largo
        if tipo_chunk == b"IHDR":
            w, h, profundidad, tipo, _, _, entrelazado = struct.unpack(
                ">IIBBBBB", cuerpo)
        elif tipo_chunk == b"PLTE":
            paleta = cuerpo
        elif tipo_chunk == b"tRNS":
            trns = cuerpo
        elif tipo_chunk == b"IDAT":
            idat += cuerpo
        elif tipo_chunk == b"IEND":
            break
    if entrelazado:
        raise ValueError("PNG entrelazado no soportado")
    canales = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[tipo]
    crudo = zlib.decompress(bytes(idat))
    bpp = max(1, canales * profundidad // 8)
    fila_bytes = (w * canales * profundidad + 7) // 8
    salida = bytearray()
    anterior = bytearray(fila_bytes)
    p = 0
    for _y in range(h):
        filtro = crudo[p]
        p += 1
        fila = bytearray(crudo[p:p + fila_bytes])
        p += fila_bytes
        if filtro == 1:
            # Suma prefija por canales con enteros grandes (sin
            # bucle por byte: en la H700 eran segundos por fondo).
            fila = bytearray(_suma_prefija(bytes(fila), bpp))
        elif filtro == 2:
            fila = bytearray(_suma_bytes(bytes(fila), bytes(anterior)))
        elif filtro == 3:
            for i in range(fila_bytes):
                izq = fila[i - bpp] if i >= bpp else 0
                fila[i] = (fila[i] + (izq + anterior[i]) // 2) & 0xFF
        elif filtro == 4:
            for i in range(fila_bytes):
                a = fila[i - bpp] if i >= bpp else 0
                b = anterior[i]
                c = anterior[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                fila[i] = (fila[i] + pred) & 0xFF
        salida += fila
        anterior = fila
    # Normalizar a 8 bits por canal
    if profundidad == 16:
        salida = bytearray(salida[i] for i in range(0, len(salida), 2))
    elif profundidad < 8:
        # Escala de grises / paleta de pocos bits: expandir
        mascara = (1 << profundidad) - 1
        expandido = bytearray()
        por_fila = (w * profundidad + 7) // 8
        for y in range(h):
            fila = salida[y * por_fila:(y + 1) * por_fila]
            for x in range(w):
                bit = x * profundidad
                byte = fila[bit // 8]
                despl = 8 - profundidad - (bit % 8)
                expandido.append(((byte >> despl) & mascara) * 255 // mascara
                                 if tipo == 0 else (byte >> despl) & mascara)
        salida = expandido
    if tipo == 3:  # paleta -> RGB/RGBA
        if trns:
            rgba = bytearray(w * h * 4)
            for i, idx in enumerate(salida):
                rgba[i * 4:i * 4 + 3] = paleta[idx * 3:idx * 3 + 3]
                rgba[i * 4 + 3] = trns[idx] if idx < len(trns) else 255
            return _Imagen("RGBA", (w, h), rgba)
        rgb = bytearray(w * h * 3)
        for i, idx in enumerate(salida):
            rgb[i * 3:i * 3 + 3] = paleta[idx * 3:idx * 3 + 3]
        return _Imagen("RGB", (w, h), rgb)
    modo = {0: "L", 2: "RGB", 4: "LA", 6: "RGBA"}[tipo]
    if modo == "LA":
        return _Imagen("LA", (w, h), salida).convert("RGBA")
    return _Imagen(modo, (w, h), salida)


def _instalar_pil():
    if not FORCE:
        try:
            import PIL.Image  # noqa
            log("PIL real presente")
            return
        except Exception:
            pass
    pil = types.ModuleType("PIL")
    imagen = types.ModuleType("PIL.Image")
    imagen.Image = _Imagen
    imagen.FLIP_TOP_BOTTOM = _Imagen.FLIP_TOP_BOTTOM
    imagen.FLIP_LEFT_RIGHT = _Imagen.FLIP_LEFT_RIGHT
    imagen.LANCZOS = _Imagen.LANCZOS
    imagen.NEAREST = _Imagen.NEAREST
    imagen.BILINEAR = _Imagen.BILINEAR

    def _open(origen):
        if hasattr(origen, "read"):
            datos = origen.read()
        else:
            with open(origen, "rb") as f:
                datos = f.read()
        return _decodificar_png(datos)

    imagen.open = _open
    imagen.frombytes = lambda mode, size, datos: _Imagen(mode, size, datos)
    imagen.fromstring = imagen.frombytes
    imagen.new = lambda mode, size, color=0: _Imagen(
        mode, size, bytes([color if isinstance(color, int) else 0]) *
        (size[0] * size[1] * {"L": 1, "RGB": 3, "RGBA": 4}[mode]))
    pil.Image = imagen
    plugin = types.ModuleType("PIL.PngImagePlugin")
    pil.PngImagePlugin = plugin
    sys.modules["PIL"] = pil
    sys.modules["PIL.Image"] = imagen
    sys.modules["PIL.PngImagePlugin"] = plugin
    log("PIL sustituido por decodificador PNG propio")


# ---------------------------------------------------------------- GLU
def _instalar_glu():
    """OpenGL.GLU en Python puro sobre OpenGL.GL (gl4es en la RG)."""
    import math
    glu = types.ModuleType("OpenGL.GLU")
    glu.__all__ = ["gluPerspective", "gluLookAt", "gluOrtho2D",
                   "gluBuild2DMipmaps", "gluErrorString"]

    def _gl():
        from OpenGL import GL
        return GL

    def gluPerspective(fovy, aspect, znear, zfar):
        GL = _gl()
        f = 1.0 / math.tan(math.radians(fovy) / 2.0)
        m = [f / aspect, 0, 0, 0,
             0, f, 0, 0,
             0, 0, (zfar + znear) / (znear - zfar), -1,
             0, 0, 2 * zfar * znear / (znear - zfar), 0]
        GL.glMultMatrixf(m)

    def gluLookAt(ex, ey, ez, cx, cy, cz, ux, uy, uz):
        GL = _gl()

        def norm(v):
            l = math.sqrt(sum(x * x for x in v)) or 1.0
            return [x / l for x in v]

        def cross(a, b):
            return [a[1] * b[2] - a[2] * b[1],
                    a[2] * b[0] - a[0] * b[2],
                    a[0] * b[1] - a[1] * b[0]]

        f = norm([cx - ex, cy - ey, cz - ez])
        s = norm(cross(f, [ux, uy, uz]))
        u = cross(s, f)
        m = [s[0], u[0], -f[0], 0,
             s[1], u[1], -f[1], 0,
             s[2], u[2], -f[2], 0,
             0, 0, 0, 1]
        GL.glMultMatrixf(m)
        GL.glTranslatef(-ex, -ey, -ez)

    def gluOrtho2D(left, right, bottom, top):
        _gl().glOrtho(left, right, bottom, top, -1, 1)

    def gluBuild2DMipmaps(target, components, w, h, format_, tipo, datos):
        GL = _gl()
        GL.glTexImage2D(target, 0, components, w, h, 0, format_, tipo, datos)
        try:
            GL.glGenerateMipmap(target)
        except Exception:
            GL.glTexParameteri(target, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        return 0

    glu.gluPerspective = gluPerspective
    glu.gluLookAt = gluLookAt
    glu.gluOrtho2D = gluOrtho2D
    glu.gluBuild2DMipmaps = gluBuild2DMipmaps
    glu.gluErrorString = lambda e: "GL error %s" % e
    sys.modules["OpenGL.GLU"] = glu
    log("OpenGL.GLU en Python puro (sin libGLU)")


# ---------------------------------------------------------------- superficie
class SuperficieFalsa:
    """Superficie RGBA minima con la interfaz que usa el juego."""

    def __init__(self, size, datos=None):
        self._size = size
        self._datos = bytearray(datos) if datos else bytearray(
            size[0] * size[1] * 4)

    def get_size(self):
        return self._size

    def get_width(self):
        return self._size[0]

    def get_height(self):
        return self._size[1]

    def blit(self, otra, pos):
        w, h = self._size
        ow, oh = otra.get_size()
        datos = otra._datos if isinstance(otra, SuperficieFalsa) else None
        if datos is None:
            return
        for y in range(oh):
            dy = pos[1] + y
            if 0 <= dy < h:
                o = y * ow * 4
                d = (dy * w + pos[0]) * 4
                n = min(ow, w - pos[0]) * 4
                if n > 0:
                    self._datos[d:d + n] = datos[o:o + n]

    def fill(self, color):
        r, g, b = color[:3]
        a = color[3] if len(color) > 3 else 255
        self._datos = bytearray(bytes((r, g, b, a))) * (
            self._size[0] * self._size[1])


def _tobytes(superficie, formato="RGBA", flipped=False):
    if isinstance(superficie, SuperficieFalsa):
        w, h = superficie.get_size()
        datos = bytes(superficie._datos)
        if flipped:
            fila = w * 4
            datos = b"".join(datos[y * fila:(y + 1) * fila]
                             for y in range(h - 1, -1, -1))
        if formato == "RGB":
            datos = b"".join(datos[i:i + 3]
                             for i in range(0, len(datos), 4))
        return datos
    raise TypeError("superficie no soportada por el shim: %r" % superficie)


# ---------------------------------------------------------------- fuente
def _instalar_fuente(pygame):
    """pygame.font desde la fuente bitmap pre-renderizada."""
    try:
        if not FORCE:
            pygame.font.Font  # toca el atributo: MissingModule falla aqui
            log("pygame.font real presente")
            return
    except Exception:
        pass
    import fuente_datos
    datos = fuente_datos.cargar()

    class FuenteBitmap:
        def __init__(self, fichero, tamano):
            nombre = os.path.basename(fichero or "default.ttf")
            clave = (nombre, int(tamano))
            if clave not in datos:
                # Tamano no pre-renderizado: el mas cercano de esa fuente
                candidatos = [k for k in datos if k[0] == nombre] or list(datos)
                clave = min(candidatos, key=lambda k: abs(k[1] - tamano))
            self._fuente = datos[clave]
            self._tamano = clave[1]

        def set_bold(self, v):
            pass

        def set_italic(self, v):
            pass

        def set_underline(self, v):
            pass

        def get_height(self):
            return self._fuente["altura"]

        def get_linesize(self):
            return self._fuente["altura"]

        def size(self, texto):
            glifos = self._fuente["glifos"]
            ancho = sum(glifos.get(ch, glifos["?"])[0] for ch in texto)
            return (ancho, self._fuente["altura"])

        def render(self, texto, antialias, color, fondo=None):
            glifos = self._fuente["glifos"]
            alto = self._fuente["altura"]
            ancho = max(1, self.size(texto)[0])
            salida = bytearray(ancho * alto * 4)
            r, g, b = color[:3]
            x = 0
            for ch in texto:
                gw, gh, alfa = glifos.get(ch, glifos["?"])
                for yy in range(min(gh, alto)):
                    base_o = yy * gw
                    base_d = (yy * ancho + x) * 4
                    for xx in range(gw):
                        a = alfa[base_o + xx]
                        if a:
                            o = base_d + xx * 4
                            salida[o] = r
                            salida[o + 1] = g
                            salida[o + 2] = b
                            salida[o + 3] = a
                x += gw
            return SuperficieFalsa((ancho, alto), salida)

    modulo = types.ModuleType("pygame.font")
    modulo.init = lambda: None
    modulo.quit = lambda: None
    modulo.get_init = lambda: True
    modulo.Font = FuenteBitmap
    modulo.SysFont = lambda nombre, tamano, **k: FuenteBitmap(
        "international.ttf", tamano)  # la del sistema tendria acentos
    pygame.font = modulo
    sys.modules["pygame.font"] = modulo
    log("pygame.font sustituido por fuente bitmap original pre-renderizada")


# ---------------------------------------------------------------- audio
def _instalar_audio(pygame):
    """pygame.mixer sobre SDL2_mixer directo por ctypes."""
    try:
        if not FORCE:
            pygame.mixer.init
            log("pygame.mixer real presente")
            return
    except Exception:
        pass

    estado = {"lib": None, "abierto": False, "fin_evento": None,
              "musica": None, "volumen_musica": 1.0,
              # Reloj de posicion: SDL2_mixer no da la posicion de
              # la musica en todos los formatos y el juego la usa
              # para mover las notas (Song.getPosition). Sin esto
              # get_pos devolvia -1 y la pista no avanzaba.
              "inicio": None, "pausado_en": None, "acumulado": 0.0,
              "sonando": False, "callback_fin": None, "buffer_ms": 0.0,
              "canal_sonido": {}}

    def _cargar_lib():
        if estado["lib"] is not None:
            return estado["lib"]
        candidatos = []
        renpy = os.environ.get("FOF_RENPY", "")
        if renpy:
            for raiz, _dirs, ficheros in os.walk(renpy):
                for f in ficheros:
                    if f.startswith("libSDL2_mixer"):
                        candidatos.append(os.path.join(raiz, f))
        candidatos += ["libSDL2_mixer-2.0.so.0", "libSDL2_mixer.so"]
        for cand in candidatos:
            try:
                lib = ctypes.CDLL(cand)
                # Sin restype, ctypes trunca los punteros a int y
                # Mix_PlayMusic segfaulta en 64 bits.
                lib.Mix_LoadMUS.restype = ctypes.c_void_p
                lib.Mix_LoadWAV.restype = ctypes.c_void_p
                log("SDL2_mixer cargado:", cand)
                estado["lib"] = lib
                return lib
            except Exception as e:
                log("SDL2_mixer no cargo", cand, e)
        estado["lib"] = False
        return False

    def _init(frecuencia=44100, tamano=-16, canales=2, buffer=2048):
        lib = _cargar_lib()
        if not lib:
            raise RuntimeError("sin SDL2_mixer")
        if estado["abierto"]:
            return
        # Mix_OpenAudio(frequency, format, channels, chunksize)
        formato = 0x8010 if tamano == -16 else 0x8008  # AUDIO_S16LSB/S8
        if lib.Mix_OpenAudio(frecuencia, formato, canales, buffer) != 0:
            raise RuntimeError("Mix_OpenAudio fallo")
        lib.Mix_AllocateChannels(16)
        estado["buffer_ms"] = buffer * 1000.0 / max(1, frecuencia)
        estado["abierto"] = True
        # Evento de fin de musica, como pygame.mixer.music.set_endevent.
        def _al_terminar():
            estado["sonando"] = False
            if estado["fin_evento"] is not None:
                try:
                    pygame.event.post(
                        pygame.event.Event(estado["fin_evento"]))
                except Exception:
                    pass
        estado["callback_fin"] = ctypes.CFUNCTYPE(None)(_al_terminar)
        try:
            lib.Mix_HookMusicFinished(estado["callback_fin"])
        except Exception as e:
            log("Mix_HookMusicFinished no disponible:", e)

    class _Musica:
        def load(self, fichero):
            lib = _cargar_lib()
            if estado["musica"]:
                lib.Mix_HaltMusic()
                lib.Mix_FreeMusic(ctypes.c_void_p(estado["musica"]))
                estado["musica"] = None
            estado["musica"] = lib.Mix_LoadMUS(
                os.fsencode(fichero)) if lib else None
            if lib and not estado["musica"]:
                raise RuntimeError("Mix_LoadMUS fallo: %s" % fichero)

        def play(self, loops=0, pos=0.0):
            lib = _cargar_lib()
            if lib and estado["musica"]:
                lib.Mix_PlayMusic(ctypes.c_void_p(estado["musica"]),
                                  -1 if loops < 0 else loops)
                if pos:
                    try:
                        lib.Mix_SetMusicPosition(ctypes.c_double(pos))
                    except Exception:
                        pass
                estado["inicio"] = time.monotonic()
                estado["pausado_en"] = None
                # pos es el punto de inicio dentro de la pista; el
                # reloj debe devolverlo, no empezar siempre en 0.
                estado["acumulado"] = -float(pos or 0.0)
                estado["sonando"] = True

        def stop(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_HaltMusic()
            estado["sonando"] = False
            estado["inicio"] = None

        def pause(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_PauseMusic()
            if estado["inicio"] is not None and estado["pausado_en"] is None:
                estado["pausado_en"] = time.monotonic()

        def unpause(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_ResumeMusic()
            if estado["pausado_en"] is not None:
                estado["acumulado"] += time.monotonic() - estado["pausado_en"]
                estado["pausado_en"] = None

        def rewind(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_RewindMusic()
            estado["inicio"] = time.monotonic()
            estado["pausado_en"] = None
            estado["acumulado"] = 0.0

        def fadeout(self, ms):
            lib = _cargar_lib()
            if lib:
                lib.Mix_FadeOutMusic(int(ms))

        def set_volume(self, volumen):
            estado["volumen_musica"] = volumen
            lib = _cargar_lib()
            if lib:
                lib.Mix_VolumeMusic(int(max(0.0, min(1.0, volumen)) * 128))

        def get_volume(self):
            return estado["volumen_musica"]

        def get_busy(self):
            lib = _cargar_lib()
            return bool(lib and lib.Mix_PlayingMusic())

        def get_pos(self):
            # Milisegundos desde que empezo a sonar, como pygame.
            if estado["inicio"] is None:
                return -1
            ahora = estado["pausado_en"] or time.monotonic()
            # Mix_PlayMusic encola en el buffer: lo audible va
            # buffer_ms por detras del reloj de llamada.
            return max(0, int((ahora - estado["inicio"]
                        - estado["acumulado"]) * 1000
                        - estado.get("buffer_ms", 0.0)))

        def set_endevent(self, evento):
            estado["fin_evento"] = evento

        def get_endevent(self):
            return estado["fin_evento"]

    def _registrar_canal(canal, sonido):
        anterior = estado["canal_sonido"].get(canal)
        if anterior is not None and anterior is not sonido:
            anterior._canales.discard(canal)
        estado["canal_sonido"][canal] = sonido
        sonido._canales.add(canal)

    class Sound:
        def __init__(self, fichero):
            lib = _cargar_lib()
            self._chunk = lib.Mix_LoadWAV(os.fsencode(fichero)) if lib else None
            if lib and not self._chunk:
                raise RuntimeError("Mix_LoadWAV fallo: %s" % fichero)
            self._volumen = 1.0
            self._canales = set()

        def play(self, loops=0, maxtime=0, fade_ms=0):
            lib = _cargar_lib()
            if lib and self._chunk:
                canal = lib.Mix_PlayChannel(-1, ctypes.c_void_p(self._chunk),
                                            loops)
                if canal >= 0:
                    _registrar_canal(canal, self)
                    return Channel(canal)
            return None

        def stop(self):
            lib = _cargar_lib()
            if lib:
                for canal in list(self._canales):
                    # Solo parar si el canal sigue siendo nuestro:
                    # otro sonido pudo reutilizarlo despues.
                    if estado["canal_sonido"].get(canal) is self:
                        lib.Mix_HaltChannel(canal)
                        del estado["canal_sonido"][canal]
                    self._canales.discard(canal)

        def fadeout(self, ms):
            lib = _cargar_lib()
            if lib:
                for canal in list(self._canales):
                    if estado["canal_sonido"].get(canal) is self:
                        lib.Mix_FadeOutChannel(canal, int(ms))

        def set_volume(self, volumen):
            self._volumen = volumen
            lib = _cargar_lib()
            if lib and self._chunk:
                lib.Mix_VolumeChunk(ctypes.c_void_p(self._chunk),
                                    int(max(0.0, min(1.0, volumen)) * 128))

        def get_volume(self):
            return self._volumen

        def get_length(self):
            return 0.0

        def close(self):
            """Para este sonido y libera su chunk decodificado.

            Sin esto cada preescucha/partida dejaba la pista de
            guitarra entera en RAM (decenas de MB) para siempre.
            """
            self.stop()
            lib = _cargar_lib()
            if lib and self._chunk:
                try:
                    lib.Mix_FreeChunk(ctypes.c_void_p(self._chunk))
                except Exception:
                    pass
            self._chunk = None

        # Alias por si algun camino busca liberar explicitamente.
        free = close

    class Channel:
        def __init__(self, id):
            self._id = id

        def play(self, sonido, loops=0, maxtime=0, fade_ms=0):
            lib = _cargar_lib()
            if lib and sonido._chunk:
                canal = lib.Mix_PlayChannel(self._id,
                                    ctypes.c_void_p(sonido._chunk), loops)
                if canal >= 0:
                    _registrar_canal(canal, sonido)

        def stop(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_HaltChannel(self._id)
            anterior = estado["canal_sonido"].pop(self._id, None)
            if anterior is not None:
                anterior._canales.discard(self._id)

        def pause(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_Pause(self._id)

        def unpause(self):
            lib = _cargar_lib()
            if lib:
                lib.Mix_Resume(self._id)

        def fadeout(self, ms):
            lib = _cargar_lib()
            if lib:
                lib.Mix_FadeOutChannel(self._id, int(ms))

        def set_volume(self, volumen):
            lib = _cargar_lib()
            if lib:
                lib.Mix_Volume(self._id,
                               int(max(0.0, min(1.0, volumen)) * 128))

        def get_busy(self):
            lib = _cargar_lib()
            return bool(lib and lib.Mix_Playing(self._id))

        def queue(self, sonido):
            self.play(sonido)

    modulo = types.ModuleType("pygame.mixer")
    modulo.pre_init = lambda *a, **k: None
    modulo.init = _init
    modulo.quit = lambda: None
    modulo.get_init = lambda: (44100, -16, 2) if estado["abierto"] else None
    modulo.get_num_channels = lambda: 16
    modulo.set_num_channels = lambda n: None
    modulo.pause = lambda: _cargar_lib() and estado["lib"].Mix_Pause(-1)
    modulo.unpause = lambda: _cargar_lib() and estado["lib"].Mix_Resume(-1)
    modulo.stop = lambda: _cargar_lib() and estado["lib"].Mix_HaltChannel(-1)
    modulo.music = _Musica()
    modulo.Sound = Sound
    modulo.Channel = Channel
    pygame.mixer = modulo
    sys.modules["pygame.mixer"] = modulo
    log("pygame.mixer sustituido por SDL2_mixer directo")


# ---------------------------------------------------------------- imagen
def _instalar_imagen(pygame):
    """pygame.image.tobytes/load para nuestras superficies falsas."""
    try:
        if not FORCE:
            pygame.image.load
            # Aun con image real, tobytes debe aceptar SuperficieFalsa
            real_tobytes = pygame.image.tobytes

            def tobytes(s, formato="RGBA", flipped=False):
                if isinstance(s, SuperficieFalsa):
                    return _tobytes(s, formato, flipped)
                return real_tobytes(s, formato, flipped)

            pygame.image.tobytes = tobytes
            pygame.image.tostring = tobytes
            log("pygame.image real presente")
            return
    except Exception:
        pass
    modulo = types.ModuleType("pygame.image")
    modulo.tobytes = _tobytes
    modulo.tostring = _tobytes
    modulo.frombytes = lambda datos, size, formato: SuperficieFalsa(size, datos)
    modulo.fromstring = modulo.frombytes

    def _load(fichero):
        with open(fichero, "rb") as f:
            img = _decodificar_png(f.read()).convert("RGBA")
        return SuperficieFalsa(img.size, img.tobytes())

    modulo.load = _load
    modulo.save = lambda s, f: None
    pygame.image = modulo
    sys.modules["pygame.image"] = modulo
    log("pygame.image sustituido (PNG propio)")


def instalar(pygame):
    """Instala todos los sustitutos necesarios antes de importar el juego."""
    if AQUI not in sys.path:
        sys.path.insert(0, AQUI)
    _instalar_numpy()
    _instalar_asyncore()
    _instalar_pil()
    _instalar_glu()
    _instalar_imagen(pygame)
    _instalar_fuente(pygame)
    _instalar_audio(pygame)
    _registrar_handler_array()
    # Superficie falsa solo si pygame no trae una usable
    try:
        if FORCE:
            raise RuntimeError
        pygame.Surface((1, 1))
    except Exception:
        pygame.Surface = lambda size, flags=0, depth=0: SuperficieFalsa(size)
        if not hasattr(pygame, "SRCALPHA"):
            pygame.SRCALPHA = 0x00010000
        log("pygame.Surface sustituido")


def _registrar_handler_array():
    """Handler PyOpenGL para la cache de vertices sin numpy."""
    if "numpy" in sys.modules and getattr(sys.modules["numpy"], "empty", None) is None:
        return
    try:
        from OpenGL.arrays import formathandler
    except Exception as e:
        log("handler array no registrado:", e)
        return

    class HandlerCache(formathandler.FormatHandler):
        HANDLED_TYPES = (_ArrayFalso,)
        isOutput = False

        @classmethod
        def from_param(cls, value, typeCode=None):
            return ctypes.byref(value._buf)

        @classmethod
        def dataPointer(cls, value):
            return ctypes.addressof(value._buf)

        @classmethod
        def voidDataPointer(cls, value):
            return ctypes.byref(value._buf)

        @classmethod
        def arrayToGLType(cls, value):
            return 0x1406  # GL_FLOAT

        @classmethod
        def arraySize(cls, value, typeCode=None):
            return value._filas * value._cols

        @classmethod
        def arrayByteCount(cls, value, typeCode=None):
            return ctypes.sizeof(value._buf)

        @classmethod
        def dims(cls, value):
            return (value._filas, value._cols)

        @classmethod
        def asArray(cls, value, typeCode=None):
            return value

    try:
        HandlerCache().register(_ArrayFalso)
        log("handler PyOpenGL para cache sin numpy registrado")
    except Exception as e:
        log("handler array fallo:", e)
