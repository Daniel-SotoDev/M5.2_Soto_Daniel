import heapq
import math
from collections import deque


class GrafoError(Exception):
    """Error controlado para operaciones invalidas sobre el grafo."""


class Grafo:
    """Grafo ponderado no dirigido con pesos no negativos."""

    def __init__(self):
        # Lista de adyacencia: {vertice: {vecino: peso}}
        self._adyacencia = {}
        self._num_aristas = 0

    # ------------------------------------------------------------------
    # Validaciones internas
    # ------------------------------------------------------------------
    def _validar_nombre(self, vertice):
        if not isinstance(vertice, str) or not vertice.strip():
            raise GrafoError("El nombre del vertice debe ser un texto no vacio.")

    def _validar_existe(self, vertice):
        if vertice not in self._adyacencia:
            raise GrafoError(f"El vertice '{vertice}' no existe en el grafo.")

    @staticmethod
    def _validar_peso(peso):
        # bool es subclase de int, por eso se excluye
        if isinstance(peso, bool) or not isinstance(peso, (int, float)):
            raise GrafoError(f"El peso debe ser numerico (se recibio {peso!r}).")
        if math.isnan(peso) or math.isinf(peso):
            raise GrafoError("El peso debe ser un numero finito.")
        if peso < 0:
            raise GrafoError(
                f"Peso negativo ({peso}) no permitido: Dijkstra requiere pesos >= 0."
            )

    # ------------------------------------------------------------------
    # Operaciones con vertices
    # ------------------------------------------------------------------
    def agregar_vertice(self, vertice):
        """Agrega un vertice nuevo sin conexiones."""
        self._validar_nombre(vertice)
        if vertice in self._adyacencia:
            raise GrafoError(f"El vertice '{vertice}' ya existe.")
        self._adyacencia[vertice] = {}

    def eliminar_vertice(self, vertice):
        """Elimina un vertice y todas las aristas que lo tocan."""
        self._validar_existe(vertice)
        # Solo se revisan los vecinos del vertice, no todo el grafo
        for vecino in self._adyacencia[vertice]:
            del self._adyacencia[vecino][vertice]
        self._num_aristas -= len(self._adyacencia[vertice])
        del self._adyacencia[vertice]

    def existe_vertice(self, vertice):
        return vertice in self._adyacencia

    # ------------------------------------------------------------------
    # Operaciones con aristas
    # ------------------------------------------------------------------
    def agregar_arista(self, origen, destino, peso):
        """Agrega una arista no dirigida con peso no negativo."""
        self._validar_existe(origen)
        self._validar_existe(destino)
        if origen == destino:
            raise GrafoError("No se permiten lazos (arista de un vertice a si mismo).")
        self._validar_peso(peso)
        if destino in self._adyacencia[origen]:
            raise GrafoError(f"La arista {origen} - {destino} ya existe.")
        # Al ser no dirigido se registra en ambos sentidos
        self._adyacencia[origen][destino] = peso
        self._adyacencia[destino][origen] = peso
        self._num_aristas += 1

    def eliminar_arista(self, origen, destino):
        """Elimina la arista entre dos vertices."""
        self._validar_existe(origen)
        self._validar_existe(destino)
        if destino not in self._adyacencia[origen]:
            raise GrafoError(f"La arista {origen} - {destino} no existe.")
        del self._adyacencia[origen][destino]
        del self._adyacencia[destino][origen]
        self._num_aristas -= 1

    def existe_arista(self, origen, destino):
        return origen in self._adyacencia and destino in self._adyacencia[origen]

    def obtener_peso(self, origen, destino):
        if not self.existe_arista(origen, destino):
            raise GrafoError(f"La arista {origen} - {destino} no existe.")
        return self._adyacencia[origen][destino]

    def obtener_vecinos(self, vertice):
        """Regresa una copia de los vecinos y sus pesos."""
        self._validar_existe(vertice)
        return dict(self._adyacencia[vertice])

    # ------------------------------------------------------------------
    # Informacion general
    # ------------------------------------------------------------------
    def numero_vertices(self):
        return len(self._adyacencia)

    def numero_aristas(self):
        return self._num_aristas

    def vertices(self):
        return list(self._adyacencia)

    def aristas(self):
        """Lista de aristas (u, v, peso) sin repetir el sentido inverso."""
        vistas = set()
        resultado = []
        for u, vecinos in self._adyacencia.items():
            for v, peso in vecinos.items():
                if (v, u) not in vistas:
                    vistas.add((u, v))
                    resultado.append((u, v, peso))
        return resultado

    def mostrar_lista_adyacencia(self):
        """Texto con la lista de adyacencia del grafo."""
        lineas = []
        for vertice, vecinos in self._adyacencia.items():
            if vecinos:
                conexiones = ", ".join(f"{v} ({p})" for v, p in vecinos.items())
            else:
                conexiones = "(sin conexiones)"
            lineas.append(f"{vertice} -> {conexiones}")
        return "\n".join(lineas)

    # ------------------------------------------------------------------
    # Recorridos
    # ------------------------------------------------------------------
    def bfs(self, inicio):
        """Busqueda en anchura con una cola (deque). Regresa el orden de visita."""
        self._validar_existe(inicio)
        visitados = {inicio}
        cola = deque([inicio])
        orden = []
        while cola:
            actual = cola.popleft()
            orden.append(actual)
            for vecino in self._adyacencia[actual]:
                if vecino not in visitados:
                    visitados.add(vecino)  # se marca al encolar
                    cola.append(vecino)
        return orden

    def dfs(self, inicio):
        """Busqueda en profundidad con pila explicita. Regresa el orden de visita."""
        self._validar_existe(inicio)
        visitados = set()
        pila = [inicio]
        orden = []
        while pila:
            actual = pila.pop()
            if actual in visitados:
                continue
            visitados.add(actual)
            orden.append(actual)
            # Se apilan en orden inverso para visitar primero al primer vecino
            for vecino in reversed(list(self._adyacencia[actual])):
                if vecino not in visitados:
                    pila.append(vecino)
        return orden

    # ------------------------------------------------------------------
    # Conectividad
    # ------------------------------------------------------------------
    def hay_camino(self, origen, destino):
        self._validar_existe(origen)
        self._validar_existe(destino)
        return destino in set(self.bfs(origen))

    def componentes_conexas(self):
        """Agrupa los vertices en componentes usando BFS."""
        visitados = set()
        componentes = []
        for vertice in self._adyacencia:
            if vertice not in visitados:
                componente = self.bfs(vertice)
                visitados.update(componente)
                componentes.append(componente)
        return componentes

    def es_conexo(self):
        if not self._adyacencia:
            return True
        return len(self.componentes_conexas()) == 1

    # ------------------------------------------------------------------
    # Ruta de menor costo
    # ------------------------------------------------------------------
    def dijkstra(self, origen, destino=None):
        
        self._validar_existe(origen)
        if destino is not None:
            self._validar_existe(destino)

        distancias = {origen: 0}
        previos = {origen: None}
        finalizados = set()
        contador = 0  # desempate estable dentro del heap
        heap = [(0, contador, origen)]

        while heap:
            dist_actual, _, actual = heapq.heappop(heap)
            if actual in finalizados:
                continue  # entrada obsoleta del heap
            finalizados.add(actual)
            if actual == destino:
                break
            for vecino, peso in self._adyacencia[actual].items():
                if vecino in finalizados:
                    continue
                nueva = dist_actual + peso
                if nueva < distancias.get(vecino, math.inf):
                    distancias[vecino] = nueva
                    previos[vecino] = actual
                    contador += 1
                    heapq.heappush(heap, (nueva, contador, vecino))
        return distancias, previos

    def ruta_minima(self, origen, destino):
        """
        Regresa (ruta, costo). Si no existe camino regresa ([], None).
        """
        distancias, previos = self.dijkstra(origen, destino)
        if destino not in distancias:
            return [], None
        ruta = []
        actual = destino
        while actual is not None:
            ruta.append(actual)
            actual = previos[actual]
        ruta.reverse()
        return ruta, distancias[destino]
