class Zona:
    """representa una zona o habitat de la pokedex."""

    def __init__(self, id=None, nombre=''):
        self.id = id
        self.nombre = nombre

    def a_diccionario(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
        }

    def __str__(self):
        return self.nombre
