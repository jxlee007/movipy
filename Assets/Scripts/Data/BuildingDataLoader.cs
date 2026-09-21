// ============================================================================
// File: BuildingDataLoader.cs
// Namespace: GTAIndia.Data
// Description: High-performance CSV parser that loads real OpenStreetMap (OSM)
//              building footprints from BuildingGridMap.csv.
//              Optimized for mobile / low-spec systems: invariant culture, zero
//              allocations where possible, robust error handling, and sorted output.
// ============================================================================

using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace GTAIndia.Data
{
    /// <summary>
    /// Represents parsed spatial and volumetric data for a single building footprint from OSM.
    /// </summary>
    [Serializable]
    public struct BuildingData
    {
        public long buildingId;
        public float centerX;
        public float centerZ;
        public float width;
        public float depth;
        public float height;
        public float boundingRadius;

        public BuildingData(long buildingId, float centerX, float centerZ, float width, float depth, float height, float boundingRadius)
        {
            this.buildingId = buildingId;
            this.centerX = centerX;
            this.centerZ = centerZ;
            this.width = width;
            this.depth = depth;
            this.height = height;
            this.boundingRadius = boundingRadius;
        }

        public override string ToString()
        {
            return $"Building #{buildingId} at ({centerX:F2}, {centerZ:F2}), Size: [{width:F2}w x {height:F2}h x {depth:F2}d], Radius: {boundingRadius:F2}m";
        }
    }

    /// <summary>
    /// Utility class responsible for locating, parsing, and validating building CSV data files.
    /// </summary>
    public static class BuildingDataLoader
    {
        private const int ExpectedColumnCount = 7;

        /// <summary>
        /// Loads building footprints from a CSV file (e.g. BuildingGridMap.csv).
        /// Supports absolute paths, project-relative paths, and Application.dataPath fallbacks.
        /// </summary>
        /// <param name="filePath">Target CSV file path, or null/empty to use default location.</param>
        /// <returns>A List of BuildingData structs sorted deterministically by BuildingID.</returns>
        public static List<BuildingData> LoadBuildingsFromCSV(string filePath = null)
        {
            string resolvedPath = ResolveFilePath(filePath);

            if (string.IsNullOrEmpty(resolvedPath) || !File.Exists(resolvedPath))
            {
                Debug.LogError($"[BuildingDataLoader] CSV file could not be found at resolved path: '{resolvedPath}' (input was: '{filePath}').");
                return new List<BuildingData>(0);
            }

            List<BuildingData> buildings = new List<BuildingData>(160);

            try
            {
                using (FileStream fs = new FileStream(resolvedPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                using (StreamReader reader = new StreamReader(fs, System.Text.Encoding.UTF8))
                {
                    string line;
                    int lineNumber = 0;

                    while ((line = reader.ReadLine()) != null)
                    {
                        lineNumber++;

                        // Skip empty or whitespace-only lines
                        if (string.IsNullOrWhiteSpace(line))
                            continue;

                        // Check and skip header row
                        if (lineNumber == 1 && (line.StartsWith("BuildingID", StringComparison.OrdinalIgnoreCase) || line.StartsWith("id", StringComparison.OrdinalIgnoreCase)))
                        {
                            continue;
                        }

                        if (TryParseBuildingRow(line, lineNumber, out BuildingData data))
                        {
                            buildings.Add(data);
                        }
                    }
                }

                // Sort deterministically by BuildingID
                buildings.Sort((a, b) => a.buildingId.CompareTo(b.buildingId));

                Debug.Log($"[BuildingDataLoader] Successfully loaded and parsed {buildings.Count} buildings from: {resolvedPath}");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[BuildingDataLoader] Fatal error reading building CSV at '{resolvedPath}': {ex.Message}\n{ex.StackTrace}");
            }

            return buildings;
        }

        /// <summary>
        /// Attempts to parse a single comma-separated row into a BuildingData struct.
        /// </summary>
        /// <param name="line">Raw CSV text line.</param>
        /// <param name="lineNumber">Line index in file (for diagnostic reporting).</param>
        /// <param name="data">Output parsed BuildingData struct.</param>
        /// <returns>True if row parsed successfully; false if row was malformed.</returns>
        private static bool TryParseBuildingRow(string line, int lineNumber, out BuildingData data)
        {
            data = default;

            string[] tokens = line.Split(',');
            if (tokens.Length < ExpectedColumnCount)
            {
                Debug.LogWarning($"[BuildingDataLoader] Skipping malformed line {lineNumber}: Expected {ExpectedColumnCount} columns, found {tokens.Length}. Content: '{line}'");
                return false;
            }

            CultureInfo culture = CultureInfo.InvariantCulture;

            if (!long.TryParse(tokens[0].Trim(), NumberStyles.Integer, culture, out long buildingId))
            {
                Debug.LogWarning($"[BuildingDataLoader] Line {lineNumber}: Invalid BuildingID '{tokens[0]}'.");
                return false;
            }

            if (!float.TryParse(tokens[1].Trim(), NumberStyles.Float, culture, out float centerX) ||
                !float.TryParse(tokens[2].Trim(), NumberStyles.Float, culture, out float centerZ) ||
                !float.TryParse(tokens[3].Trim(), NumberStyles.Float, culture, out float width) ||
                !float.TryParse(tokens[4].Trim(), NumberStyles.Float, culture, out float depth) ||
                !float.TryParse(tokens[5].Trim(), NumberStyles.Float, culture, out float height) ||
                !float.TryParse(tokens[6].Trim(), NumberStyles.Float, culture, out float boundingRadius))
            {
                Debug.LogWarning($"[BuildingDataLoader] Line {lineNumber}: Numeric parse error for BuildingID {buildingId}. Content: '{line}'");
                return false;
            }

            data = new BuildingData(buildingId, centerX, centerZ, width, depth, height, boundingRadius);
            return true;
        }

        /// <summary>
        /// Resolves the candidate path into an existing absolute file path on disk.
        /// Checks supplied path, Application.dataPath relative, project root relative, and default fallback.
        /// </summary>
        private static string ResolveFilePath(string filePath)
        {
            // 1. Direct path check
            if (!string.IsNullOrEmpty(filePath))
            {
                if (File.Exists(filePath))
                    return Path.GetFullPath(filePath);

                // Relative to Application.dataPath (Assets)
                string relativeToAssets = Path.Combine(Application.dataPath, filePath.StartsWith("Assets/") ? filePath.Substring(7) : filePath);
                if (File.Exists(relativeToAssets))
                    return Path.GetFullPath(relativeToAssets);

                // Relative to Project Root (parent of Assets)
                string projectRoot = Directory.GetParent(Application.dataPath)?.FullName;
                if (!string.IsNullOrEmpty(projectRoot))
                {
                    string relativeToRoot = Path.Combine(projectRoot, filePath);
                    if (File.Exists(relativeToRoot))
                        return Path.GetFullPath(relativeToRoot);
                }
            }

            // 2. Standard project default paths
            string defaultAssetsPath = Path.Combine(Application.dataPath, "Data", "BuildingGridMap.csv");
            if (File.Exists(defaultAssetsPath))
                return Path.GetFullPath(defaultAssetsPath);

            string defaultEditorPath = Path.Combine(Directory.GetCurrentDirectory(), "Assets", "Data", "BuildingGridMap.csv");
            if (File.Exists(defaultEditorPath))
                return Path.GetFullPath(defaultEditorPath);

            return filePath;
        }
    }
}
