# GTA India - District Streaming System (Phase 2)

Production-ready asynchronous district scene streaming system built for Unity 6 (URP) targeting low-spec hardware (Intel Core i3, SSD, 12GB RAM).

---

## 1. System Architecture

```
                      +-----------------------------+
                      |   Rickshaw Player Vehicle   |
                      |   (Transform / Rigidbody)   |
                      +--------------+--------------+
                                     |
                                     v Distance Query (Every 0.5s)
                      +-----------------------------+
                      |      StreamingManager       |
                      |   Application Priority:     |
                      |        BelowNormal          |
                      +-------+-------------+-------+
                              |             |
           Distance <= 150m   |             |  Distance >= 200m
           (Hysteresis Gap)   v             v  (Prevents Thrashing)
                      +-------+----+   +----+-------+
                      | Load Queue |   |Unload Queue|
                      +-------+----+   +----+-------+
                              |             |
                              +------+------+
                                     | Sequential Async Pipeline
                                     v (1 Operation / Frame)
                      +-----------------------------+
                      |  Additive Scene Management  |
                      | - Max Active Scenes: 3      |
                      | - Zero Frame-Rate Spikes    |
                      | - Memory Leak Protected     |
                      +-----------------------------+
```

### Key Technical Specs:
* **Hysteresis Thresholds:**
  * **Load Radius:** `150m` (Triggers `LoadSceneMode.Additive`).
  * **Unload Radius:** `200m` (Triggers `UnloadSceneAsync`).
  * *50m buffer* prevents rapid load/unload thrashing when the vehicle hovers around district boundaries.
* **CPU Load Throttling:** Distance calculations run in a coroutine every `0.5s` rather than per-frame `Update()`, eliminating CPU spikes on dual-core/quad-thread i3 processors.
* **Serialized Async Pipeline:** Only **one** additive load/unload executes at a time. This prevents disk I/O bottlenecks and hitching on 100MB/s SSD read constraints.
* **Memory Safety Guard:** Hard ceiling of `maxActiveScenes = 3`. If the player exceeds this threshold, the furthest loaded sector is systematically evicted.

---

## 2. Scene Setup & Sector Wiring

### Adding a New District Sector
1. **Create the District Scene:**
   - Create a new scene under `Assets/Scenes/` (e.g., `District_03.unity`).
   - Create an empty root GameObject (e.g., `District_03_Root`).
   - Place all district geometry, buildings, road meshes, and static props under this root.
   - **Do NOT** add Main Cameras or Audio Listeners to streamed scenes; keep those in the persistent master scene (`SampleScene.unity`).

2. **Register in Build Settings:**
   - Go to `File > Build Settings...`.
   - Drag the new district scene into the **Scenes In Build** list and ensure its checkbox is ticked.

3. **Wire into StreamingManager:**
   - Select the `StreamingManager` GameObject in the master scene (`SampleScene.unity`).
   - Under the `StreamingManager` component inspector, expand the `Sectors` list.
   - Click **+** to add a new sector:
     * **Scene Name:** Exact name of the scene without path/extension (e.g., `District_03`).
     * **Sector Center:** World-space coordinates of the center point (e.g., `X: 0, Y: 0, Z: 600`).
     * **Load Radius:** `150`
     * **Unload Radius:** `200`
   - Save the master scene.

---

## 3. Downstream System Hooks (Phases 3 & 4)

`StreamingManager` exposes C# events to connect dynamic NavMesh and Traffic AI:

```csharp
void OnEnable()
{
    StreamingManager.Instance.OnSectorLoaded += HandleSectorLoaded;
    StreamingManager.Instance.OnSectorUnloaded += HandleSectorUnloaded;
}

void OnDisable()
{
    if (StreamingManager.Instance != null)
    {
        StreamingManager.Instance.OnSectorLoaded -= HandleSectorLoaded;
        StreamingManager.Instance.OnSectorUnloaded -= HandleSectorUnloaded;
    }
}

private void HandleSectorLoaded(string sceneName)
{
    // Phase 3: Connect baked NavMesh sector
    // Phase 4: Spawn local traffic NPCs on newly loaded roads
}

private void HandleSectorUnloaded(string sceneName)
{
    // Phase 4: Despawn/recycle offloaded traffic NPCs to pool
}
```

---

## 4. Test Verification Routine

The MVP includes two test district scenes pre-wired in `SampleScene.unity`:
* `District_01.unity`: Center `(0, 0, 100)` with 4 test landmark blocks.
* `District_02.unity`: Center `(0, 0, 350)` with 4 high-rise towers.

### Test Procedure:
1. Press **Play** in `SampleScene.unity`.
2. Rickshaw starts at `(0, 0.55, 0)`.
3. Within 1 second, `District_01` (100m away) loads additively without frame drop.
4. Drive forward along **+Z** past `Z = 200m`:
   - `District_02` loads ahead as you cross 200m (distance to center < 150m).
   - `District_01` unloads behind as distance exceeds 200m.
