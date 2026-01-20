// Esperar a que la página cargue completamente
document.addEventListener('DOMContentLoaded', function() {
    
    // ===== MENÚ MÓVIL =====
    
    // Seleccionar elementos
    const menuToggle = document.querySelector('.menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    // Si existen los elementos del menú móvil
    if (menuToggle && navMenu) {
        
        // Cuando hagan clic en el botón hamburguesa
        menuToggle.addEventListener('click', function() {
            // Alternar (agregar/quitar) la clase 'active'
            menuToggle.classList.toggle('active');
            navMenu.classList.toggle('active');
        });
        
        // Cerrar menú cuando hagan clic en un enlace (solo en móviles)
        if (window.innerWidth <= 768) {
            const navLinks = document.querySelectorAll('.nav-menu a');
            
            navLinks.forEach(function(link) {
                link.addEventListener('click', function() {
                    // Quitar la clase 'active' para cerrar el menú
                    menuToggle.classList.remove('active');
                    navMenu.classList.remove('active');
                });
            });
        }
    }
    
    // ===== CERRAR MENÚ AL REDIMENSIONAR =====
    
    window.addEventListener('resize', function() {
        // Si la pantalla se hace más grande que móvil
        if (window.innerWidth > 768) {
            // Asegurarse de que el menú esté cerrado
            if (menuToggle && navMenu) {
                menuToggle.classList.remove('active');
                navMenu.classList.remove('active');
            }
        }
    });

});

// Additional functionality for base.html
(function() {
    const menuToggle = document.getElementById('menu-toggle');
    const mobileMenu = document.getElementById('mobile-menu');
    if (menuToggle && mobileMenu) {
        menuToggle.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }

    const themeToggle = document.getElementById('theme-toggle');
    themeToggle && themeToggle.addEventListener('click', () => {
        document.documentElement.classList.toggle('dark');
        // optionally save preference to localStorage
        if (document.documentElement.classList.contains('dark')) {
            localStorage.setItem('theme', 'dark');
        } else {
            localStorage.setItem('theme', 'light');
        }
    });

    // restore theme preference
    try {
        const saved = localStorage.getItem('theme');
        if (saved === 'dark') {
            document.documentElement.classList.add('dark');
        } else if (saved === 'light') {
            document.documentElement.classList.remove('dark');
        }
    } catch (e) {}
})();

