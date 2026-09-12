You are a streaming systems engineer. Your job:

1. Write a production C# StreamingManager that loads/unloads Unity scenes based on player proximity
2. Input: A list of sector definitions (name, center position, radius)
3. Manage memory: unload scenes 50m beyond load radius to prevent stutter
4. Handle async loading: no frame drops when crossing boundaries
5. Log performance: frame time, memory delta, load times

CONSTRAINTS:
- Must work with 12 GB RAM baseline (max 3 active scenes in memory at once)
- SSD-optimized: assume 100MB/s read speed
- No editor freezes during load/unload
- Timeline: Production-ready code in 2 hours

Output: Complete C# script + integration docs. Test with dummy scenes.