class Tipo:
    def __init__(self, id=None, nombre=''):
        self.id = id
        self.nombre = nombre

    def __str__(self):
        return self.nombre
