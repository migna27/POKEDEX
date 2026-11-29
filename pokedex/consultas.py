from django.db import connection, transaction

from .entities import Pokemon, Tipo, Zona

# de aqui salen las imagenes oficiales, solo cambia el numero de la pokedex
URL_SPRITE = 'https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{}.png'


def _consultar(sql, params=None):
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        return cursor.fetchall()


def listar_tipos():
    filas = _consultar('SELECT id, nombre FROM tipos ORDER BY nombre')
    return [Tipo(id=f[0], nombre=f[1]) for f in filas]


def listar_zonas():
    filas = _consultar('SELECT id, nombre FROM zonas ORDER BY nombre')
    return [Zona(id=f[0], nombre=f[1]) for f in filas]


def listar_pokemon(id=None):
    # si viene un id solo trae ese pokemon
    filtro = 'WHERE pokemon.id = %s' if id is not None else ''
    filas = _consultar(f'''
        SELECT pokemon.id, pokemon.numero_pokedex, pokemon.nombre, pokemon.descripcion,
               pokemon.altura, pokemon.peso, pokemon.foto_url, zonas.id, zonas.nombre
        FROM pokemon
        JOIN zonas ON zonas.id = pokemon.fk_zona
        {filtro}
        ORDER BY pokemon.numero_pokedex
    ''', [id] if id is not None else None)

    pokemons = {}
    for f in filas:
        pokemons[f[0]] = Pokemon(
            id=f[0],
            numero_pokedex=f[1],
            nombre=f[2],
            descripcion=f[3],
            altura=f[4],
            peso=f[5],
            foto_url=f[6],
            zona=Zona(id=f[7], nombre=f[8]),
        )

    # ordenado por pokemon_tipo.id para que el tipo principal salga primero
    tipos = _consultar('''
        SELECT pokemon_tipo.id_pokemon, tipos.id, tipos.nombre
        FROM pokemon_tipo
        JOIN tipos ON tipos.id = pokemon_tipo.id_tipo
        ORDER BY pokemon_tipo.id
    ''')
    for id_pokemon, id_tipo, nombre in tipos:
        if id_pokemon in pokemons:
            pokemons[id_pokemon].tipos.append(Tipo(id=id_tipo, nombre=nombre))

    return list(pokemons.values())


def buscar_pokemon(id):
    encontrados = listar_pokemon(id)
    return encontrados[0] if encontrados else None


def numero_ocupado(numero):
    return bool(_consultar('SELECT 1 FROM pokemon WHERE numero_pokedex = %s', [numero]))


def guardar_pokemon(pokemon):
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute('''
                INSERT INTO pokemon
                    (numero_pokedex, nombre, descripcion, altura, peso, foto_url, fk_zona)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', [
                pokemon.numero_pokedex,
                pokemon.nombre,
                pokemon.descripcion,
                pokemon.altura,
                pokemon.peso,
                pokemon.foto_url,
                pokemon.zona.id,
            ])
            pokemon.id = cursor.lastrowid

            for tipo in pokemon.tipos:
                cursor.execute(
                    'INSERT INTO pokemon_tipo (id_pokemon, id_tipo) VALUES (%s, %s)',
                    [pokemon.id, tipo.id],
                )

    return pokemon


def eliminar_pokemon(id):
    # pokemon_tipo tiene ON DELETE CASCADE, sus tipos se borran solos
    with connection.cursor() as cursor:
        cursor.execute('DELETE FROM pokemon WHERE id = %s', [id])
        return cursor.rowcount > 0
