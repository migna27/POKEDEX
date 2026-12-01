// lo usan "ver" y "eliminar": al dar clic en la lista se pinta el cuadro de la derecha
const datos = JSON.parse(document.getElementById('datos-pokemon').textContent);
const items = document.querySelectorAll('#lista-pokemon li[data-id]');
const foto = document.getElementById('foto-pokemon');
const descripcion = document.getElementById('descripcion-pokemon');
const etiquetasTipo = [document.getElementById('tipo-1'), document.getElementById('tipo-2')];

// solo existe en la pagina de ver
const botonEditar = document.getElementById('boton-editar');

// estos solo existen en la pagina de eliminar
const campoId = document.getElementById('id-eliminar');
const formEliminar = document.getElementById('form-eliminar');

function mostrar(item) {
    const pokemon = datos[item.dataset.id];

    items.forEach(li => li.classList.remove('activo'));
    item.classList.add('activo');

    foto.src = pokemon.foto;
    foto.alt = pokemon.nombre;
    descripcion.textContent = pokemon.descripcion;

    etiquetasTipo.forEach((etiqueta, i) => {
        const tipo = pokemon.tipos[i];
        etiqueta.className = 'tipo' + (tipo ? ' ' + tipo.clase : '');
        etiqueta.textContent = tipo ? tipo.nombre : '';
    });

    if (botonEditar) {
        botonEditar.href = '/editar/' + item.dataset.id + '/';
    }

    if (campoId) {
        campoId.value = item.dataset.id;
    }
}

items.forEach(li => li.addEventListener('click', () => mostrar(li)));

if (items.length) {
    mostrar(items[0]);
}

if (formEliminar) {
    formEliminar.addEventListener('submit', (e) => {
        const pokemon = datos[campoId.value];
        if (!pokemon || !confirm(`¿Seguro que quieres eliminar a ${pokemon.nombre}?`)) {
            e.preventDefault();
        }
    });
}
