from collections import deque


class Nodo:
    """Nodo del arbol: guarda un valor y las referencias a sus dos hijos."""

    # __slots__ evita el diccionario interno de cada instancia
    __slots__ = ("valor", "izquierdo", "derecho")

    def __init__(self, valor):
        self.valor = valor
        self.izquierdo = None
        self.derecho = None

    def __repr__(self):
        return f"Nodo({self.valor})"


class ArbolBinarioBusqueda:
    """BST convencional (sin autobalanceo)."""

    def __init__(self, valores=None):
        self.raiz = None
        self._tamano = 0
        if valores is not None:
            for valor in valores:
                self.insertar(valor)

    def __len__(self):
        return self._tamano

    def esta_vacio(self):
        return self.raiz is None

    # ------------------------------------------------------------------
    # Insercion, busqueda y eliminacion (iterativas para soportar arboles
    # degenerados sin depender del limite de recursion)
    # ------------------------------------------------------------------
    def insertar(self, valor):
        """Inserta un valor respetando la propiedad del BST.

        Devuelve True si se inserto y False si el valor ya existia.
        """
        nuevo = Nodo(valor)
        if self.raiz is None:
            self.raiz = nuevo
            self._tamano += 1
            return True

        actual = self.raiz
        while True:
            if valor == actual.valor:
                return False  # duplicado: se rechaza
            if valor < actual.valor:
                if actual.izquierdo is None:
                    actual.izquierdo = nuevo
                    break
                actual = actual.izquierdo
            else:
                if actual.derecho is None:
                    actual.derecho = nuevo
                    break
                actual = actual.derecho
        self._tamano += 1
        return True

    def buscar(self, valor):
        """Devuelve True si el valor existe en el arbol."""
        actual = self.raiz
        while actual is not None:
            if valor == actual.valor:
                return True
            # Descarta el subarbol que no puede contener el valor
            actual = actual.izquierdo if valor < actual.valor else actual.derecho
        return False

    def ruta_busqueda(self, valor):
        """Devuelve (encontrado, lista de nodos visitados).

        Sirve para las pruebas de escritorio: la longitud de la ruta es el
        numero de nodos con los que se comparo el valor.
        """
        ruta = []
        actual = self.raiz
        while actual is not None:
            ruta.append(actual.valor)
            if valor == actual.valor:
                return True, ruta
            actual = actual.izquierdo if valor < actual.valor else actual.derecho
        return False, ruta

    def eliminar(self, valor):
        """Elimina un valor. Devuelve True si existia y False si no.

        Casos: hoja, un solo hijo y dos hijos (se usa el sucesor inorden,
        es decir, el minimo del subarbol derecho).
        """
        padre = None
        actual = self.raiz
        while actual is not None and actual.valor != valor:
            padre = actual
            actual = actual.izquierdo if valor < actual.valor else actual.derecho

        if actual is None:
            return False  # valor inexistente

        if actual.izquierdo is not None and actual.derecho is not None:
            # Caso 3: dos hijos. Se busca el sucesor y se copia su valor
            padre_sucesor = actual
            sucesor = actual.derecho
            while sucesor.izquierdo is not None:
                padre_sucesor = sucesor
                sucesor = sucesor.izquierdo
            actual.valor = sucesor.valor
            # El sucesor no tiene hijo izquierdo: se elimina como caso 1 o 2
            padre, actual = padre_sucesor, sucesor

        # Casos 1 y 2: el nodo tiene a lo mucho un hijo
        hijo = actual.izquierdo if actual.izquierdo is not None else actual.derecho
        if padre is None:
            self.raiz = hijo
        elif padre.izquierdo is actual:
            padre.izquierdo = hijo
        else:
            padre.derecho = hijo
        self._tamano -= 1
        return True

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------
    def minimo(self):
        """Valor mas pequeno (el nodo mas a la izquierda) o None si esta vacio."""
        if self.raiz is None:
            return None
        actual = self.raiz
        while actual.izquierdo is not None:
            actual = actual.izquierdo
        return actual.valor

    def maximo(self):
        """Valor mas grande (el nodo mas a la derecha) o None si esta vacio."""
        if self.raiz is None:
            return None
        actual = self.raiz
        while actual.derecho is not None:
            actual = actual.derecho
        return actual.valor

    def altura(self):
        """Altura en aristas, calculada nivel por nivel (sin recursion)."""
        if self.raiz is None:
            return -1
        altura = -1
        nivel = [self.raiz]
        while nivel:
            altura += 1
            siguiente = []
            for nodo in nivel:
                if nodo.izquierdo is not None:
                    siguiente.append(nodo.izquierdo)
                if nodo.derecho is not None:
                    siguiente.append(nodo.derecho)
            nivel = siguiente
        return altura

    def nodos_por_nivel(self):
        """Lista de listas con los valores de cada nivel (para reportes)."""
        if self.raiz is None:
            return []
        niveles = []
        nivel = [self.raiz]
        while nivel:
            niveles.append([n.valor for n in nivel])
            siguiente = []
            for nodo in nivel:
                if nodo.izquierdo is not None:
                    siguiente.append(nodo.izquierdo)
                if nodo.derecho is not None:
                    siguiente.append(nodo.derecho)
            nivel = siguiente
        return niveles

    # ------------------------------------------------------------------
    # Recorridos en profundidad (recursivos, programados manualmente)
    # ------------------------------------------------------------------
    def preorden(self):
        """Raiz -> Izquierda -> Derecha."""
        resultado = []
        self._preorden(self.raiz, resultado)
        return resultado

    def _preorden(self, nodo, resultado):
        if nodo is None:
            return
        resultado.append(nodo.valor)
        self._preorden(nodo.izquierdo, resultado)
        self._preorden(nodo.derecho, resultado)

    def inorden(self):
        """Izquierda -> Raiz -> Derecha. En un BST devuelve los valores ordenados."""
        resultado = []
        self._inorden(self.raiz, resultado)
        return resultado

    def _inorden(self, nodo, resultado):
        if nodo is None:
            return
        self._inorden(nodo.izquierdo, resultado)
        resultado.append(nodo.valor)
        self._inorden(nodo.derecho, resultado)

    def postorden(self):
        """Izquierda -> Derecha -> Raiz."""
        resultado = []
        self._postorden(self.raiz, resultado)
        return resultado

    def _postorden(self, nodo, resultado):
        if nodo is None:
            return
        self._postorden(nodo.izquierdo, resultado)
        self._postorden(nodo.derecho, resultado)
        resultado.append(nodo.valor)

    def inorden_iterativo(self):
        """Inorden con pila explicita; no depende del limite de recursion."""
        resultado = []
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izquierdo
            actual = pila.pop()
            resultado.append(actual.valor)
            actual = actual.derecho
        return resultado

    # ------------------------------------------------------------------
    # Recorrido por niveles (amplitud) con una cola
    # ------------------------------------------------------------------
    def por_niveles(self):
        resultado = []
        if self.raiz is None:
            return resultado
        cola = deque([self.raiz])
        while cola:
            nodo = cola.popleft()
            resultado.append(nodo.valor)
            if nodo.izquierdo is not None:
                cola.append(nodo.izquierdo)
            if nodo.derecho is not None:
                cola.append(nodo.derecho)
        return resultado
