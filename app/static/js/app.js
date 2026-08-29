let transitNodes = [];
let activeGeofences = [];

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupGeofenceDrawControls();
    initTabs();
    loadTransitNodes();
    loadGeofences();
    setupRoutePlanner();
    initWebSocket();
});

function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            const target = btn.getAttribute('data-tab');
            document.getElementById(target)?.classList.add('active');
        });
    });

    const radioPills = document.querySelectorAll('.radio-pill');
    radioPills.forEach(pill => {
        pill.addEventListener('click', () => {
            radioPills.forEach(p => p.classList.remove('active'));
            pill.classList.add('active');
        });
    });
}

async function loadTransitNodes() {
    try {
        const res = await fetch('/api/nodes');
        transitNodes = await res.json();
        renderTransitNodes(transitNodes);
        
        const originSelect = document.getElementById('route-origin');
        const destSelect = document.getElementById('route-destination');
        
        originSelect.innerHTML = '';
        destSelect.innerHTML = '';
        
        transitNodes.forEach((node, idx) => {
            const opt1 = new Option(`${node.name} (${node.code || node.city})`, node.id);
            const opt2 = new Option(`${node.name} (${node.code || node.city})`, node.id);
            originSelect.add(opt1);
            destSelect.add(opt2);
        });
        
        originSelect.value = 'DEL_CENTRAL';
        destSelect.value = 'BOM_CST';
    } catch (err) {
        console.error("Failed to load transit nodes:", err);
    }
}

async function loadGeofences() {
    try {
        const res = await fetch('/api/geofences');
        activeGeofences = await res.json();
        renderGeofences(activeGeofences);
        
        document.getElementById('geofence-count').innerText = activeGeofences.length;
        document.getElementById('metric-geofences').innerText = activeGeofences.length;
        
        const listElem = document.getElementById('geofence-list');
        listElem.innerHTML = '';
        
        activeGeofences.forEach(gf => {
            const item = document.createElement('div');
            item.className = 'asset-card';
            item.innerHTML = `
                <div class="asset-card-header">
                    <span style="color: ${gf.color};">🛡️ ${gf.name}</span>
                    <span class="badge-sub">${gf.geofence_type}</span>
                </div>
                <div class="asset-card-meta">
                    Category: <b>${gf.category}</b> | ${gf.radius_meters ? gf.radius_meters + 'm radius' : 'Custom Polygon Boundary'}
                </div>
            `;
            listElem.appendChild(item);
        });
    } catch (err) {
        console.error("Failed to load geofences:", err);
    }
}

function setupRoutePlanner() {
    const btn = document.getElementById('btn-plan-route');
    btn.addEventListener('click', async () => {
        const originId = document.getElementById('route-origin').value;
        const destId = document.getElementById('route-destination').value;
        const criteria = document.querySelector('input[name="criteria"]:checked').value;
        
        btn.disabled = true;
        btn.innerHTML = `<i data-lucide="loader" class="spin"></i> Computing A* Path...`;
        lucide.createIcons();
        
        try {
            const res = await fetch('/api/routes/plan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    origin_id: originId,
                    destination_id: destId,
                    criteria: criteria
                })
            });
            
            if (!res.ok) {
                const errData = await res.json();
                alert(`Routing Error: ${errData.detail}`);
                return;
            }
            
            const route = await res.json();
            displayRouteResults(route);
            drawRouteOnMap(route);
        } catch (err) {
            console.error("Routing request failed:", err);
            alert("Failed to compute route. Check console for details.");
        } finally {
            btn.disabled = false;
            btn.innerHTML = `<i data-lucide="play"></i> Compute Optimal Route`;
            lucide.createIcons();
        }
    });
}

