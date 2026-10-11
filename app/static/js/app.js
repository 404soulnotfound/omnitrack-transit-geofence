let transitNodes = [];
let activeGeofences = [];

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupGeofenceDrawControls();
    initControlStrip();
    initPillOptions();
    loadTransitNodes();
    loadGeofences();
    setupRoutePlanner();
    initWebSocket();
    lucide.createIcons();
});

/* ===== CONTROL STRIP (Left icon bar) ===== */
function initControlStrip() {
    const btns = document.querySelectorAll('.ctrl-btn');
    const closeBtns = document.querySelectorAll('.panel-close');

    btns.forEach(btn => {
        btn.addEventListener('click', () => {
            const panelId = btn.getAttribute('data-panel');
            const wasActive = btn.classList.contains('active');

            // Close all panels
            btns.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.floating-panel').forEach(p => p.classList.remove('active'));

            // Toggle: if it wasn't active, open it
            if (!wasActive) {
                btn.classList.add('active');
                document.getElementById(panelId)?.classList.add('active');
            }
        });
    });

    closeBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const panelId = btn.getAttribute('data-panel');
            document.getElementById(panelId)?.classList.remove('active');
            document.querySelectorAll('.ctrl-btn').forEach(b => {
                if (b.getAttribute('data-panel') === panelId) b.classList.remove('active');
            });
        });
    });
}

function initPillOptions() {
    const pills = document.querySelectorAll('.pill-option');
    pills.forEach(pill => {
        pill.addEventListener('click', () => {
            pills.forEach(p => p.classList.remove('active'));
            pill.classList.add('active');
        });
    });
}

/* ===== DATA LOADING ===== */
async function loadTransitNodes() {
    try {
        const res = await fetch('/api/nodes');
        transitNodes = await res.json();
        renderTransitNodes(transitNodes);

        const orig = document.getElementById('route-origin');
        const dest = document.getElementById('route-destination');
        orig.innerHTML = '';
        dest.innerHTML = '';

        transitNodes.forEach(node => {
            orig.add(new Option(`${node.name} (${node.code || node.city})`, node.id));
            dest.add(new Option(`${node.name} (${node.code || node.city})`, node.id));
        });
        orig.value = 'DEL_CENTRAL';
        dest.value = 'BOM_CST';
    } catch (err) { console.error("Failed to load nodes:", err); }
}

async function loadGeofences() {
    try {
        const res = await fetch('/api/geofences');
        activeGeofences = await res.json();
        renderGeofences(activeGeofences);

        document.getElementById('geofence-count').innerText = activeGeofences.length;
        document.getElementById('metric-geofences').innerText = activeGeofences.length;

        const list = document.getElementById('geofence-list');
        list.innerHTML = '';
        activeGeofences.forEach(gf => {
            const item = document.createElement('div');
            item.className = 'gf-item';
            item.innerHTML = `
                <div class="gf-item-name" style="color:${gf.color}">🛡️ ${gf.name}</div>
                <div class="gf-item-meta">${gf.geofence_type} · ${gf.category} ${gf.radius_meters ? '· ' + gf.radius_meters + 'm' : ''}</div>
            `;
            list.appendChild(item);
        });
    } catch (err) { console.error("Failed to load geofences:", err); }
}

/* ===== ROUTE PLANNER ===== */
function setupRoutePlanner() {
    const btn = document.getElementById('btn-plan-route');
    btn.addEventListener('click', async () => {
        const originId = document.getElementById('route-origin').value;
        const destId = document.getElementById('route-destination').value;
        const criteria = document.querySelector('input[name="criteria"]:checked').value;

        btn.disabled = true;
        btn.innerHTML = '<span>Computing...</span>';

        try {
            const res = await fetch('/api/routes/plan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ origin_id: originId, destination_id: destId, criteria })
            });

            if (!res.ok) {
                const err = await res.json();
                alert(`Route Error: ${err.detail}`);
                return;
            }
            const route = await res.json();
            displayRouteResults(route);
            drawRouteOnMap(route);
        } catch (err) {
            console.error("Routing failed:", err);
        } finally {
            btn.disabled = false;
            btn.innerHTML = '<i data-lucide="play" style="width:16px;height:16px"></i><span>Compute Route</span>';
            lucide.createIcons();
        }
    });
}

