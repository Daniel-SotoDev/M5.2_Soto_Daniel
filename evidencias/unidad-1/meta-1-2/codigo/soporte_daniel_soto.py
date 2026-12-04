from dataclasses import dataclass


MAX_SOLICITUDES = 50


# Registro para una solicitud
@dataclass
class Solicitud:
    id: int
    nombre: str
    problema: str
    estado: str = "Pendiente"


# Cola circular FIFO
class ColaCircular:
    def __init__(self, capacidad):
        self.datos = [None] * capacidad
        self.capacidad = capacidad
        self.frente = 0
        self.final = 0
        self.cantidad = 0

    def esta_vacia(self):
        return self.cantidad == 0

    def esta_llena(self):
        return self.cantidad == self.capacidad

    # Inserta al final de la cola
    def encolar(self, indice):
        if self.esta_llena():
            return False

        self.datos[self.final] = indice
        self.final = (self.final + 1) % self.capacidad
        self.cantidad += 1
        return True

    # Elimina desde el frente
    def desencolar(self):
        if self.esta_vacia():
            return None

        indice = self.datos[self.frente]
        self.datos[self.frente] = None
        self.frente = (self.frente + 1) % self.capacidad
        self.cantidad -= 1
        return indice

    # Obtiene indices en orden FIFO
    def obtener_indices(self):
        resultado = []

        for i in range(self.cantidad):
            posicion = (self.frente + i) % self.capacidad
            resultado.append(self.datos[posicion])

        return resultado

    # Elimina un indice especifico
    def eliminar_indice(self, indice_eliminar):
        actuales = [
            indice
            for indice in self.obtener_indices()
            if indice != indice_eliminar
        ]

        self.datos = [None] * self.capacidad
        self.frente = 0
        self.final = 0
        self.cantidad = 0

        for indice in actuales:
            self.encolar(indice)


# Pila LIFO
class Pila:
    def __init__(self, capacidad):
        self.datos = [None] * capacidad
        self.capacidad = capacidad
        self.cima = -1

    def esta_vacia(self):
        return self.cima == -1

    def esta_llena(self):
        return self.cima == self.capacidad - 1

    # Inserta en la cima
    def apilar(self, indice):
        if self.esta_llena():
            return False

        self.cima += 1
        self.datos[self.cima] = indice
        return True

    # Elimina desde la cima
    def desapilar(self):
        if self.esta_vacia():
            return None

        indice = self.datos[self.cima]
        self.datos[self.cima] = None
        self.cima -= 1
        return indice

    # Obtiene indices desde la cima
    def obtener_indices(self):
        return [
            self.datos[i]
            for i in range(self.cima, -1, -1)
        ]

    # Elimina un indice especifico
    def eliminar_indice(self, indice_eliminar):
        actuales = [
            self.datos[i]
            for i in range(self.cima + 1)
            if self.datos[i] != indice_eliminar
        ]

        self.datos = [None] * self.capacidad
        self.cima = -1

        for indice in actuales:
            self.apilar(indice)


# Arreglo principal
registros = [None] * MAX_SOLICITUDES

total_registros = 0

pendientes = ColaCircular(MAX_SOLICITUDES)

atendidas = Pila(MAX_SOLICITUDES)


# Busca una solicitud por ID
def buscar_indice_por_id(id_solicitud):
    for i, solicitud in enumerate(registros):
        if solicitud is not None and solicitud.id == id_solicitud:
            return i

    return -1


# Busca una posicion libre
def buscar_espacio_libre():
    for i, solicitud in enumerate(registros):
        if solicitud is None:
            return i

    return -1


# Lee valores numericos
def leer_entero(mensaje):
    try:
        return int(input(mensaje))

    except ValueError:
        print("Valor invalido.")
        return None


# Registra una nueva solicitud
def registrar_solicitud():
    global total_registros

    if total_registros >= MAX_SOLICITUDES:
        print("\nNo hay espacio para mas solicitudes.")
        return

    id_solicitud = leer_entero(
        "\nID de solicitud: "
    )

    if id_solicitud is None:
        return

    if buscar_indice_por_id(id_solicitud) != -1:
        print("El ID ya existe.")
        return

    nombre = input(
        "Nombre del cliente: "
    ).strip()

    problema = input(
        "Descripcion del problema: "
    ).strip()

    if not nombre or not problema:
        print(
            "Nombre y problema son obligatorios."
        )
        return

    indice = buscar_espacio_libre()

    registros[indice] = Solicitud(
        id_solicitud,
        nombre,
        problema
    )

    total_registros += 1

    pendientes.encolar(indice)

    print(
        "Solicitud registrada correctamente."
    )


