class Nodo_lista_simplemente_enlazada:

    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None

    def __repr__(self):
        return f"Nodo({self.dato})"

    def __str__(self):
        return str(self.dato)
