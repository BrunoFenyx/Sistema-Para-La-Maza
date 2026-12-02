const sidebar = document.querySelector("#sidebar");

// El panel lateral debe permanecer siempre desplegado
if (sidebar) {
    sidebar.classList.add("expand");
}

const toggleBtn = document.querySelector("#toggle-btn");

if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
        if (sidebar) sidebar.classList.toggle("expand");
    });
}
