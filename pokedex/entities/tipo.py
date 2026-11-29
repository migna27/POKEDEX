from django.utils.text import slugify


class Tipo:
    """representa un tipo elemental de pokemon."""

    def __init__(self, id=None, nombre=''):
        self.id = id
        self.nombre = nombre

    def clase_css(self):
        """convierte el nombre a una clase css valida (ej. electrico -> electrico)."""
        return slugify(self.nombre)

    def a_diccionario(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
        }

    def __str__(self):
        return self.nombre
