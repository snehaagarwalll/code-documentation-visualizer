// Main JavaScript functionality for the Code Documentation Visualizer
(function() {
    'use strict';
    
    // Global app object
    window.CodeDocViz = {
        version: '1.0.0',
        config: {
            apiBaseUrl: '/api',
            maxFileSize: 16 * 1024 * 1024, // 16MB
            supportedExtensions: ['.py', '.txt']
        }
    };
    
    // Initialize app when DOM is loaded
    document.addEventListener('DOMContentLoaded', function() {
        console.log('Code Documentation Visualizer v' + CodeDocViz.version + ' initializing...');
        
        // Add active class to current nav item
        const currentPath = window.location.pathname;
        const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
        
        navLinks.forEach(link => {
            if (link.getAttribute('href') === currentPath) {
                link.classList.add('active');
            }
        });
        
        console.log('Initialization complete');
    });
    
})();