function displayRouteResults(route) {
    const container = document.getElementById('route-results');
    container.classList.remove('hidden');

    const durH = (route.total_duration_minutes / 60).toFixed(1);
    document.getElementById('res-duration').innerText = `${route.total_duration_minutes}m (${durH}h)`;
    document.getElementById('res-cost').innerText = `$${route.total_cost_usd.toFixed(2)}`;
    document.getElementById('res-co2').innerText = `${route.total_co2_kg.toFixed(1)} kg`;

    // Build horizontal step tracker
    const tracker = document.getElementById('step-tracker');
    tracker.innerHTML = '';

    route.legs.forEach((leg, idx) => {
        const color = MODE_COLORS[leg.mode] || '#38BDF8';
        const emoji = MODE_EMOJIS[leg.mode] || '🚗';

        // Origin node (only for first leg)
        if (idx === 0) {
            tracker.innerHTML += `
                <div class="step-node">
                    <div class="step-dot" style="border-color:${color};color:${color};">🟢</div>
                    <div class="step-label">${leg.origin.code || leg.origin.city}</div>
                </div>
            `;
        }

        // Edge (line + mode label)
        tracker.innerHTML += `
            <div class="step-edge">
                <div class="step-line" style="background:${color};"></div>
                <div class="step-mode-label" style="color:${color};">${emoji} ${leg.mode}</div>
            </div>
        `;

        // Destination node
        const isLast = idx === route.legs.length - 1;
        tracker.innerHTML += `
            <div class="step-node">
                <div class="step-dot" style="border-color:${color};color:${color};">${isLast ? '🔴' : '⚪'}</div>
                <div class="step-label">${leg.destination.code || leg.destination.city}</div>
            </div>
        `;
    });

    // Build leg details cards
    const detailsList = document.getElementById('leg-details-list');
    detailsList.innerHTML = '';

    route.legs.forEach((leg, idx) => {
        const color = MODE_COLORS[leg.mode] || '#38BDF8';
        const emoji = MODE_EMOJIS[leg.mode] || '🚗';

        const card = document.createElement('div');
        card.className = 'leg-card';
        card.style.borderLeftColor = color;
        card.innerHTML = `
            <div class="leg-card-icon">${emoji}</div>
            <div class="leg-card-info">
                <strong>${leg.origin.code || leg.origin.name} ➔ ${leg.destination.code || leg.destination.name}</strong>
                <div class="leg-card-meta">
                    ${leg.departure_time}–${leg.arrival_time} · ${leg.duration_minutes}m · ${leg.distance_km}km · $${leg.cost_usd} · ${leg.co2_kg}kg CO₂
                    ${leg.transfer_penalty_minutes > 0 ? `<br><span style="color:var(--amber)">+${leg.transfer_penalty_minutes}m transfer</span>` : ''}
                </div>
            </div>
        `;
        detailsList.appendChild(card);
    });
}

/* ===== WEBSOCKET ===== */
function initWebSocket() {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${proto}//${window.location.host}/ws/live`);
    const statusEl = document.getElementById('ws-status');
    const statusText = document.getElementById('ws-status-text');

    ws.onopen = () => { statusEl.style.borderColor = 'rgba(16,185,129,0.25)'; statusText.innerText = 'LIVE'; };

    ws.onmessage = (e) => {
        try {
            const msg = JSON.parse(e.data);
            if (msg.type === 'TELEMETRY_UPDATE') {
                updateVehicleMarkers(msg.data);
                updateAssetsList(msg.data);
            } else if (msg.type === 'GEOFENCE_ALERT') {
                showGeofenceToast(msg.data);
            } else if (msg.type === 'METRICS_UPDATE') {
                updateMetrics(msg.data);
            }
        } catch (err) { console.error("WS parse error:", err); }
    };

    ws.onclose = () => {
        statusText.innerText = 'RECONNECTING';
        statusEl.style.borderColor = 'rgba(239,68,68,0.25)';
        setTimeout(initWebSocket, 2500);
    };
}

function updateAssetsList(assets) {
    const list = document.getElementById('assets-list');
    if (!list) return;
    list.innerHTML = '';

    assets.forEach(a => {
        const emoji = MODE_EMOJIS[a.mode] || '🚗';
        const item = document.createElement('div');
        item.className = 'asset-item';
        item.innerHTML = `
            <div class="asset-item-header">
                <span>${emoji} ${a.label}</span>
                <span class="text-cyan">${Math.round(a.current_pos.speed_kmh)} km/h</span>
            </div>
            <div class="asset-item-meta">
                Progress: ${a.progress_percent}% · Alt: ${Math.round(a.current_pos.altitude_m)}m · Heading: ${a.current_pos.heading_deg}°
            </div>
        `;
        list.appendChild(item);
    });
}

function showGeofenceToast(data) {
    const container = document.getElementById('toast-container');
    const isEnter = data.event_type === 'ENTER';
    const timeStr = new Date(data.timestamp).toLocaleTimeString();

    const toast = document.createElement('div');
    toast.className = `toast ${isEnter ? 'enter' : 'exit'}`;
    toast.innerHTML = `
        <div class="toast-icon">${isEnter ? '🚨' : 'ℹ️'}</div>
        <div class="toast-body">
            <div class="toast-title ${isEnter ? 'enter-title' : 'exit-title'}">
                Geofence ${isEnter ? 'Breach' : 'Exit'}
            </div>
            <div class="toast-msg"><b>${data.asset_label}</b> ${isEnter ? 'entered' : 'exited'} <u>${data.geofence_name}</u></div>
            <div class="toast-time">${timeStr}</div>
        </div>
        <button class="toast-dismiss" onclick="this.parentElement.remove()">✕</button>
    `;

    container.appendChild(toast);

    // Auto-dismiss after 8 seconds
    setTimeout(() => {
        toast.style.animation = 'toastOut 0.3s ease-in forwards';
        setTimeout(() => toast.remove(), 300);
    }, 8000);

    // Keep max 5 toasts
    while (container.children.length > 5) {
        container.removeChild(container.firstChild);
    }
}

function updateMetrics(m) {
    document.getElementById('metric-assets').innerText = m.active_assets;
    document.getElementById('metric-events').innerText = m.events_dispatched;
    document.getElementById('metric-latency').innerText = `${m.avg_routing_latency_ms} ms`;
}
