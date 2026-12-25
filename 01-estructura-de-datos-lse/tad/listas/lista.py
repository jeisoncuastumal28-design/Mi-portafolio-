from tad.listas.nodos import Nodo_lista_simplemente_enlazada


class Lista_simplemente_enlazada:
    def __init__(self):
        self.cabeza = None

    def __str__(self):
        """Devuelve los datos de la lista en formato legible."""
        datos = []
        nodo_actual = self.cabeza

        while nodo_actual is not None:
            datos.append(f"|{nodo_actual.dato}|")
            nodo_actual = nodo_actual.siguiente

        return " " + " -> ".join(datos)

    def __len__(self):
        """Devuelve el número de datos que contiene la lista."""
        cantidad = 0
        nodo_actual = self.cabeza

        while nodo_actual is not None:
            cantidad += 1
            nodo_actual = nodo_actual.siguiente

        return cantidad

    def __iter__(self):
        """Itera sobre los datos de los nodos de la lista."""
        nodo_actual = self.cabeza

        while nodo_actual is not None:
            yield nodo_actual.dato
            nodo_actual = nodo_actual.siguiente

    def tipo_dato(self):

        #La lista vacía se considera homogénea porque no contiene elementos
        #que incumplan la condicion

        if self.es_vacia():
            return True

        # El primer nodo establece el tipo que deben tener los demás.
        tipo_referencia = type(self.cabeza.dato)
        nodo_actual = self.cabeza.siguiente

        while nodo_actual is not None:
            if type(nodo_actual.dato) is not tipo_referencia:
                return False
            nodo_actual = nodo_actual.siguiente

        return True

    def es_homogenea(self):
        return self.tipo_dato()


    def es_vacia(self):
        return True if self.cabeza is None else False
        

    def agregar(self, dato):
        nuevo_nodo = Nodo_lista_simplemente_enlazada(dato)
        if self.es_vacia():
            self.cabeza = nuevo_nodo
        else:
            nodo_actual = self.cabeza
            while nodo_actual.siguiente is not None:
                nodo_actual = nodo_actual.siguiente
            nodo_actual.siguiente = nuevo_nodo

    def insertar(self, nuevo_dato, pos=0):
        
        if not isinstance (pos, int) or pos < 0: 
            return False 

        if self.es_vacia():
            if pos != 0:
                return False
            self.cabeza = Nodo_lista_simplemente_enlazada(nuevo_dato)
            return True
        if type(nuevo_dato) is not type(self.cabeza.dato):
            return False

        if pos == 0 : 
            nuevo_nodo = Nodo_lista_simplemente_enlazada(nuevo_dato)
            nuevo_nodo.siguiente = self.cabeza
            self.cabeza= nuevo_nodo
            return True
            
        nodo_anterior = self.cabeza
        contador = 0 

        while contador  < pos-1 and nodo_anterior is not None: 
            nodo_anterior = nodo_anterior.siguiente
            contador += 1

        if contador != pos-1:
            return False
        
        nuevo_nodo = Nodo_lista_simplemente_enlazada (nuevo_dato)
        nuevo_nodo.siguiente = nodo_anterior.siguiente
        nodo_anterior.siguiente = nuevo_nodo

        return True 

    def suprimir_pos(self, pos):
        """Elimina el nodo que ocupa la posición indicada."""
        if not isinstance(pos, int) or pos < 0 or self.es_vacia():
            return False

        if pos == 0:
            self.cabeza = self.cabeza.siguiente
            return True

        nodo_anterior = self.cabeza
        contador = 0

        while contador < pos - 1 and nodo_anterior.siguiente is not None:
            nodo_anterior = nodo_anterior.siguiente
            contador += 1

        if contador != pos - 1 or nodo_anterior.siguiente is None:
            return False

        nodo_anterior.siguiente = nodo_anterior.siguiente.siguiente
        return True

    def suprimir_dato(self, dato):
        """Elimina todas las apariciones del dato indicado."""
        se_elimino = False

        while self.cabeza is not None and self.cabeza.dato == dato:
            self.cabeza = self.cabeza.siguiente
            se_elimino = True

        nodo_actual = self.cabeza
        while nodo_actual is not None and nodo_actual.siguiente is not None:
            if nodo_actual.siguiente.dato == dato:
                nodo_actual.siguiente = nodo_actual.siguiente.siguiente
                se_elimino = True
            else:
                nodo_actual = nodo_actual.siguiente

        return se_elimino







