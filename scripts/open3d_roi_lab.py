from pathlib import Path
from contextlib import redirect_stdout

import numpy as np
import open3d as o3d


ROI_PATH = Path("data/processed/roi_road_section.ply")
OUTPUT_POINT_CLOUD = Path("data/processed/roi_downsampled_open3d.ply")
OUTPUT_SUMMARY = Path("outputs/open3d_summary.txt")


def run_open3d_lab() -> None:
    if not ROI_PATH.exists():
        raise FileNotFoundError(f"Could not find ROI file: {ROI_PATH}")

    print(f"Loading ROI with Open3D: {ROI_PATH}")

    pcd = o3d.io.read_point_cloud(str(ROI_PATH))

    if pcd.is_empty():
        raise ValueError("Open3D loaded an empty point cloud.")

    points = np.asarray(pcd.points)

    print("\n--- Original ROI ---")
    print(f"Number of points: {len(points):,}")
    print(f"Min XYZ: {points.min(axis=0)}")
    print(f"Max XYZ: {points.max(axis=0)}")
    print(f"Range XYZ: {points.max(axis=0) - points.min(axis=0)}")

    print("\n--- Downsampling ---")
    voxel_size = 0.10
    downsampled = pcd.voxel_down_sample(voxel_size=voxel_size)
    downsampled_points = np.asarray(downsampled.points)

    print(f"Voxel size: {voxel_size}")
    print(f"Downsampled points: {len(downsampled_points):,}")

    print("\n--- Normal Estimation ---")
    downsampled.estimate_normals(
        search_param=o3d.geometry.KDTreeSearchParamHybrid(
            radius=1.0,
            max_nn=30,
        )
    )
    print("Estimated normals for downsampled point cloud.")

    print("\n--- Plane Fit ---")
    plane_model, inliers = downsampled.segment_plane(
        distance_threshold=0.08,
        ransac_n=3,
        num_iterations=1000,
    )

    a, b, c, d = plane_model
    print(f"Plane equation: {a:.5f}x + {b:.5f}y + {c:.5f}z + {d:.5f} = 0")
    print(f"Plane inliers: {len(inliers):,} / {len(downsampled_points):,}")

    normal = np.array([a, b, c])
    normal = normal / np.linalg.norm(normal)

    vertical = np.array([0, 0, 1])
    angle_rad = np.arccos(abs(np.dot(normal, vertical)))
    angle_deg = np.degrees(angle_rad)

    print(f"Approximate plane angle from horizontal: {angle_deg:.3f} degrees")

    OUTPUT_POINT_CLOUD.parent.mkdir(parents=True, exist_ok=True)
    o3d.io.write_point_cloud(str(OUTPUT_POINT_CLOUD), downsampled)
    print(f"\nSaved downsampled point cloud to: {OUTPUT_POINT_CLOUD}")


def main() -> None:
    OUTPUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)

    run_open3d_lab()

    with OUTPUT_SUMMARY.open("w", encoding="utf-8") as f:
        with redirect_stdout(f):
            run_open3d_lab()

    print(f"\nSaved Open3D summary to: {OUTPUT_SUMMARY}")

    print("\nOpening Open3D visualization window.")
    print("Take a screenshot, then close the window.")
    pcd = o3d.io.read_point_cloud(str(OUTPUT_POINT_CLOUD))
    o3d.visualization.draw_geometries([pcd])


if __name__ == "__main__":
    main()