function updateLights(gpios) {
    for (let i = 0; i < 20; i++) {
        const led = document.getElementById('led-' + i);
        const btn = document.getElementById('gpio-' + i);
        
        if (led) {
            if (gpios[i]) {
                led.classList.add('on');
            } else {
                led.classList.remove('on');
            }
        }
        
        if (btn) {
            if (gpios[i]) {
                btn.classList.add('on');
            } else {
                btn.classList.remove('on');
            }
        }
    }
}

async function fetchStatus() {
    try {
        const res = await fetch('/api/status');
        const data = await res.json();
        updateLights(data.gpios);
    } catch (e) {
        console.error('Error:', e);
    }
}

async function start() {
    await fetch('/api/start', { method: 'POST' });
    fetchStatus();
}

async function stop() {
    await fetch('/api/stop', { method: 'POST' });
    fetchStatus();
}

async function setPattern(pattern) {
    await fetch('/api/pattern/' + pattern, { method: 'POST' });
    fetchStatus();
}

async function toggleGpio(id) {
    await fetch('/api/toggle/' + id, { method: 'POST' });
    fetchStatus();
}

setInterval(fetchStatus, 500);
fetchStatus();