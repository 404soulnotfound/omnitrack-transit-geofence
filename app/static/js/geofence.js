function setupGeofenceDrawControls() {
    if (!mapInstance) return;

    const drawnItems = new L.FeatureGroup();
    mapInstance.addLayer(drawnItems);

    const drawControl = new L.Control.Draw({
        position: 'topright',
        draw: {
            polygon: { shapeOptions: { color: '#10B981', fillOpacity: 0.2 } },
            circle: { shapeOptions: { color: '#EF4444', fillOpacity: 0.2 } },
            rectangle: false, polyline: false, circlemarker: false, marker: false
        },
        edit: { featureGroup: drawnItems, remove: false }
    });
    mapInstance.addControl(drawControl);

    mapInstance.on(L.Draw.Event.CREATED, async function (e) {
        const layer = e.layer;
        const type = e.layerType;
        drawnItems.addLayer(layer);
        let newGeofence = null;

        if (type === 'circle') {
            const center = layer.getLatLng();
            const radius = layer.getRadius();
            const name = prompt("Name this Radial Geofence:", "Custom Perimeter");
            if (!name) return;
            newGeofence = { name, geofence_type: "RADIAL", category: "CUSTOM", center: [center.lat, center.lng], radius_meters: Math.round(radius), color: "#EF4444" };
        } else if (type === 'polygon') {
            const latlngs = layer.getLatLngs()[0];
            const coords = latlngs.map(pt => [pt.lat, pt.lng]);
            const name = prompt("Name this Polygon Geofence:", "Custom Zone");
            if (!name) return;
            newGeofence = { name, geofence_type: "POLYGON", category: "CUSTOM", polygon_coords: coords, color: "#10B981" };
        }

        if (newGeofence) {
            try {
                const res = await fetch('/api/geofences', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(newGeofence) });
                if (res.ok) { loadGeofences(); }
            } catch (err) { console.error("Geofence save failed:", err); }
        }
    });

    document.getElementById('btn-draw-circle')?.addEventListener('click', () => {
        new L.Draw.Circle(mapInstance, drawControl.options.draw.circle).enable();
    });
    document.getElementById('btn-draw-polygon')?.addEventListener('click', () => {
        new L.Draw.Polygon(mapInstance, drawControl.options.draw.polygon).enable();
    });
}
