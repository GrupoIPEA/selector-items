let currentFolio = null;
let allItems = [];

async function checkDatabase() {
    const response = await fetch('/check_database');
    const data = await response.json();
    console.log('Database check:', data);
    alert(`Total items: ${data.total_items}\nSpecifications: ${data.specifications.join(', ')}`);
}

async function cargarItems() {
    const especificacion = document.getElementById('especificacion').value.trim();
    if (!especificacion) {
        alert('Por favor, ingrese una especificación');
        return;
    }
    console.log('Buscando items para especificación:', especificacion);
    try {
        const response = await fetch('/get_items', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ especificacion }),
        });
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        allItems = await response.json();
        console.log('Items recibidos:', allItems);
        if (allItems.length === 0) {
            alert('No se encontraron ítems para la especificación ingresada');
            return;
        }
        mostrarItems(allItems);
        actualizarGraficos(allItems);
    } catch (error) {
        console.error('Error al cargar items:', error);
        alert('Hubo un error al cargar los items. Por favor, intente de nuevo.');
    }
}

function mostrarItems(items) {
    const container = document.getElementById('items-container');
    container.innerHTML = '';
    items.forEach(item => {
        const itemElement = crearElementoItem(item);
        container.appendChild(itemElement);
    });
}

function crearElementoItem(item) {
    const div = document.createElement('div');
    div.className = 'bg-white p-4 rounded shadow mb-4';
    div.innerHTML = `
        <h3 class="font-bold">${item.Folio}</h3>
        <p>Especificación: ${item.Especificacion}</p>
        <p>Item_ID: ${item.Item_ID}</p>
        <p>Prueba: ${item.Prueba}</p>
        <p>Fase: ${item.Fase}</p>
        <p>Materia: ${item.Materia}</p>
        <p>n: ${item.n}</p>
        <p>Versión: ${item.Pilotaje_Version}</p>
        <p>Orden: ${item.Pilotaje_Orden}</p>
        <p>Ancla: ${item.Ancla}</p>
        <p>Respuesta: ${item.Clave}</p>
        <p>Dificultad: ${item.Dificultad}</p>
        <p>Discriminación: ${item.Discrim_SRpbis}</p>
        <p>a: ${item.a}</p>
        <p>b: ${item.b}</p>
        <p>Flags: ${item.Flags}</p>
        <p>Opción A: ${item.Opcion_A}</p>
        <p>Opción B: ${item.Opcion_B}</p>
        <p>Opción C: ${item.Opcion_C}</p>
        <p>Opción D: ${item.Opcion_D}</p>
        <button onclick="mostrarComentarios('${item.Folio}')" class="bg-blue-500 text-white p-2 rounded mt-2">Comentarios</button>
        <select onchange="actualizarCategoria('${item.Folio}', this.value)" class="mt-2 p-2 border rounded">
            <option value="">Seleccionar categoría</option>
            <option value="Aceptado">Aceptado</option>
            <option value="Reservado">Reservado</option>
            <option value="Rechazado">Rechazado</option>
        </select>
    `;
    return div;
}

function mostrarComentarios(folio) {
    currentFolio = folio;
    const sidebar = document.getElementById('comentarios-sidebar');
    sidebar.classList.remove('translate-x-full');
}

async function guardarComentario() {
    const comentario = document.getElementById('comentario-text').value;
    const response = await fetch('/save_comment', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ folio: currentFolio, comment: comentario }),
    });
    const result = await response.json();
    if (result.success) {
        alert('Comentario guardado exitosamente');
        document.getElementById('comentarios-sidebar').style.display = 'none';
    } else {
        alert('Error al guardar el comentario');
    }
}

async function actualizarCategoria(folio, categoria) {
    const response = await fetch('/update_category', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ folio, category: categoria }),
    });
    const result = await response.json();
    if (result.success) {
        alert('Categoría actualizada con éxito');
    }
}

async function descargarItems(categoria) {
    const response = await fetch('/download_category', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ category: categoria }),
    });
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = `${categoria}_items.csv`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
}

async function compararFolios() {
    const folio1 = document.getElementById('folio1').value;
    const folio2 = document.getElementById('folio2').value;
    if (!folio1 || !folio2) {
        alert('Por favor, seleccione dos folios para comparar');
        return;
    }
    const response = await fetch('/get_quantiles', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ folios: [folio1, folio2] }),
    });
    const quantiles = await response.json();
    dibujarGraficoBarras(quantiles);
}

function dibujarGraficoBarras(quantiles) {
    const data = quantiles.map(q => ({
        x: ['Grupo Inferior', 'Medio-Inferior', 'Medio-Superior', 'Superior'],
        y: [q.Grupo_Inferior, q.Medio_Inferior, q.Medio_Superior, q.Superior],
        type: 'bar',
        name: `Folio ${q.Folio} - Opción ${q.Opcion}`
    }));

    const layout = {
        barmode: 'group',
        title: 'Comparación de Quantiles',
        xaxis: { title: 'Grupos' },
        yaxis: { title: 'Cantidad' }
    };

    Plotly.newPlot('grafico-barras', data, layout);
}

