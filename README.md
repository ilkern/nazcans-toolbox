
# Nazcan's Toolbox (v1.0)

**Nazcan's Toolbox** is an all-in-one Blender add-on designed to accelerate modeling, UV editing, LOD management, and scene cleanup tasks within the 3D Viewport.

## Installation

1. Download the `.zip` file or save the `nazcan_toolbox.py` script.
2. Open Blender and go to `Edit > Preferences > Add-ons`.
3. Click **Install** and select the file.
4. Enable "Nazcan's Toolbox" from the list.
5. Press **N** in the 3D Viewport to access the **Nazcan's Toolbox** tab.

## Features

### 1. Transform & Snapping
Access the most frequently used transform tools without diving into menus.
* **Transform Data:** View and edit Object Location, Rotation, and Scale directly from the panel.
* **Pivot & Orientation:** Switch Pivot Point (Cursor, Bounding Box, etc.) and Orientation (Global, Local) with a single click.
* **Snapping:** Quick access to advanced snap settings and operations (Selection to Cursor, Origin to Bottom, etc.).
* **Origin to Bottom:** Automatically moves the object's origin point to its lowest Z coordinate (base).

### 2. Modeling Tools
* **Mirror:** Quickly add Mirror modifiers on X, Y, or Z axes and toggle Clipping instantly.
* **Weighted Normals:** One-click setup for hard-surface modeling. Automatically applies Shade Smooth and adds a configured Weighted Normal modifier.
* **Clear Custom Normals:** Clears custom split normal data and removes related modifiers to fix shading artifacts.

### 3. UV Tools
Perform batch operations on multiple objects simultaneously.
* **Batch Rename:** Rename specific UV maps (e.g., the 2nd channel) across all selected objects.
* **Add UV & Pack:** Create a new UV layer and automatically pack it using Copy, Smart Project, or Lightmap Pack methods.
* **Seams from UV:** Mark edges as Seams based on existing UV islands.
* **Clear UVs:** Remove all UV maps from selected objects with one click.

### 4. LOD (Level of Detail) Management
Quick visibility controls for game development workflows.
* Isolate objects in the viewport based on their naming suffixes (e.g., `_lod0`, `_lod1`, `_shadowproxy`).
* Quickly toggle visibility to show "Only LOD0" or "Only Proxies".

### 5. Other Tools (Cleanup)
* **Obj Name -> Data Name:** Synchronizes the Mesh Data name with the Object name.
* **Material Cleanup:** Remove unused material slots or clear all materials from selected objects instantly.

## Release Notes (v1.0.0)
* First stable release.
* Panel layout optimized for better readability.
* Weighted Normal operator simplified for efficiency.

---
**Author:** İlker Nazcan
