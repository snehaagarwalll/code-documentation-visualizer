// Upload functionality for file handling
document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('files');
    
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            const files = Array.from(e.target.files);
            console.log('Files selected:', files.length);
        });
    }
});
