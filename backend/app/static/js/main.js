function updateClock() {
    const el = document.getElementById('clock');
    if (el) el.textContent = new Date().toLocaleString('en-GB', {weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'});
}
updateClock();
setInterval(updateClock, 1000);

document.querySelectorAll('.alert').forEach(el => setTimeout(() => el.remove(), 4000));

function refreshContent() {
    fetch(window.location.href)
        .then(r => r.text())
        .then(html => {
            const next = new DOMParser().parseFromString(html, 'text/html').querySelector('.content-body');
            const current = document.querySelector('.content-body');
            // Scripts stay in place: only the visible blocks are replaced
            if (next && current) {
                next.querySelectorAll('script').forEach(s => s.remove());
                current.innerHTML = next.innerHTML;
            }
        })
        .catch(() => {});
}

// Only the monitoring pages refresh on their own, never the forms
if (['/', '/dashboard', '/access/', '/alertes/'].includes(window.location.pathname)) {
    setInterval(refreshContent, 10000);
}
