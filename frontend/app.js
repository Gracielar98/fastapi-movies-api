let jwtToken = "";

const getBaseUrl = () => document.getElementById("apiUrl").value.trim().replace(/\/+$/, "");

const getAuthHeaders = () => ({
    "Content-Type": "application/json",
    "Authorization": `Bearer ${jwtToken}`
});

document.getElementById("loginBtn").addEventListener("click", async () => {
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();
    const statusEl = document.getElementById("authStatus");

    try {
        const res = await fetch(`${getBaseUrl()}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();

        if (!res.ok) {
            statusEl.textContent = `Error al iniciar sesión: ${data.detail || res.status}`;
            return;
        }

        jwtToken = data.token;
        statusEl.textContent = "Estado: Autenticado correctamente (JWT listo)";
        await loadMovies();
    } catch (err) {
        statusEl.textContent = `Error de conexión: ${err.message}`;
    }
});

async function loadMovies() {
    const statusEl = document.getElementById("crudStatus");
    const tbody = document.getElementById("moviesTableBody");

    try {
        const res = await fetch(`${getBaseUrl()}/movies`, {
            method: "GET",
            headers: getAuthHeaders()
        });
        const data = await res.json();

        if (!res.ok) {
            statusEl.textContent = `Error al consultar películas (${res.status}): ${data.detail || ""}`;
            return;
        }

        tbody.innerHTML = "";
        data.forEach((movie) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${movie.id}</td>
                <td>${movie.title}</td>
                <td>${movie.overview}</td>
                <td>${movie.year}</td>
                <td>${movie.rating}</td>
                <td>${movie.category}</td>
                <td>
                    <button type="button" class="edit" onclick='startEdit(${JSON.stringify(movie)})'>Editar</button>
                    <button type="button" class="danger" onclick="deleteMovie(${movie.id})">Eliminar</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        statusEl.textContent = `Error al cargar lista: ${err.message}`;
    }
}

document.getElementById("loadMoviesBtn").addEventListener("click", loadMovies);

function startEdit(movie) {
    document.getElementById("editingId").value = movie.id;
    document.getElementById("title").value = movie.title;
    document.getElementById("overview").value = movie.overview;
    document.getElementById("year").value = movie.year;
    document.getElementById("rating").value = movie.rating;
    document.getElementById("category").value = movie.category;
    document.getElementById("formTitle").textContent = `2. Editando Película ID ${movie.id}`;
    document.getElementById("saveMovieBtn").textContent = "Actualizar Película";
    document.getElementById("cancelEditBtn").style.display = "inline-block";
}

document.getElementById("cancelEditBtn").addEventListener("click", resetForm);

function resetForm() {
    document.getElementById("editingId").value = "";
    document.getElementById("movieForm").reset();
    document.getElementById("formTitle").textContent = "2. Crear / Editar Película";
    document.getElementById("saveMovieBtn").textContent = "Guardar Película";
    document.getElementById("cancelEditBtn").style.display = "none";
}

document.getElementById("movieForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const statusEl = document.getElementById("crudStatus");
    const editingId = document.getElementById("editingId").value;

    const payload = {
        title: document.getElementById("title").value.trim(),
        overview: document.getElementById("overview").value.trim(),
        year: parseInt(document.getElementById("year").value, 10),
        rating: parseFloat(document.getElementById("rating").value),
        category: document.getElementById("category").value.trim()
    };

    const isEditing = editingId !== "";
    const url = isEditing ? `${getBaseUrl()}/movies/${editingId}` : `${getBaseUrl()}/movies`;
    const method = isEditing ? "PUT" : "POST";

    try {
        const res = await fetch(url, {
            method,
            headers: getAuthHeaders(),
            body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (!res.ok) {
            statusEl.textContent = `Error (${res.status}): ${JSON.stringify(data.detail || data)}`;
            return;
        }

        statusEl.textContent = isEditing ? "Película actualizada correctamente." : "Película creada correctamente.";
        resetForm();
        await loadMovies();
    } catch (err) {
        statusEl.textContent = `Error al guardar: ${err.message}`;
    }
});

async function deleteMovie(id) {
    const statusEl = document.getElementById("crudStatus");
    try {
        const res = await fetch(`${getBaseUrl()}/movies/${id}`, {
            method: "DELETE",
            headers: getAuthHeaders()
        });
        const data = await res.json();

        if (!res.ok) {
            statusEl.textContent = `Error al eliminar (${res.status}): ${data.detail || ""}`;
            return;
        }

        statusEl.textContent = `Película ID ${id} eliminada.`;
        await loadMovies();
    } catch (err) {
        statusEl.textContent = `Error al eliminar: ${err.message}`;
    }
}