function actualizarGraficos(items) {
    dibujarGraficoDispersion(items);
    actualizarSelectorFolios(items);
}

function dibujarGraficoDispersion(items) {
    const data = [{
        x: items.map(item => parseFloat(item.a)),
        y: items.map(item => parseFloat(item.b)),
        mode: 'markers',
        type: 'scatter',
        text: items.map(item => `Folio: ${item.Folio}`),
        marker: { size: 10 }
    }];

    const layout = {
        title: 'Discriminación vs Dificultad',
        xaxis: { title: 'Discriminación (a)' },
        yaxis: { title: 'Dificultad (b)' },
        shapes: [
            {
                type: 'rect',
                xref: 'x',
                yref: 'y',
                x0: 0.6,
                y0: -0.5,
                x1: 5,
                y1: 1,
                fillcolor: 'green',
                opacity: 0.2,
                line: { width: 0 }
            },
            {
                type: 'rect',
                xref: 'x',
                yref: 'y',
                x0: 0.3,
                y0: -2,
                x1: 5,
                y1: 2,
                fillcolor: 'beige',
                opacity: 0.2,
                line: { width: 0 }
            },
            {
                type: 'rect',
                xref: 'x',
                yref: 'y',
                x0: 0,
                y0: -4,
                x1: 5,
                y1: 4,
                fillcolor: 'red',
                opacity: 0.2,
                line: { width: 0 }
            }
        ]
    };

    Plotly.newPlot('grafico-dispersion', data, layout);
}

function actualizarSelectorFolios(items) {
    const folio1Select = document.getElementById('folio1');
    const folio2Select = document.getElementById('folio2');
    folio1Select.innerHTML = '<option value="">Seleccione un folio</option>';
    folio2Select.innerHTML = '<option value="">Seleccione un folio</option>';
    items.forEach(item => {
        const option = `<option value="${item.Folio}">${item.Folio}</option>`;
        folio1Select.innerHTML += option;
        folio2Select.innerHTML += option;
    });
}

async function cargarEspecificaciones() {
    try {
        const response = await fetch('/check_database');
        const data = await response.json();
        const especificacionesSelect = document.getElementById('especificacion');
        especificacionesSelect.innerHTML = '<option value="">Seleccione una especificación</option>';
        data.specifications.forEach(spec => {
            especificacionesSelect.innerHTML += `<option value="${spec}">${spec}</option>`;
        });
    } catch (error) {
        console.error('Error al cargar especificaciones:', error);
    }
}

document.addEventListener('DOMContentLoaded', cargarEspecificaciones);

// Agregar función para cerrar el modal
function closeModal() {
    document.getElementById('commentModal').style.display = 'none';
}

// Asignar la función al botón de cerrar
document.querySelector('.close').onclick = closeModal;

function generateStackedBarCharts() {
    const folio1 = document.getElementById('folio1').value;
    const folio2 = document.getElementById('folio2').value;

    fetch(`/get_quantile_data?folio1=${folio1}&folio2=${folio2}`)
        .then(response => response.json())
        .then(data => {
            console.log(data);  // Para depuración
            createChart('stackedBarChart1', data.folio1, folio1);
            createChart('stackedBarChart2', data.folio2, folio2);
        })
        .catch(error => console.error('Error:', error));
}

function createChart(canvasId, data, folio) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Grupo-Inferior', 'Medio-Inferior', 'Medio-Superior', 'Superior'],
            datasets: [
                {
                    label: `Opción A`,
                    data: [data[0]['Grupo-Inferior'], data[0]['Medio-Inferior'], data[0]['Medio-Superior'], data[0]['Superior']],
                    backgroundColor: 'rgba(255, 99, 132, 0.8)',
                },
                {
                    label: `Opción B`,
                    data: [data[1]['Grupo-Inferior'], data[1]['Medio-Inferior'], data[1]['Medio-Superior'], data[1]['Superior']],
                    backgroundColor: 'rgba(54, 162, 235, 0.8)',
                },
                {
                    label: `Opción C`,
                    data: [data[2]['Grupo-Inferior'], data[2]['Medio-Inferior'], data[2]['Medio-Superior'], data[2]['Superior']],
                    backgroundColor: 'rgba(75, 192, 192, 0.8)',
                }
            ]
        },
        options: {
            scales: {
                x: { stacked: true },
                y: { stacked: true }
            },
            plugins: {
                title: {
                    display: true,
                    text: `Gráfica para Folio ${folio}`
                }
            }
        }
    });
}

function downloadItems(category) {
    window.location.href = `/download_items/${category}`;
}