# Atiende en orden FIFO
def atender_siguiente():
    indice = pendientes.desencolar()

    if indice is None:
        print(
            "\nNo hay solicitudes pendientes."
        )
        return

    solicitud = registros[indice]

    if solicitud is None:
        print(
            "\nEl registro ya no esta disponible."
        )
        return

    solicitud.estado = "Atendida"

    atendidas.apilar(indice)

    print(
        f"\nSolicitud atendida: "
        f"{solicitud.id}"
    )

    print(
        f"Cliente: {solicitud.nombre}"
    )


# Deshace la ultima atencion
def deshacer_ultima_atencion():
    indice = atendidas.desapilar()

    if indice is None:
        print(
            "\nNo hay atenciones para deshacer."
        )
        return

    solicitud = registros[indice]

    if solicitud is None:
        print(
            "\nEl registro ya no esta disponible."
        )
        return

    solicitud.estado = "Pendiente"

    pendientes.encolar(indice)

    print(
        f"\nLa solicitud {solicitud.id} "
        f"regreso a pendientes."
    )


# Consulta una solicitud por ID
def consultar_solicitud():
    id_solicitud = leer_entero(
        "\nID a consultar: "
    )

    if id_solicitud is None:
        return

    indice = buscar_indice_por_id(
        id_solicitud
    )

    if indice == -1:
        print(
            "Solicitud no encontrada."
        )
        return

    solicitud = registros[indice]

    print(
        f"\nID: {solicitud.id}"
    )

    print(
        f"Cliente: {solicitud.nombre}"
    )

    print(
        f"Problema: {solicitud.problema}"
    )

    print(
        f"Estado: {solicitud.estado}"
    )


# Muestra todos los registros
def listar_registros():
    if total_registros == 0:
        print(
            "\nNo hay solicitudes registradas."
        )
        return

    print(
        "\n--- REGISTROS ---"
    )

    for solicitud in registros:

        if solicitud is not None:

            print(
                f"ID: {solicitud.id} | "
                f"Cliente: {solicitud.nombre} | "
                f"Estado: {solicitud.estado}"
            )


# Elimina un registro
def eliminar_solicitud():
    global total_registros

    id_solicitud = leer_entero(
        "\nID a eliminar: "
    )

    if id_solicitud is None:
        return

    indice = buscar_indice_por_id(
        id_solicitud
    )

    if indice == -1:
        print(
            "Solicitud no encontrada."
        )
        return

    pendientes.eliminar_indice(indice)

    atendidas.eliminar_indice(indice)

    registros[indice] = None

    total_registros -= 1

    print(
        "Solicitud eliminada correctamente."
    )


# Muestra la cola
def mostrar_cola():
    indices = pendientes.obtener_indices()

    if not indices:
        print(
            "\nLa cola esta vacia."
        )
        return

    print(
        "\n--- COLA DE PENDIENTES (FIFO) ---"
    )

    for posicion, indice in enumerate(
        indices,
        start=1
    ):

        solicitud = registros[indice]

        if solicitud is not None:

            print(
                f"{posicion}. "
                f"ID {solicitud.id} - "
                f"{solicitud.nombre}"
            )


# Muestra la pila
def mostrar_pila():
    indices = atendidas.obtener_indices()

    if not indices:
        print(
            "\nLa pila esta vacia."
        )
        return

    print(
        "\n--- PILA DE ATENDIDAS (LIFO) ---"
    )

    for indice in indices:

        solicitud = registros[indice]

        if solicitud is not None:

            print(
                f"ID {solicitud.id} - "
                f"{solicitud.nombre}"
            )


# Muestra el menu principal
def mostrar_menu():
    print(
        "\n=============================="
    )

    print(
        " SISTEMA DE SOPORTE TECNICO"
    )

    print(
        "=============================="
    )

    print(
        "1. Registrar solicitud"
    )

    print(
        "2. Atender siguiente solicitud"
    )

    print(
        "3. Deshacer ultima atencion"
    )

    print(
        "4. Consultar solicitud por ID"
    )

    print(
        "5. Listar registros"
    )

    print(
        "6. Eliminar solicitud"
    )

    print(
        "7. Mostrar cola de pendientes"
    )

    print(
        "8. Mostrar pila de atendidas"
    )

    print(
        "0. Salir"
    )


# Control principal
def main():

    while True:

        mostrar_menu()

        opcion = leer_entero(
            "Opcion: "
        )

        if opcion is None:
            continue

        if opcion == 1:
            registrar_solicitud()

        elif opcion == 2:
            atender_siguiente()

        elif opcion == 3:
            deshacer_ultima_atencion()

        elif opcion == 4:
            consultar_solicitud()

        elif opcion == 5:
            listar_registros()

        elif opcion == 6:
            eliminar_solicitud()

        elif opcion == 7:
            mostrar_cola()

        elif opcion == 8:
            mostrar_pila()

        elif opcion == 0:

            print(
                "\nPrograma finalizado."
            )

            break

        else:

            print(
                "\nOpcion no valida."
            )


if __name__ == "__main__":
    main()