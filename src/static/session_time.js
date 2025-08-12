// Optional: Hide preloader when content is loaded
window.addEventListener('load', function() {
    const preloader = document.getElementById('preloader');
    if (preloader) {
        preloader.style.display = 'none';
    }
});

// Session Timeout Logic
let timer;
const timeout = 30000; // 30s

function resetTimer() {
    clearTimeout(timer);
    timer = setTimeout(() => {
        alert("Votre session a expiré en raison d'inactivité. Vous allez être déconnecté.");
        // Note : ici, il faut récupérer dynamiquement l'URL dans le template,
        // tu peux stocker l'URL dans un data attribute ou la passer dans le template HTML
        window.location.href = window.sessionTimeoutLogoutUrl;
    }, timeout);
}

// Event listeners to reset the timer
window.onload = resetTimer;
document.onmousemove = resetTimer;
document.onkeypress = resetTimer;
document.onclick = resetTimer;
document.onscroll = resetTimer;

// Function to display a Bootstrap Toast
function showToast(message, type = 'success') {
    const toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) return;
    const toastId = `toast-${Date.now()}`;
    const toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
}
