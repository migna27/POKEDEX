class Pokemon:
    def __init__(
        self,
        id=None,
        numero_pokedex=None,
        nombre='',
        descripcion='',
        altura=None,
        peso=None,
        foto_url='',
        zona=None,
        tipos=None,
    ):
        self.id = id
        self.numero_pokedex = numero_pokedex
        self.nombre = nombre
        self.descripcion = descripcion
        self.altura = altura
        self.peso = peso
        self.foto_url = foto_url
        self.zona = zona
        self.tipos = tipos if tipos is not None else []

    def __str__(self):
        return f'#{self.numero_pokedex} {self.nombre}'
