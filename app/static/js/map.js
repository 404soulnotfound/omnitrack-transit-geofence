let mapInstance = null;
let vehicleMarkers = {};
let routeLayerGroup = null;
let geofenceLayerGroup = null;
let nodeMarkersGroup = null;

const MODE_COLORS = {
    'FLIGHT': '#38BDF8',
    'TRAIN': '#F59E0B',
    'METRO': '#10B981',
    'BUS': '#EC4899',
    'CAB': '#E11D48',
    'WALK': '#94A3B8',
    'RUNNER': '#8B5CF6'
};

const MODE_EMOJIS = {
    'FLIGHT': '✈️',
    'TRAIN': '🚅',
    'METRO': '🚇',
    'BUS': '🚌',
    'CAB': '🚕',
    'WALK': '🚶',
    'RUNNER': '🏃'
};

function initMap() {
    mapInstance = L.map('map', {
        zoomControl: false,
        attributionControl: false
    }).setView([24.0, 54.0], 4);

    // Use OpenStreetMap tiles with dark styling — guaranteed free, no API key
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        className: 'dark-tiles'
    }).addTo(mapInstance);

    // Apply CSS dark filter to tiles (keeps markers/popups bright)
    const style = document.createElement('style');
    style.textContent = '.dark-tiles { filter: brightness(0.6) invert(1) contrast(3) hue-rotate(200deg) saturate(0.3) brightness(0.7); }';
    document.head.appendChild(style);

    L.control.zoom({ position: 'topright' }).addTo(mapInstance);

    routeLayerGroup = L.layerGroup().addTo(mapInstance);
    geofenceLayerGroup = L.layerGroup().addTo(mapInstance);
    nodeMarkersGroup = L.layerGroup().addTo(mapInstance);
}

function renderTransitNodes(nodes) {
    nodeMarkersGroup.clearLayers();

    nodes.forEach(node => {
        const isAirport = node.node_type === 'AIRPORT';
        const isTrain = node.node_type === 'TRAIN_STATION';
        const color = isAirport ? '#38BDF8' : (isTrain ? '#F59E0B' : '#10B981');
        const icon = isAirport ? '✈️' : (isTrain ? '🚉' : '📍');

        const marker = L.circleMarker([node.lat, node.lng], {
            radius: isAirport ? 7 : 5,
            fillColor: color,
            color: '#FFFFFF',
            weight: 1.5,
            opacity: 0.9,
            fillOpacity: 0.85
        });

        marker.bindPopup(`
            <div style="color:#0F172A;font-family:sans-serif;font-size:12px;">
                <strong>${icon} ${node.name}</strong><br>
                <span>Code: <b>${node.code || node.id}</b> | ${node.city}, ${node.country}</span>
            </div>
        `);
        nodeMarkersGroup.addLayer(marker);
    });
}

function updateVehicleMarkers(assets) {
    assets.forEach(asset => {
        const { asset_id, label, mode, current_pos, progress_percent } = asset;
        const lat = current_pos.lat;
        const lng = current_pos.lng;
        const heading = current_pos.heading_deg || 0;
        const emoji = MODE_EMOJIS[mode] || '🚗';
        const color = MODE_COLORS[mode] || '#38BDF8';

        if (!vehicleMarkers[asset_id]) {
            const customIcon = L.divIcon({
                className: 'vehicle-marker',
                html: `<div class="marker-inner" style="border-color:${color};"><span style="transform:rotate(${heading}deg);">${emoji}</span></div>`,
                iconSize: [34, 34],
                iconAnchor: [17, 17]
            });

            const marker = L.marker([lat, lng], { icon: customIcon });
            marker.bindPopup(`
                <div style="color:#0F172A;font-size:12px;">
                    <strong>${emoji} ${label}</strong><br>
                    <span>Mode: ${mode}</span><br>
                    <span>Speed: ${Math.round(current_pos.speed_kmh)} km/h | Alt: ${Math.round(current_pos.altitude_m)}m</span><br>
                    <span>Progress: ${progress_percent}%</span>
                </div>
            `);
            marker.addTo(mapInstance);
            vehicleMarkers[asset_id] = marker;
        } else {
            const marker = vehicleMarkers[asset_id];
            marker.setLatLng([lat, lng]);
            const el = marker.getElement();
            if (el) {
                const inner = el.querySelector('.marker-inner span');
                if (inner) inner.style.transform = `rotate(${heading}deg)`;
            }
        }
    });
}

function renderGeofences(geofences) {
    geofenceLayerGroup.clearLayers();

    geofences.forEach(gf => {
        const color = gf.color || '#3B82F6';

        if (gf.geofence_type === 'RADIAL' && gf.center && gf.radius_meters) {
            const circle = L.circle(gf.center, {
                radius: gf.radius_meters,
                color: color,
                fillColor: color,
                fillOpacity: 0.12,
                weight: 2,
                dashArray: '6, 6'
            });
            circle.bindPopup(`<strong>${gf.name}</strong><br>Radius: ${gf.radius_meters}m`);
            geofenceLayerGroup.addLayer(circle);
        } else if (gf.geofence_type === 'POLYGON' && gf.polygon_coords) {
            const polygon = L.polygon(gf.polygon_coords, {
                color: color,
                fillColor: color,
                fillOpacity: 0.12,
                weight: 2,
                dashArray: '6, 6'
            });
            polygon.bindPopup(`<strong>${gf.name}</strong> (Polygon)`);
            geofenceLayerGroup.addLayer(polygon);
        }
    });
}

function drawRouteOnMap(route) {
    routeLayerGroup.clearLayers();
    if (!route || !route.legs) return;

    route.legs.forEach(leg => {
        const color = MODE_COLORS[leg.mode] || '#38BDF8';
        const coords = leg.polyline_coords;

        const polyline = L.polyline(coords, {
            color: color,
            weight: 4,
            opacity: 0.9,
            lineCap: 'round',
            dashArray: leg.mode === 'FLIGHT' ? '8, 10' : null
        });

        polyline.bindPopup(`
            <div style="color:#0F172A;font-size:12px;">
                <strong>${MODE_EMOJIS[leg.mode]} ${leg.mode}</strong><br>
                ${leg.origin.name} ➔ ${leg.destination.name}<br>
                ${leg.duration_minutes} min | ${leg.distance_km} km
            </div>
        `);
        routeLayerGroup.addLayer(polyline);
    });

    if (route.all_polyline_coords && route.all_polyline_coords.length > 0) {
        mapInstance.fitBounds(route.all_polyline_coords, { padding: [80, 80] });
    }
}
