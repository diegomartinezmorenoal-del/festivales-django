// 1) Marca en el menú el enlace de la página en la que estamos.
var rutaActual = window.location.pathname;
var enlacesMenu = document.querySelectorAll('.menu a');

enlacesMenu.forEach(function (enlace) {
    if (enlace.getAttribute('href') === rutaActual) {
        enlace.classList.add('activo');
    }
});

// 2) Crea un botón "Subir" que aparece al bajar la página y vuelve arriba.
var botonSubir = document.createElement('button');
botonSubir.textContent = '↑ Subir';
botonSubir.className = 'boton-subir';
document.body.appendChild(botonSubir);

botonSubir.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

window.addEventListener('scroll', function () {
    botonSubir.style.display = window.scrollY > 200 ? 'block' : 'none';
});