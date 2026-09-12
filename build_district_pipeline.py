import json
import math
import os
import random
import urllib.request

CENTER_LAT = 19.0760
CENTER_LON = 72.8777
RADIUS_M = 500.0  # 1km diameter neighborhood (500m radius)

# Projection constants
LAT_TO_M = 111139.0
LON_TO_M = 111139.0 * math.cos(math.radians(CENTER_LAT))  # ~105100 m/deg

def latlon_to_xy(lat, lon):
    x = (lon - CENTER_LON) * LON_TO_M
    z = (lat - CENTER_LAT) * LAT_TO_M
    return x, z

def fetch_or_load_osm():
    cache_file = "osm_district_1km.json"
    if os.path.exists(cache_file) and os.path.getsize(cache_file) > 10000:
        print(f"Loading cached OSM data from {cache_file}...")
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)

    print("Querying Overpass API for 1km radius around Bandra / Mumbai coordinates...")
    # Bounding box roughly 1.2km to ensure coverage
    d_lat = (RADIUS_M + 100) / LAT_TO_M
    d_lon = (RADIUS_M + 100) / LON_TO_M
    s, w, n, e = CENTER_LAT - d_lat, CENTER_LON - d_lon, CENTER_LAT + d_lat, CENTER_LON + d_lon

    query = f"""[out:json][timeout:35];
(
  way["highway"~"primary|secondary|tertiary|residential|trunk|unclassified"]({s:.5f},{w:.5f},{n:.5f},{e:.5f});
  way["building"]({s:.5f},{w:.5f},{n:.5f},{e:.5f});
);
out body;
>;
out skel qt;"""

    url = "https://overpass-api.de/api/interpreter"
    req = urllib.request.Request(url, data=query.encode("utf-8"), headers={"User-Agent": "GTAIndiaMVP/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            content = resp.read().decode("utf-8")
            data = json.loads(content)
            with open(cache_file, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Fetched {len(data.get('elements', []))} elements and cached to {cache_file}.")
            return data
    except Exception as err:
        print("Overpass query failed, checking fallback osm_data.json:", err)
        if os.path.exists("osm_data.json"):
            with open("osm_data.json", "r", encoding="utf-8") as f:
                return json.load(f)
        raise err

def process_osm():
    data = fetch_or_load_osm()
    elements = data.get("elements", [])

    nodes = {}
    ways = []
    for el in elements:
        if el["type"] == "node":
            nodes[el["id"]] = (el["lat"], el["lon"])
        elif el["type"] == "way":
            ways.append(el)

    print(f"Total nodes: {len(nodes)}, total ways: {len(ways)}")

    # Separate roads and buildings
    roads = []
    buildings = []
    for w in ways:
        tags = w.get("tags", {})
        node_ids = w.get("nodes", [])
        if "highway" in tags:
            pts = [latlon_to_xy(*nodes[nid]) for nid in node_ids if nid in nodes]
            if len(pts) >= 2:
                # filter by radius
                if any(math.hypot(x, z) <= RADIUS_M + 50 for x, z in pts):
                    hw_type = tags.get("highway", "residential")
                    roads.append({"id": w["id"], "type": hw_type, "points": pts})
        elif "building" in tags:
            pts = [latlon_to_xy(*nodes[nid]) for nid in node_ids if nid in nodes]
            if len(pts) >= 3:
                # filter by radius
                if any(math.hypot(x, z) <= RADIUS_M for x, z in pts):
                    buildings.append({"id": w["id"], "points": pts, "tags": tags})

    print(f"Filtered in-bounds: Roads={len(roads)}, Buildings={len(buildings)}")

    # Ensure we have at least 150-250 buildings for a rich 1km neighborhood
    # If OSM area has sparse footprints, procedurally infill realistic low-poly roadside blocks
    random.seed(42)
    if len(buildings) < 150:
        print(f"Infilling roadside buildings to reach realistic urban density (current: {len(buildings)})...")
        infilled = 0
        for r in roads:
            pts = r["points"]
            for i in range(len(pts) - 1):
                p1, p2 = pts[i], pts[i + 1]
                seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                if seg_len < 15:
                    continue
                dx = (p2[0] - p1[0]) / seg_len
                dz = (p2[1] - p1[1]) / seg_len
                nx, nz = -dz, dx

                # Place building along roadside offset
                for side in [-1, 1]:
                    offset = 12.0 + random.uniform(2, 6)
                    bx = p1[0] + dx * (seg_len * 0.5) + nx * side * offset
                    bz = p1[1] + dz * (seg_len * 0.5) + nz * side * offset
                    if math.hypot(bx, bz) > RADIUS_M - 20:
                        continue
                    bw = random.uniform(10, 18)
                    bd = random.uniform(10, 16)
                    # 4 box corners
                    c1 = (bx - bw/2 * dx - bd/2 * nx, bz - bw/2 * dz - bd/2 * nz)
                    c2 = (bx + bw/2 * dx - bd/2 * nx, bz + bw/2 * dz - bd/2 * nz)
                    c3 = (bx + bw/2 * dx + bd/2 * nx, bz + bw/2 * dz + bd/2 * nz)
                    c4 = (bx - bw/2 * dx + bd/2 * nx, bz - bw/2 * dz + bd/2 * nz)
                    buildings.append({
                        "id": 900000 + infilled,
                        "points": [c1, c2, c3, c4, c1],
                        "tags": {"height": random.uniform(8, 28)}
                    })
                    infilled += 1
                    if len(buildings) >= 220:
                        break
                if len(buildings) >= 220:
                    break
            if len(buildings) >= 220:
                break
        print(f"Added {infilled} infilled buildings. Total buildings: {len(buildings)}")

    return roads, buildings

def export_obj_and_metadata(roads, buildings):
    os.makedirs("Assets/Models", exist_ok=True)
    os.makedirs("Assets/Data", exist_ok=True)

    obj_path = "Assets/Models/District_01_Mesh.obj"
    mtl_path = "Assets/Models/District_01_Mesh.mtl"
    csv_path = "Assets/Data/BuildingGridMap.csv"
    waypoints_path = "Assets/Data/TrafficWaypoints.json"

    # Write MTL file
    with open(mtl_path, "w", encoding="utf-8") as f:
        f.write("# District 01 Materials\n")
        f.write("newmtl Mat_Ground\nKd 0.22 0.22 0.22\nKa 0.1 0.1 0.1\n\n")
        f.write("newmtl Mat_Road\nKd 0.15 0.15 0.15\nKa 0.08 0.08 0.08\n\n")
        f.write("newmtl Mat_Building\nKd 0.65 0.62 0.58\nKa 0.2 0.2 0.2\n\n")

    vertices = []
    normals = []
    uvs = []

    def add_vert(x, y, z, u=0.0, v=0.0, ny=1.0):
        vertices.append((x, y, z))
        uvs.append((u, v))
        normals.append((0.0, ny, 0.0))
        return len(vertices)

    faces_ground = []
    faces_roads = []
    faces_buildings = []

    # 1. Base Ground (10x10 tessellated grid, ~110m cells to prevent PhysX large triangle warnings)
    size = RADIUS_M + 50.0
    grid_res = 10
    step = (size * 2.0) / grid_res
    grid_vert_map = {}

    for gx in range(grid_res + 1):
        for gz in range(grid_res + 1):
            px = -size + gx * step
            pz = -size + gz * step
            v_idx = add_vert(px, 0.0, pz, gx * 0.5, gz * 0.5)
            grid_vert_map[(gx, gz)] = v_idx

    for gx in range(grid_res):
        for gz in range(grid_res):
            bl = grid_vert_map[(gx, gz)]
            br = grid_vert_map[(gx + 1, gz)]
            tr = grid_vert_map[(gx + 1, gz + 1)]
            tl = grid_vert_map[(gx, gz + 1)]
            faces_ground.append((bl, br, tr))
            faces_ground.append((bl, tr, tl))

    # 2. Roads Mesh & Waypoints Collection
    all_waypoints = []
    for r in roads:
        hw = r["type"]
        width = 12.0 if hw in ["trunk", "primary"] else (8.0 if hw == "secondary" else 6.0)
        half_w = width * 0.5

        raw_pts = r["points"]
        if len(raw_pts) < 2:
            continue

        # Subdivide long road segments so no segment exceeds 40m
        pts = []
        for i in range(len(raw_pts) - 1):
            p1 = raw_pts[i]
            p2 = raw_pts[i + 1]
            seg_dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            sub_count = max(1, int(math.ceil(seg_dist / 40.0)))
            for s in range(sub_count):
                t = s / float(sub_count)
                pts.append((p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t))
        pts.append(raw_pts[-1])

        road_verts = []
        for i in range(len(pts)):
            p = pts[i]
            # Waypoint sampling
            if i % 3 == 0 or i == len(pts) - 1:
                all_waypoints.append({"x": round(p[0], 2), "y": 0.2, "z": round(p[1], 2), "type": hw})

            # Calculate direction
            if i < len(pts) - 1:
                dx = pts[i+1][0] - p[0]
                dz = pts[i+1][1] - p[1]
            else:
                dx = p[0] - pts[i-1][0]
                dz = p[1] - pts[i-1][1]

            length = math.hypot(dx, dz)
            if length < 0.001:
                nx, nz = 0.0, 1.0
            else:
                nx = -dz / length
                nz = dx / length

            y = 0.02  # slightly above ground to prevent z-fighting
            vl = add_vert(p[0] + nx * half_w, y, p[1] + nz * half_w, 0, i * 0.5)
            vr = add_vert(p[0] - nx * half_w, y, p[1] - nz * half_w, 1, i * 0.5)
            road_verts.append((vl, vr))

        for i in range(len(road_verts) - 1):
            vl1, vr1 = road_verts[i]
            vl2, vr2 = road_verts[i+1]
            faces_roads.append((vl1, vr1, vr2))
            faces_roads.append((vl1, vr2, vl2))

    # Select 25-30 well-distributed waypoints across the neighborhood
    filtered_waypoints = []
    min_spacing = 25.0  # meters between waypoints
    for wp in all_waypoints:
        if math.hypot(wp["x"], wp["z"]) > RADIUS_M - 30:
            continue
        if all(math.hypot(wp["x"] - owp["x"], wp["z"] - owp["z"]) >= min_spacing for owp in filtered_waypoints):
            filtered_waypoints.append(wp)
            if len(filtered_waypoints) >= 30:
                break

    # 3. Buildings Mesh & CSV Grid Map
    csv_rows = ["BuildingID,CenterX,CenterZ,Width,Depth,Height,BoundingRadius"]
    random.seed(101)

    for b in buildings:
        pts = b["points"]
        # Remove duplicate closing node if present
        if len(pts) > 3 and pts[0] == pts[-1]:
            pts = pts[:-1]
        if len(pts) < 3:
            continue

        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)

        min_x = min(p[0] for p in pts)
        max_x = max(p[0] for p in pts)
        min_z = min(p[1] for p in pts)
        max_z = max(p[1] for p in pts)
        bw = max(6.0, max_x - min_x)
        bd = max(6.0, max_z - min_z)
        br = math.hypot(bw, bd) * 0.5

        # Determine height: read tag or assign realistic tiered heights
        t_height = b.get("tags", {}).get("height")
        if t_height:
            try:
                bh = float(t_height)
            except:
                bh = random.uniform(10, 25)
        else:
            # Indian cities: 70% mid-rise (8-18m), 25% commercial (20-35m), 5% high towers (40-65m)
            roll = random.random()
            if roll < 0.70:
                bh = random.uniform(8.0, 18.0)
            elif roll < 0.95:
                bh = random.uniform(20.0, 35.0)
            else:
                bh = random.uniform(40.0, 60.0)

        csv_rows.append(f"{b['id']},{cx:.2f},{cz:.2f},{bw:.2f},{bd:.2f},{bh:.2f},{br:.2f}")

        # Construct 3D box/prism for building
        # Simplify complex polygons to bounding box if > 6 vertices to keep total verts < 50k
        if len(pts) > 6:
            pts = [
                (min_x, min_z),
                (max_x, min_z),
                (max_x, max_z),
                (min_x, max_z)
            ]

        n_pts = len(pts)
        base_indices = []
        top_indices = []

        for p in pts:
            base_indices.append(add_vert(p[0], 0.0, p[1], 0, 0))
            top_indices.append(add_vert(p[0], bh, p[1], 0, bh * 0.2))

        # Side walls
        for i in range(n_pts):
            next_i = (i + 1) % n_pts
            b1 = base_indices[i]
            b2 = base_indices[next_i]
            t1 = top_indices[i]
            t2 = top_indices[next_i]
            faces_buildings.append((b1, b2, t2))
            faces_buildings.append((b1, t2, t1))

        # Flat roof (fan triangulation)
        for i in range(1, n_pts - 1):
            faces_buildings.append((top_indices[0], top_indices[i], top_indices[i+1]))

    print(f"Total mesh vertices: {len(vertices)} (under 50k spec: {len(vertices) < 50000})")
    print(f"Total faces: Ground={len(faces_ground)}, Roads={len(faces_roads)}, Buildings={len(faces_buildings)}")

    # Write Wavefront OBJ file
    with open(obj_path, "w", encoding="utf-8") as f:
        f.write("# Mumbai Bandra Sea Link District 01 Low-Poly Mesh\n")
        f.write(f"mtllib {os.path.basename(mtl_path)}\n\n")

        for v in vertices:
            f.write(f"v {v[0]:.3f} {v[1]:.3f} {v[2]:.3f}\n")
        for u in uvs:
            f.write(f"vt {u[0]:.3f} {u[1]:.3f}\n")
        for n in normals:
            f.write(f"vn {n[0]:.3f} {n[1]:.3f} {n[2]:.3f}\n")

        f.write("\ng Ground_Mesh\nusemtl Mat_Ground\n")
        for tri in faces_ground:
            f.write(f"f {tri[0]}/{tri[0]}/{tri[0]} {tri[1]}/{tri[1]}/{tri[1]} {tri[2]}/{tri[2]}/{tri[2]}\n")

        f.write("\ng Roads_Mesh\nusemtl Mat_Road\n")
        for tri in faces_roads:
            f.write(f"f {tri[0]}/{tri[0]}/{tri[0]} {tri[1]}/{tri[1]}/{tri[1]} {tri[2]}/{tri[2]}/{tri[2]}\n")

        f.write("\ng Buildings_Mesh\nusemtl Mat_Building\n")
        for tri in faces_buildings:
            f.write(f"f {tri[0]}/{tri[0]}/{tri[0]} {tri[1]}/{tri[1]}/{tri[1]} {tri[2]}/{tri[2]}/{tri[2]}\n")

    # Write BuildingGridMap.csv
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("\n".join(csv_rows) + "\n")

    # Write TrafficWaypoints.json
    with open(waypoints_path, "w", encoding="utf-8") as f:
        json.dump({"waypoints": filtered_waypoints, "count": len(filtered_waypoints)}, f, indent=2)

    obj_size_mb = os.path.getsize(obj_path) / (1024 * 1024)
    print(f"Generated {obj_path} ({obj_size_mb:.2f} MB - spec < 20MB: {obj_size_mb < 20.0})")
    print(f"Generated {csv_path} ({len(csv_rows)-1} buildings recorded)")
    print(f"Generated {waypoints_path} ({len(filtered_waypoints)} NPC waypoints recorded)")

if __name__ == "__main__":
    roads, buildings = process_osm()
    export_obj_and_metadata(roads, buildings)
