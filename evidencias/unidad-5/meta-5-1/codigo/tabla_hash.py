from dataclasses import dataclass


@dataclass
class Producto:
    codigo: int
    nombre: str
    categoria: str
    precio: float


class TablaHash:
    def __init__(self, capacidad=10, umbral=0.75, redimensionar=True):
        if capacidad < 1:
            raise ValueError("la capacidad debe ser al menos 1")
        self.buckets = [[] for _ in range(capacidad)]
        self.umbral = umbral
        self.redimensionar = redimensionar
        self._cantidad = 0
        self.colisiones = 0          # inserciones que llegaron a una cubeta ocupada
        self.historial = []          # (capacidad anterior, capacidad nueva, registros)

    # ------------------------------------------------------------ consultas
    @property
    def capacidad(self):
        return len(self.buckets)

    def __len__(self):
        return self._cantidad

    def factor_carga(self):
        return self._cantidad / self.capacidad

    def contar_colisiones(self):
        """Registros que comparten cubeta con otro registro anterior."""
        return sum(len(c) - 1 for c in self.buckets if len(c) > 1)

    def cubeta_mas_larga(self):
        return max(len(c) for c in self.buckets)

    def cubetas_vacias(self):
        return sum(1 for c in self.buckets if not c)

    def __iter__(self):
        for cubeta in self.buckets:
            yield from cubeta

    # ------------------------------------------------------------ funcion hash
    @staticmethod
    def _validar_codigo(codigo):
        if isinstance(codigo, bool) or not isinstance(codigo, int):
            raise TypeError("el codigo debe ser un entero")
        if codigo < 0:
            raise ValueError("el codigo no puede ser negativo")

    def funcion_hash(self, codigo):
        # Metodo de division: el residuo es el indice de la cubeta
        return codigo % self.capacidad

    # ------------------------------------------------------------ operaciones
    def insertar(self, producto):
        """Agrega el producto. Devuelve False si el codigo ya existe."""
        self._validar_codigo(producto.codigo)
        cubeta = self.buckets[self.funcion_hash(producto.codigo)]
        for registro in cubeta:
            if registro.codigo == producto.codigo:
                return False                      # codigo duplicado
        if cubeta:
            self.colisiones += 1
        cubeta.append(producto)                   # encadenamiento separado
        self._cantidad += 1
        if self.redimensionar and self.factor_carga() > self.umbral:
            self._redimensionar(self.capacidad * 2)
        return True

    def buscar_con_comparaciones(self, codigo):
        """Devuelve (producto o None, claves comparadas)."""
        self._validar_codigo(codigo)
        comparaciones = 0
        for registro in self.buckets[self.funcion_hash(codigo)]:
            comparaciones += 1
            if registro.codigo == codigo:
                return registro, comparaciones
        return None, comparaciones

    def buscar(self, codigo):
        """Devuelve el producto o None si no existe."""
        self._validar_codigo(codigo)
        for registro in self.buckets[self.funcion_hash(codigo)]:
            if registro.codigo == codigo:
                return registro
        return None

    def contiene(self, codigo):
        return self.buscar(codigo) is not None

    def actualizar(self, codigo, nombre=None, categoria=None, precio=None):
        """Modifica los datos del producto; el codigo (clave) no cambia."""
        producto = self.buscar(codigo)
        if producto is None:
            return False
        if nombre is not None:
            producto.nombre = nombre
        if categoria is not None:
            producto.categoria = categoria
        if precio is not None:
            if precio < 0:
                raise ValueError("el precio no puede ser negativo")
            producto.precio = precio
        return True

    def eliminar(self, codigo):
        """Quita solo el registro con ese codigo. Devuelve False si no existe."""
        self._validar_codigo(codigo)
        cubeta = self.buckets[self.funcion_hash(codigo)]
        for i, registro in enumerate(cubeta):
            if registro.codigo == codigo:
                del cubeta[i]
                self._cantidad -= 1
                return True
        return False

    # ------------------------------------------------------------ rehashing
    def _redimensionar(self, nueva_capacidad):
        anteriores = self.buckets
        self.buckets = [[] for _ in range(nueva_capacidad)]
        for cubeta in anteriores:
            for registro in cubeta:
                # El indice se recalcula con la nueva capacidad
                self.buckets[registro.codigo % nueva_capacidad].append(registro)
        self.historial.append((len(anteriores), nueva_capacidad, self._cantidad))

    # ------------------------------------------------------------ texto
    def representar(self):
        lineas = []
        for i, cubeta in enumerate(self.buckets):
            cadena = " -> ".join(f"[{p.codigo}]" for p in cubeta) if cubeta else "[]"
            lineas.append(f"{i:>3} -> {cadena}")
        return "\n".join(lineas)


def busqueda_secuencial(productos, codigo):
    """Busqueda lineal en una lista; se usa solo para comparar."""
    for producto in productos:
        if producto.codigo == codigo:
            return producto
    return None
