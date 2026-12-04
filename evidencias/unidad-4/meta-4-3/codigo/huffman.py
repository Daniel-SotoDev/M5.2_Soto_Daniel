import heapq
import struct

FIRMA = b"HUF1"
CABECERA = struct.Struct("<4sQH")   # 14 bytes
ENTRADA = struct.Struct("<BI")      # 5 bytes por simbolo


class FormatoInvalidoError(ValueError):
    """El contenido no corresponde a un archivo .huff valido."""


class NodoHuffman:
    __slots__ = ("simbolo", "frecuencia", "izquierdo", "derecho", "orden")

    def __init__(self, simbolo, frecuencia, izquierdo=None, derecho=None, orden=0):
        self.simbolo = simbolo          # None en nodos internos
        self.frecuencia = frecuencia
        self.izquierdo = izquierdo
        self.derecho = derecho
        self.orden = orden              # clave de desempate

    def es_hoja(self):
        return self.izquierdo is None and self.derecho is None

    def __repr__(self):
        if self.es_hoja():
            return f"NodoHuffman({describir_simbolo(self.simbolo)}, {self.frecuencia})"
        return f"NodoHuffman(interno, {self.frecuencia})"


def describir_simbolo(simbolo):
    """Texto legible de un byte para tablas y figuras."""
    if 33 <= simbolo <= 126:
        return chr(simbolo)
    if simbolo == 32:
        return "espacio"
    return f"0x{simbolo:02X}"


# ---------------------------------------------------------------- frecuencias
def contar_frecuencias(datos):
    """Devuelve {byte: frecuencia} solo con los bytes que aparecen."""
    conteo = [0] * 256
    for byte in datos:
        conteo[byte] += 1
    return {simbolo: f for simbolo, f in enumerate(conteo) if f > 0}


# ---------------------------------------------------------------- arbol
def construir_arbol(frecuencias, pasos=None):

    if not frecuencias:
        return None

    cola = []
    for simbolo in sorted(frecuencias):
        nodo = NodoHuffman(simbolo, frecuencias[simbolo], orden=simbolo)
        heapq.heappush(cola, (nodo.frecuencia, nodo.orden, nodo))

    siguiente_orden = 256
    while len(cola) > 1:
        # Los dos nodos de menor frecuencia se unen en uno nuevo
        f1, _, izq = heapq.heappop(cola)
        f2, _, der = heapq.heappop(cola)
        padre = NodoHuffman(None, f1 + f2, izq, der, orden=siguiente_orden)
        siguiente_orden += 1
        heapq.heappush(cola, (padre.frecuencia, padre.orden, padre))
        if pasos is not None:
            pasos.append((izq, der, padre))

    return cola[0][2]


def generar_codigos(raiz):
    """Recorre el arbol: izquierda agrega '0' y derecha agrega '1'."""
    if raiz is None:
        return {}
    if raiz.es_hoja():
        # Con un solo simbolo distinto se usa un codigo de un bit
        return {raiz.simbolo: "0"}

    codigos = {}
    pila = [(raiz, "")]
    while pila:
        nodo, prefijo = pila.pop()
        if nodo.es_hoja():
            codigos[nodo.simbolo] = prefijo
        else:
            pila.append((nodo.derecho, prefijo + "1"))
            pila.append((nodo.izquierdo, prefijo + "0"))
    return codigos


def bits_codificados(frecuencias, codigos):
    """Bits teoricos del mensaje: suma de frecuencia * longitud del codigo."""
    return sum(f * len(codigos[s]) for s, f in frecuencias.items())


# ---------------------------------------------------------------- codificacion
def codificar(datos, codigos):
    """Convierte los bytes en un flujo de bits empaquetado.

    Devuelve (bytes_codificados, total_de_bits). El ultimo byte se rellena
    con ceros a la derecha.
    """
    tabla = [None] * 256
    for simbolo, codigo in codigos.items():
        tabla[simbolo] = (int(codigo, 2), len(codigo))

    salida = bytearray()
    acumulador = 0
    pendientes = 0
    total_bits = 0
    for byte in datos:
        valor, longitud = tabla[byte]
        acumulador = (acumulador << longitud) | valor
        pendientes += longitud
        total_bits += longitud
        while pendientes >= 8:
            pendientes -= 8
            salida.append((acumulador >> pendientes) & 0xFF)
        acumulador &= (1 << pendientes) - 1   # conserva solo los bits sin escribir
    if pendientes:
        salida.append((acumulador << (8 - pendientes)) & 0xFF)
    return bytes(salida), total_bits


