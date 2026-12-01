from decimal import Decimal, InvalidOperation

from django.db import IntegrityError

from . import consultas
from .entities import Pokemon


def convertir_a_entero_positivo(valor):
    """convierte un valor a entero mayor que 0; si no es valido devuelve none."""
    try:
        numero = int(valor)
    except (ValueError, TypeError):
        return None
    return numero if numero > 0 else None


def convertir_a_decimal_positivo(valor):
    """convierte un valor a decimal mayor que 0; si no es valido devuelve none."""
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError):
        return None
    return numero if numero > 0 else None


def construir_pokemon(datos, id_actual=None):
    """valida los datos de entrada (web o json) y construye un objeto pokemon."""
    tipos_por_id = {str(tipo.id): tipo for tipo in consultas.listar_tipos()}
    zonas_por_id = {str(zona.id): zona for zona in consultas.listar_zonas()}
    errores = []

    numero = convertir_a_entero_positivo(datos.get('numero'))
    nombre = str(datos.get('nombre') or '').strip()
    descripcion = str(datos.get('descripcion') or '').strip()
    altura = convertir_a_decimal_positivo(datos.get('altura'))
    peso = convertir_a_decimal_positivo(datos.get('peso'))
    tipo1 = tipos_por_id.get(str(datos.get('tipo1') or ''))
    tipo2 = tipos_por_id.get(str(datos.get('tipo2') or ''))
    zona = zonas_por_id.get(str(datos.get('zona') or ''))

    if numero is None:
        errores.append('El número de pokédex tiene que ser mayor a 0.')
    elif consultas.numero_ocupado(numero, id_actual):
        errores.append(f'Ya hay un pokémon con el número {numero}.')

    if not nombre:
        errores.append('Falta el nombre.')
    if not descripcion:
        errores.append('Falta la descripción.')
    if altura is None or peso is None:
        errores.append('La altura y el peso tienen que ser números mayores a 0.')
    if not zona:
        errores.append('Escoge una zona.')
    if not tipo1:
        errores.append('Escoge al menos un tipo.')

    if tipo1 and tipo2 and tipo2.id == tipo1.id:
        tipo2 = None

    if errores:
        return None, errores

    tipos = [tipo for tipo in (tipo1, tipo2) if tipo]
    pokemon = Pokemon(
        id = id_actual,
        numero_pokedex=numero,
        nombre=nombre,
        descripcion=descripcion,
        altura=altura,
        peso=peso,
        foto_url=Pokemon.generar_url_foto(numero),
        zona=zona,
        tipos=tipos,
    )
    return pokemon, []


def registrar_pokemon(datos):
    """valida y guarda un nuevo pokemon en la base de datos."""
    pokemon, errores = construir_pokemon(datos)
    if errores:
        return None, errores

    try:
        consultas.guardar_pokemon(pokemon)
    except IntegrityError:
        return None, ['No se pudo guardar, revisa que el número no esté repetido.']

    return pokemon, []

def editar_pokemon(id_pokemon, datos):
    """valida y actualiza un pokemon que ya existe."""
    pokemon, errores = construir_pokemon(datos, id_actual=id_pokemon)
    if errores:
        return None, errores

    try:
        consultas.actualizar_pokemon(pokemon)
    except IntegrityError:
        return None, ['No se pudo guardar, revisa que el número no esté repetido.']

    return pokemon, []


def pokemon_a_formulario(pokemon):
    """devuelve lo que ya tiene guardado el pokemon, con los mismos nombres del formulario."""
    return {
        'numero': pokemon.numero_pokedex,
        'nombre': pokemon.nombre,
        'descripcion': pokemon.descripcion,
        'altura': pokemon.altura,
        'peso': pokemon.peso,
        'zona': str(pokemon.zona.id),
        'tipo1': str(pokemon.tipos[0].id) if len(pokemon.tipos) > 0 else '',
        'tipo2': str(pokemon.tipos[1].id) if len(pokemon.tipos) > 1 else '',
    }

def preparar_datos_vista(pokemons):
    """prepara el diccionario {id: datos} que usa el javascript de las vistas."""
    return {pokemon.id: pokemon.a_datos_vista() for pokemon in pokemons}
