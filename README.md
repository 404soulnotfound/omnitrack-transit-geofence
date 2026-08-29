# 🌐 OmniTrack: Multimodal Transit & Geospatial Geofencing Engine

OmniTrack is a high-performance distributed backend system and real-time operations dashboard engineered to solve two core challenges in modern transit and logistics:
1. **Multimodal Graph Routing:** Time-Dependent A* search over heterogeneous transit networks (Flights, High-Speed Rail, Subways, Shuttles, and Pedestrian/Marathon legs) with intermodal transfer buffers and multi-objective optimization (Fastest, Cheapest, and Eco CO2).
2. **High-Throughput Spatial Ingestion & Dynamic Geofencing:** Ingesting continuous GPS telemetry from moving assets, spatial indexing, and evaluating complex polygonal/radial geofences with sub-second event dispatch over WebSockets.

---

## 🏛️ System Architecture

```
                    ┌──────────────────────────────────────────────┐
                    │          Browser / Operations UI             │
                    │  - Interactive Map (Leaflet)                 │
                    │  - Live Multimodal Route Visualizer          │
                    │  - Real-time GPS Asset Tracker               │
                    │  - Geofence Creation & Alert Feed (WebSockets│
                    └──────────────────────┬───────────────────────┘
                                           │ HTTP / WebSockets
                                           ▼
                    ┌──────────────────────────────────────────────┐
                    │           FastAPI Backend Server             │
                    └──────┬────────────────┬───────────────┬──────┘
                           │                │               │
           ┌───────────────┴────┐   ┌───────┴───────┐   ┌───┴───────────────┐
           ▼                    ▼   ▼               ▼   ▼                   ▼
   ┌───────────────┐    ┌─────────────────┐   ┌─────────────────┐   ┌───────────────┐
   │ Multimodal    │    │ Spatial Index & │   │ Geofence Engine │   │ Live Asset    │
   │ Graph Engine  │    │ Proximity Store │   │ - Point-In-Poly │   │ Simulator     │
   │ - Multi-modal │    │ - R-Tree / Grid │   │ - Radial Zones  │   │ - Flights     │
   │ - A* Search   │    │ - Fast Lookups  │   │ - Boundary Cross│   │ - Trains      │
   │ - Multi-obj   │    │ - Lat/Lng Math  │   │ - Event Stream  │   │ - Cabs/Runners│
   └───────────────┘    └─────────────────┘   └─────────────────┘   └───────────────┘
```

---

## 🚀 Key Features

* **Time-Dependent Multi-Objective A* Routing:** 
  * Optimizes paths for **Fastest** (minimizing journey time + airport/platform transfer overheads), **Cheapest** (minimizing fares), or **Eco-Friendly** (minimizing carbon footprint).
  * Smooth great-circle polyline waypoint interpolation.
* **Ray-Casting Point-in-Polygon & Radial Geofencing:**
  * Detects `ENTER`, `INSIDE`, and `EXIT` state transitions in real time.
* **Autonomous Multi-Vehicle Physics Simulator:**
  * Simulates commercial flights (cruising at 820 km/h, 10,500m altitude), high-speed bullet trains (160 km/h), city cabs, and marathon runners.
* **Interactive Dark-Theme Operations Dashboard:**
  * Real-time moving vehicle markers with orientation heading rotation.
  * Interactive drawing toolbar for creating custom geofences on the fly.
  * Real-time alert feed with visual state transitions.

---

## 🛠️ Quickstart Guide

### 1. Requirements
* Python 3.9+ (Installed)

### 2. Run the Application
Open your terminal inside this folder and run:
```bash
python run.py
```
This script will automatically verify and install dependencies (`fastapi`, `uvicorn`, `networkx`, `pydantic`) and launch the application.

Open your browser and navigate to:
👉 **`http://127.0.0.1:8000`**

### 3. Run Automated Unit Tests
```bash
pytest tests/
```

---

## 📡 REST API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/nodes` | `GET` | Retrieve all transit hubs, airports, and stations |
| `/api/routes/plan` | `POST` | Compute optimal multimodal journey via A* |
| `/api/geofences` | `GET` | List active geofence boundaries |
| `/api/geofences` | `POST` | Create a new circular or polygonal geofence |
| `/api/geofences/{id}` | `DELETE` | Remove a geofence |
| `/api/telemetry/assets`| `GET` | Get real-time positions of tracked vehicles |
| `/api/telemetry/ingest`| `POST` | Ingest external GPS telemetry data |
| `/api/events` | `GET` | View recent geofence trigger event logs |
| `/api/metrics` | `GET` | Get live QPS, latency, and uptime metrics |
| `/ws/live` | `WebSocket` | Real-time bi-directional telemetry & alerts stream |

---

## 💡 SDE Concepts Demonstrated in this Project

1. **Graph Theory & Algorithmic Search:** Implementation of A* with admissible heuristics across heterogeneous directed multigraphs.
2. **Computational Geometry:** Ray-Casting algorithm for point-in-polygon verification and Great-Circle spherical Haversine math.
3. **Real-time Event-Driven Architecture:** Asynchronous WebSockets stream broadcasting telemetry ticks and alert triggers.
4. **State Machine Design:** Tracking asset boundary crossing transitions (`OUTSIDE` <-> `INSIDE`) without false-positive flutter.