def decodificar(codificado, raiz, cantidad):
    """Recorre el arbol bit por bit hasta recuperar `cantidad` simbolos."""
    if cantidad == 0:
        return b""
    if raiz is None:
        raise FormatoInvalidoError("no hay arbol para decodificar")
    if raiz.es_hoja():
        if len(codificado) * 8 < cantidad:
            raise FormatoInvalidoError("faltan bits codificados")
        return bytes([raiz.simbolo]) * cantidad

    salida = bytearray()
    nodo = raiz
    for byte in codificado:
        for desplazamiento in range(7, -1, -1):
            if (byte >> desplazamiento) & 1:
                nodo = nodo.derecho
            else:
                nodo = nodo.izquierdo
            if nodo.izquierdo is None:   # llego a una hoja
                salida.append(nodo.simbolo)
                if len(salida) == cantidad:
                    return bytes(salida)  # el resto es relleno
                nodo = raiz
    raise FormatoInvalidoError("los datos terminan antes de lo esperado")


# ---------------------------------------------------------------- formato .huff
def comprimir_bytes(datos):
    """Devuelve el contenido completo del archivo .huff."""
    frecuencias = contar_frecuencias(datos)
    raiz = construir_arbol(frecuencias)
    codigos = generar_codigos(raiz)
    codificado, _ = codificar(datos, codigos)

    partes = [CABECERA.pack(FIRMA, len(datos), len(frecuencias))]
    for simbolo in sorted(frecuencias):
        partes.append(ENTRADA.pack(simbolo, frecuencias[simbolo]))
    partes.append(codificado)
    return b"".join(partes)


def leer_cabecera(contenido):
    """Valida la cabecera y la tabla. Devuelve (tamano, frecuencias, inicio_datos)."""
    if len(contenido) < CABECERA.size:
        raise FormatoInvalidoError("el archivo es demasiado corto")
    firma, tamano, k = CABECERA.unpack_from(contenido, 0)
    if firma != FIRMA:
        raise FormatoInvalidoError("la firma no es HUF1")
    if k > 256:
        raise FormatoInvalidoError("cantidad de simbolos fuera de rango")
    inicio = CABECERA.size + k * ENTRADA.size
    if len(contenido) < inicio:
        raise FormatoInvalidoError("la tabla de frecuencias esta incompleta")

    frecuencias = {}
    for i in range(k):
        simbolo, f = ENTRADA.unpack_from(contenido, CABECERA.size + i * ENTRADA.size)
        if simbolo in frecuencias or f == 0:
            raise FormatoInvalidoError("tabla de frecuencias inconsistente")
        frecuencias[simbolo] = f
    if sum(frecuencias.values()) != tamano:
        raise FormatoInvalidoError("las frecuencias no coinciden con el tamano original")
    return tamano, frecuencias, inicio


def descomprimir_bytes(contenido):
    """Reconstruye el arbol con la tabla guardada y recupera los bytes originales."""
    tamano, frecuencias, inicio = leer_cabecera(contenido)
    raiz = construir_arbol(frecuencias)
    codigos = generar_codigos(raiz)
    esperados = (bits_codificados(frecuencias, codigos) + 7) // 8
    codificado = contenido[inicio:]
    if len(codificado) != esperados:
        raise FormatoInvalidoError(
            f"se esperaban {esperados} bytes de datos y hay {len(codificado)}")
    return decodificar(codificado, raiz, tamano)


def comprimir_archivo(ruta_entrada, ruta_salida):
    with open(ruta_entrada, "rb") as f:
        datos = f.read()
    contenido = comprimir_bytes(datos)
    with open(ruta_salida, "wb") as f:
        f.write(contenido)
    return metricas(datos, contenido)


def descomprimir_archivo(ruta_entrada, ruta_salida):
    with open(ruta_entrada, "rb") as f:
        contenido = f.read()
    datos = descomprimir_bytes(contenido)
    with open(ruta_salida, "wb") as f:
        f.write(datos)
    return datos


# ---------------------------------------------------------------- metricas
def metricas(datos, contenido_huff):
    """Metricas de un resultado ya comprimido."""
    frecuencias = contar_frecuencias(datos)
    codigos = generar_codigos(construir_arbol(frecuencias))
    bits = bits_codificados(frecuencias, codigos)
    original = len(datos)
    comprimido = len(contenido_huff)
    metadatos = CABECERA.size + len(frecuencias) * ENTRADA.size
    return {
        "tamano_original": original,
        "tamano_comprimido": comprimido,
        "simbolos_distintos": len(frecuencias),
        "bits_originales": original * 8,
        "bits_codificados": bits,
        "bytes_datos": (bits + 7) // 8,
        "bytes_metadatos": metadatos,
        "bytes_ahorrados": original - comprimido,
        "reduccion_porcentaje": (1 - comprimido / original) * 100 if original else 0.0,
        "bits_por_simbolo": bits / original if original else 0.0,
    }
