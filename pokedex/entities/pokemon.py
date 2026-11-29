class Pokemon:
    """representa un pokemon con su zona y su lista de tipos."""

    URL_SPRITE = (
        'https://raw.githubusercontent.com/PokeAPI/sprites/master/'
        'sprites/pokemon/other/official-artwork/{}.png'
    )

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

    @classmethod
    def generar_url_foto(cls, numero_pokedex):
        """arma la url oficial del sprite usando el numero de la pokedex."""
        return cls.URL_SPRITE.format(numero_pokedex)

    def a_diccionario(self):
        """convierte el pokemon a un diccionario listo para responder en json."""
        return {
            'id': self.id,
            'numero_pokedex': self.numero_pokedex,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'altura': float(self.altura) if self.altura is not None else None,
            'peso': float(self.peso) if self.peso is not None else None,
            'foto_url': self.foto_url,
            'zona': self.zona.a_diccionario() if self.zona else None,
            'tipos': [tipo.a_diccionario() for tipo in self.tipos],
        }

    def a_datos_vista(self):
        """devuelve solo los datos que necesita javascript para mostrar la ficha."""
        return {
            'nombre': self.nombre,
            'numero': self.numero_pokedex,
            'foto': self.foto_url,
            'descripcion': self.descripcion,
            'tipos': [
                {'nombre': tipo.nombre, 'clase': tipo.clase_css()}
                for tipo in self.tipos
            ],
        }

    def __str__(self):
        return f'#{self.numero_pokedex} {self.nombre}'