function displayRouteResults(route) {
    const resCard = document.getElementById('route-results');
    resCard.classList.remove('hidden');
    
    const durHours = (route.total_duration_minutes / 60).toFixed(1);
    document.getElementById('res-duration').innerText = `${route.total_duration_minutes}m (${durHours}h)`;
    document.getElementById('res-cost').innerText = `$${route.total_cost_usd.toFixed(2)}`;
    document.getElementById('res-co2').innerText = `${route.total_co2_kg.toFixed(1)} kg`;
    
    const timeline = document.getElementById('legs-timeline');
    timeline.innerHTML = '';
    
    route.legs.forEach((leg, idx) => {
        const legDiv = document.createElement('div');
        legDiv.className = 'timeline-leg';
        legDiv.style.borderLeftColor = MODE_COLORS[leg.mode] || '#38BDF8';
        legDiv.innerHTML = `
            <div class="leg-icon">${MODE_EMOJIS[leg.mode]}</div>
            <div class="leg-details">
                <h5>Leg ${idx + 1}: ${leg.mode} (${leg.origin.code || leg.origin.name} ➔ ${leg.destination.code || leg.destination.name})</h5>
                <div class="leg-meta">
                    ⏱️ ${leg.departure_time} - ${leg.arrival_time} (${leg.duration_minutes} min) | 📍 ${leg.distance_km} km | 💵 $${leg.cost_usd} | 🌱 ${leg.co2_kg} kg CO₂
                    ${leg.transfer_penalty_minutes > 0 ? `<br><span style="color: #F59E0B;">⚠️ +${leg.transfer_penalty_minutes} min transfer/boarding buffer</span>` : ''}
                </div>
            </div>
        `;
        timeline.appendChild(legDiv);
    });
}

function initWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/live`;
    const ws = new WebSocket(wsUrl);

    const wsStatusElem = document.getElementById('ws-status');
    const wsStatusText = document.getElementById('ws-status-text');

    ws.onopen = () => {
        wsStatusElem.className = 'connection-status connected';
        wsStatusText.innerText = 'LIVE STREAM';
        console.log("WebSocket stream connected.");
    };

    ws.onmessage = (event) => {
        try {
            const msg = JSON.parse(event.data);
            if (msg.type === 'TELEMETRY_UPDATE') {
                updateVehicleMarkers(msg.data);
                updateAssetsSidebar(msg.data);
            } else if (msg.type === 'GEOFENCE_ALERT') {
                addGeofenceAlert(msg.data);
            } else if (msg.type === 'METRICS_UPDATE') {
                updateMetricsUI(msg.data);
            }
        } catch (e) {
            console.error("WS Parse error:", e);
        }
    };

    ws.onclose = () => {
        wsStatusElem.className = 'connection-status';
        wsStatusText.innerText = 'RECONNECTING...';
        setTimeout(initWebSocket, 2000);
    };
}

function updateAssetsSidebar(assets) {
    const feed = document.getElementById('assets-list');
    if (!feed) return;
    feed.innerHTML = '';
    
    assets.forEach(a => {
        const item = document.createElement('div');
        item.className = 'asset-card';
        item.innerHTML = `
            <div class="asset-card-header">
                <span>${MODE_EMOJIS[a.mode]} ${a.label}</span>
                <span class="text-cyan">${Math.round(a.current_pos.speed_kmh)} km/h</span>
            </div>
            <div class="asset-card-meta">
                Progress: <b>${a.progress_percent}%</b> | Alt: <b>${Math.round(a.current_pos.altitude_m)}m</b> | Heading: <b>${a.current_pos.heading_deg}°</b>
            </div>
        `;
        feed.appendChild(item);
    });
}

function addGeofenceAlert(alertData) {
    const container = document.getElementById('alerts-container');
    const emptyState = container.querySelector('.empty-state');
    if (emptyState) emptyState.remove();

    const isEnter = alertData.event_type === 'ENTER';
    const toast = document.createElement('div');
    toast.className = `alert-toast ${isEnter ? 'enter' : 'exit'}`;
    
    const timeStr = new Date(alertData.timestamp).toLocaleTimeString();
    toast.innerHTML = `
        <div style="font-weight: 700; display: flex; justify-content: space-between;">
            <span>${isEnter ? '🚨 GEOFENCE ENTER' : 'ℹ️ GEOFENCE EXIT'}</span>
            <span style="font-size: 0.68rem; opacity: 0.7;">${timeStr}</span>
        </div>
        <div style="margin-top: 4px;">
            <b>${alertData.asset_label}</b> ${isEnter ? 'entered' : 'exited'} <u>${alertData.geofence_name}</u>
        </div>
    `;

    container.insertBefore(toast, container.firstChild);
    
    while (container.children.length > 15) {
        container.removeChild(container.lastChild);
    }
}

function updateMetricsUI(metrics) {
    document.getElementById('metric-assets').innerText = metrics.active_assets;
    document.getElementById('metric-events').innerText = metrics.events_dispatched;
    document.getElementById('metric-latency').innerText = `${metrics.avg_routing_latency_ms} ms`;
}
