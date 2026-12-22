/**
 * UI Micro-animations, Theme Switching, and Live Clock
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Live Digital Clock
    const clockEl = document.getElementById('liveClockDisplay');
    if (clockEl) {
        setInterval(() => {
            const now = new Date();
            clockEl.innerText = now.toLocaleTimeString() + ' | ' + now.toLocaleDateString();
        }, 1000);
    }

    // 2. Dark / Light Theme Switcher
    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const currentTheme = document.body.getAttribute('data-theme') || 'dark';
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.body.setAttribute('data-theme', newTheme);
            themeBtn.innerHTML = newTheme === 'dark' 
                ? '<i class="fa-solid fa-moon"></i>' 
                : '<i class="fa-solid fa-sun text-warning"></i>';
        });
    }

    // 3. Smooth fade in for cards
    const cards = document.querySelectorAll('.glass-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(15px)';
        card.style.transition = 'all 0.4s ease';
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 100 * index);
    });
});

window.showGreenLabToast = function (message) {
    const toastEl = document.getElementById('greenLabToast');
    const bodyEl = document.getElementById('greenLabToastBody');
    if (toastEl && bodyEl && window.bootstrap && window.bootstrap.Toast) {
        bodyEl.textContent = message;
        const toast = window.bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 4500 });
        toast.show();
    }
};
