# ===========================
# 📦 MODULE 1: DATA MANAGEMENT (Unit 1)
# Data Structure: Array + Searching
# ===========================

import streamlit as st
import math, requests, heapq, folium
from streamlit_folium import st_folium

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Logistics Optimizer", layout="wide")

# ---------------- UI ----------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #eef2ff, #f8fafc);
    background-image: radial-gradient(circle at 20% 20%, rgba(99,102,241,0.15), transparent 40%),
                      radial-gradient(circle at 80% 80%, rgba(168,85,247,0.15), transparent 40%);
}
.main-title {
    font-size:42px;
    font-weight:800;
    text-align:center;
    margin-bottom:30px;
    background: linear-gradient(90deg,#2563eb,#9333ea);
    -webkit-background-clip:text;
    color:transparent;
}
.card {
    padding:20px;
    border-radius:18px;
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(14px);
    box-shadow: 0 12px 30px rgba(0,0,0,0.08);
    margin-bottom:20px;
}
.section {
    font-size:20px;
    font-weight:600;
    margin-bottom:12px;
}
button {
    border-radius:10px !important;
    font-weight:600 !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOCATION ----------------
class LocationManager:
    def __init__(self):
        self._data = sorted([   # ARRAY (data storage)
            ("Airport",11.03,77.0434),("Gandhipuram",11.0174,76.9677),
            ("Peelamedu",11.035,77.0145),("Race Course",11.001,76.9662),
            ("RS Puram",11.0085,76.951),("Saibaba Colony",11.0275,76.939),
            ("Saravanampatti",11.0803,76.9999),("Singanallur",11.0014,77.0211),
            ("Town Hall",10.9985,76.9617),("Ukkadam",10.9916,76.9612),
            ("Warehouse",11.0168,76.9558)
        ])
        self.names = ["Warehouse"] + sorted([d[0] for d in self._data if d[0]!="Warehouse"])
        self.locations = {n:(la,lo) for n,la,lo in self._data}  # SEARCHING
        self._graph = self._build_graph()

    def _build_graph(self):
        g={n:{} for n in self.names}
        for a in self.names:
            dists=sorted([(self.distance(a,b),b) for b in self.names if b!=a])
            for d,b in dists[:4]: g[a][b]=g[b][a]=d
        return g

    def distance(self,a,b):
        (la1,lo1),(la2,lo2)=self.locations[a],self.locations[b]
        v=math.sin(math.radians(la2-la1)/2)**2+math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(math.radians(lo2-lo1)/2)**2
        return round(6371*2*math.atan2(math.sqrt(v),math.sqrt(1-v)),2)


# ===========================
# 📦 MODULE 5: OPTIMIZATION (Unit 3)
# Data Structure: Graph
# ===========================

def dijkstra(s,mgr):
    g=mgr._graph   # GRAPH
    dist={n:float('inf') for n in mgr.names}
    dist[s]=0
    pq=[(0,s)]
    while pq:
        d,u=heapq.heappop(pq)
        if d>dist[u]: continue
        for v,w in g[u].items():
            if d+w<dist[v]:
                dist[v]=d+w
                heapq.heappush(pq,(dist[v],v))
    return dist


def optimize_order(start, stops, mgr):
    ordered=[]
    remaining=list(stops)
    current=start
    while remaining:
        dist=dijkstra(current,mgr)
        nxt=min(remaining,key=lambda x:dist[x])
        ordered.append(nxt)
        remaining.remove(nxt)
        current=nxt
    return ordered


# ===========================
# 📦 MODULE 3: SCHEDULING (Unit 2)
# Data Structure: Queue
# ===========================

class DeliveryQueue:
    def __init__(self): self._items=[]   # QUEUE
    def add(self,x): self._items.append(x)
    def next(self,cur,mgr):
        if not self._items: return None
        dist=dijkstra(cur,mgr)
        nxt=min(self._items,key=lambda x:dist[x])
        self._items.remove(nxt)
        return nxt


# ===========================
# 📦 MODULE 2: ROUTE & ANALYSIS (Unit 2)
# Data Structure: Linked List (conceptual)
# ===========================

@st.cache_data
def get_route(a,b):
    try:
        coord=f"{a[1]},{a[0]};{b[1]},{b[0]}"
        url=f"http://router.project-osrm.org/route/v1/driving/{coord}?overview=full&geometries=geojson"
        geo=requests.get(url).json()["routes"][0]["geometry"]["coordinates"]
        return [[lat,lon] for lon,lat in geo]
    except:
        return [a,b]

def build_map(route,mgr):
    m=folium.Map(location=[11.0168,76.9558],zoom_start=12)
    coords=[mgr.locations[p] for p in route]  # LINKED traversal

    for i,p in enumerate(route):
        if i == len(route)-2:
            folium.Marker(coords[i], tooltip=f"Current: {p}",
                icon=folium.Icon(color="blue", icon="play")).add_to(m)
        elif i == len(route)-1:
            folium.Marker(coords[i], tooltip=f"Next: {p}",
                icon=folium.Icon(color="green", icon="flag")).add_to(m)
        else:
            folium.Marker(coords[i], tooltip=p).add_to(m)

    for i in range(len(coords)-1):
        path=get_route(coords[i],coords[i+1])

        if i == len(coords)-2:
            folium.PolyLine(path,color="black",weight=9,opacity=0.5).add_to(m)
            folium.PolyLine(path,color="#22c55e",weight=6).add_to(m)
        else:
            folium.PolyLine(path,color="#9ca3af",weight=4,opacity=0.6).add_to(m)

    return m


# ===========================
# 📦 MODULE 4: BACKTRACKING (Unit 2)
# Data Structure: Stack
# ===========================

if "mgr" not in st.session_state:
    st.session_state.mgr=LocationManager()
    st.session_state.queue=DeliveryQueue()
    st.session_state.current="Warehouse"
    st.session_state.route=["Warehouse"]
    st.session_state.finished=False
    st.session_state.history=[]   # STACK


mgr=st.session_state.mgr
q=st.session_state.queue


# ===========================
# UI USING ALL MODULES
# ===========================

st.markdown('<div class="main-title">Coimbatore Logistics Optimizer</div>',True)

col1,col2=st.columns([1,2])

with col1:
    st.markdown('<div class="card">',True)
    st.markdown('<div class="section">📍 Select Stops</div>',True)

    stops=st.multiselect("Choose delivery locations",mgr.names[1:])

    if st.button("➕ Add Stops"):
        q._items.clear()
        st.session_state.route=["Warehouse"]
        st.session_state.current="Warehouse"
        st.session_state.history=[]

        ordered=optimize_order("Warehouse",stops,mgr)
        for s in ordered:
            q.add(s)

        st.toast("Optimized route ready 🚀")

    if st.button("➡️ Next Delivery"):
        if st.session_state.finished:
            st.session_state.route=["Warehouse"]
            st.session_state.current="Warehouse"
            st.session_state.finished=False
            st.toast("Restarted 🔄")
        else:
            st.session_state.history.append({
                "route": list(st.session_state.route),
                "queue": list(q._items),
                "current": st.session_state.current
            })

            nxt=q.next(st.session_state.current,mgr)
            if nxt:
                st.session_state.current=nxt
                st.session_state.route.append(nxt)
                st.toast(f"Delivering to {nxt}")

            if not q._items and st.session_state.current!="Warehouse":
                st.session_state.route.append("Warehouse")
                st.session_state.current="Warehouse"
                st.session_state.finished=True
                st.toast("All deliveries completed 🏁")

    if st.button("↩️ Undo"):
        if st.session_state.history:
            prev=st.session_state.history.pop()   # STACK POP
            st.session_state.route=prev["route"]
            q._items=prev["queue"]
            st.session_state.current=prev["current"]
            st.session_state.finished=False
            st.toast("Undo successful")

    if st.button("🔄 Reset"):
        q._items.clear()
        st.session_state.route=["Warehouse"]
        st.session_state.current="Warehouse"
        st.session_state.history=[]
        st.toast("Reset complete")

    st.write("📦 Optimized Queue:",q._items)
    st.markdown('</div>',True)

with col2:
    st.markdown('<div class="card">',True)
    st.markdown('<div class="section">🗺️ Live Route</div>',True)

    st.write(st.session_state.route)

    st_folium(build_map(st.session_state.route,mgr),
              use_container_width=True,height=500)

    st.markdown('</div>',True)