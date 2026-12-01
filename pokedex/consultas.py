from django.db import connection, transaction

from .entities import Pokemon, Tipo, Zona

# se conserva aqui por compatibilidad con codigo o plantillas existentes.
URL_SPRITE = Pokemon.URL_SPRITE

_SQL_BASE_POKEMON = '''
    SELECT
        pokemon.id,
        pokemon.numero_pokedex,
        pokemon.nombre,
        pokemon.descripcion,
        pokemon.altura,
        pokemon.peso,
        pokemon.foto_url,
        zonas.id,
        zonas.nombre
    FROM pokemon
    JOIN zonas ON zonas.id = pokemon.fk_zona
'''


def _consultar(sql, params=None):
    """ejecuta una consulta select y devuelve todas las filas."""
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        return cursor.fetchall()


def _construir_desde_fila(fila):
    """convierte una fila de la consulta sql en un objeto pokemon."""
    (
        id_pokemon,
        numero,
        nombre,
        descripcion,
        altura,
        peso,
        foto_url,
        id_zona,
        nombre_zona,
    ) = fila

    return Pokemon(
        id=id_pokemon,
        numero_pokedex=numero,
        nombre=nombre,
        descripcion=descripcion,
        altura=altura,
        peso=peso,
        foto_url=foto_url,
        zona=Zona(id=id_zona, nombre=nombre_zona),
    )


def _cargar_tipos(pokemons_por_id, id_pokemon=None):
    """asigna a cada pokemon su lista de tipos ordenados por orden de registro."""
    if not pokemons_por_id:
        return

    if id_pokemon is not None:
        filas_tipos = _consultar(
            '''
            SELECT pokemon_tipo.id_pokemon, tipos.id, tipos.nombre
            FROM pokemon_tipo
            JOIN tipos ON tipos.id = pokemon_tipo.id_tipo
            WHERE pokemon_tipo.id_pokemon = %s
            ORDER BY pokemon_tipo.id
            ''',
            [id_pokemon],
        )
    else:
        filas_tipos = _consultar(
            '''
            SELECT pokemon_tipo.id_pokemon, tipos.id, tipos.nombre
            FROM pokemon_tipo
            JOIN tipos ON tipos.id = pokemon_tipo.id_tipo
            ORDER BY pokemon_tipo.id
            '''
        )

    for pokemon_id, id_tipo, nombre_tipo in filas_tipos:
        if pokemon_id in pokemons_por_id:
            pokemons_por_id[pokemon_id].tipos.append(
                Tipo(id=id_tipo, nombre=nombre_tipo)
            )


def listar_tipos():
    """devuelve todos los tipos ordenados alfabeticamente."""
    filas = _consultar('SELECT id, nombre FROM tipos ORDER BY nombre')
    return [Tipo(id=id_tipo, nombre=nombre) for id_tipo, nombre in filas]


def listar_zonas():
    """devuelve todas las zonas ordenadas alfabeticamente."""
    filas = _consultar('SELECT id, nombre FROM zonas ORDER BY nombre')
    return [Zona(id=id_zona, nombre=nombre) for id_zona, nombre in filas]


def listar_pokemon(id=None):
    """lista todos los pokemon, o solo uno si se recibe un id."""
    if id is not None:
        pokemon = buscar_pokemon(id)
        return [pokemon] if pokemon else []

    filas = _consultar(f'{_SQL_BASE_POKEMON} ORDER BY pokemon.numero_pokedex')
    if not filas:
        return []

    pokemons_por_id = {}
    for fila in filas:
        pokemon = _construir_desde_fila(fila)
        pokemons_por_id[pokemon.id] = pokemon

    _cargar_tipos(pokemons_por_id)
    return list(pokemons_por_id.values())


def buscar_pokemon(id):
    """busca un pokemon por su id y devuelve none si no existe."""
    filas = _consultar(f'{_SQL_BASE_POKEMON} WHERE pokemon.id = %s', [id])
    if not filas:
        return None

    pokemon = _construir_desde_fila(filas[0])
    _cargar_tipos({pokemon.id: pokemon}, id_pokemon=pokemon.id)
    return pokemon


def numero_ocupado(numero, sin_contar=None):
    """indica si ya existe un pokemon con ese numero de pokedex.
    sin_contar es el id del pokemon que se esta editando, para que no choque consigo mismo.
    """
    if sin_contar is None:
        return bool(_consultar('SELECT 1 FROM pokemon WHERE numero_pokedex = %s', [numero]))
    return bool(_consultar(
        'SELECT 1 FROM pokemon WHERE numero_pokedex = %s AND id <> %s',
        [numero, sin_contar],
    ))


def guardar_pokemon(pokemon):
    """guarda un pokemon y sus tipos dentro de una misma transaccion."""
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                '''
                INSERT INTO pokemon
                    (numero_pokedex, nombre, descripcion, altura, peso, foto_url, fk_zona)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ''',
                [
                    pokemon.numero_pokedex,
                    pokemon.nombre,
                    pokemon.descripcion,
                    pokemon.altura,
                    pokemon.peso,
                    pokemon.foto_url,
                    pokemon.zona.id,
                ],
            )
            pokemon.id = cursor.lastrowid

            for tipo in pokemon.tipos:
                cursor.execute(
                    'INSERT INTO pokemon_tipo (id_pokemon, id_tipo) VALUES (%s, %s)',
                    [pokemon.id, tipo.id],
                )

    return pokemon


def eliminar_pokemon(id):
    """elimina un pokemon por id (sus tipos se borran en cascada)."""
    with connection.cursor() as cursor:
        cursor.execute('DELETE FROM pokemon WHERE id = %s', [id])
        return cursor.rowcount > 0

def actualizar_pokemon(pokemon):
    """actualiza los datos de un pokemon y vuelve a guardar sus tipos."""
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                '''
                UPDATE pokemon
                SET numero_pokedex = %s, nombre = %s, descripcion = %s,
                    altura = %s, peso = %s, foto_url = %s, fk_zona = %s
                WHERE id = %s
                ''',
                [
                    pokemon.numero_pokedex,
                    pokemon.nombre,
                    pokemon.descripcion,
                    pokemon.altura,
                    pokemon.peso,
                    pokemon.foto_url,
                    pokemon.zona.id,
                    pokemon.id,
                ],
            )

            # los tipos viejos se borran y se ponen los nuevos
            cursor.execute('DELETE FROM pokemon_tipo WHERE id_pokemon = %s', [pokemon.id])
            for tipo in pokemon.tipos:
                cursor.execute(
                    'INSERT INTO pokemon_tipo (id_pokemon, id_tipo) VALUES (%s, %s)',
                    [pokemon.id, tipo.id],
                )

    return pokemon
