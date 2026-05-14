from pathlib import Path
from contextlib import redirect_stdout

import numpy as np
import pandas as pd
from plyfile import PlyData


ROI_PATH = Path("data/processed/roi_road_section.ply")
OUTPUT_PATH = Path("outputs/roi_analysis_summary.txt")

LABEL_NAMES = {
    0: "Unclassified",
    1: "Ground",
    2: "Road_markings",
    3: "Natural",
    4: "Building",
    5: "Utility_line",
    6: "Pole",
    7: "Car",
    8: "Fence",
}


def load_ply_with_labels(path: Path) -> pd.DataFrame:
    ply = PlyData.read(path)
    vertex = ply["vertex"].data
    columns = vertex.dtype.names

    print("\n--- PLY Columns Found ---")
    print(columns)

    required = {"x", "y", "z"}
    if not required.issubset(columns):
        raise ValueError("PLY file must contain x, y, z columns.")

    df = pd.DataFrame({
        "x": vertex["x"],
        "y": vertex["y"],
        "z": vertex["z"],
    })

    label_column_options = ["Label", "label", "scalar_Label", "scalar_label"]

    for col in label_column_options:
        if col in columns:
            df["label"] = vertex[col]
            print(f"\nUsing label column: {col}")
            break
    else:
        raise ValueError(
            "No label column found in this PLY file. "
            f"Available columns are: {columns}"
        )

    return df


def print_geometry_stats(df: pd.DataFrame) -> None:
    print("\n--- ROI Geometry Stats ---")
    print(f"Number of points: {len(df):,}")

    min_xyz = df[["x", "y", "z"]].min()
    max_xyz = df[["x", "y", "z"]].max()
    range_xyz = max_xyz - min_xyz

    print("\nMin XYZ:")
    print(min_xyz)

    print("\nMax XYZ:")
    print(max_xyz)

    print("\nRange XYZ:")
    print(range_xyz)

    print(f"\nApprox. X range: {range_xyz['x']:.3f}")
    print(f"Approx. Y range: {range_xyz['y']:.3f}")
    print(f"Elevation/Z range: {range_xyz['z']:.3f}")


def print_label_counts(df: pd.DataFrame) -> None:
    print("\n--- Label Counts ---")

    counts = df["label"].astype(int).value_counts().sort_index()
    total = len(df)

    rows = []
    for label_id, count in counts.items():
        rows.append({
            "label_id": label_id,
            "class_name": LABEL_NAMES.get(label_id, "Unknown"),
            "points": count,
            "percent": round((count / total) * 100, 2),
        })

    table = pd.DataFrame(rows)
    print(table.to_string(index=False))


def print_class_elevation_stats(df: pd.DataFrame, label_id: int) -> None:
    class_df = df[df["label"].astype(int) == label_id]
    class_name = LABEL_NAMES.get(label_id, "Unknown")

    print(f"\n--- Elevation Stats: {class_name} ({label_id}) ---")

    if class_df.empty:
        print("No points found for this class in the ROI.")
        return

    z_min = class_df["z"].min()
    z_max = class_df["z"].max()
    z_mean = class_df["z"].mean()

    print(f"Point count: {len(class_df):,}")
    print(f"Z min: {z_min:.3f}")
    print(f"Z max: {z_max:.3f}")
    print(f"Z mean: {z_mean:.3f}")
    print(f"Z range: {z_max - z_min:.3f}")


def estimate_rough_ground_slope(df: pd.DataFrame) -> None:
    ground = df[df["label"].astype(int) == 1].copy()

    print("\n--- Rough Ground Slope Estimate ---")

    if len(ground) < 100:
        print("Not enough ground points for slope estimate.")
        return

    ground = ground.sort_values("x")

    group_size = max(50, len(ground) // 10)

    start = ground.iloc[:group_size]
    end = ground.iloc[-group_size:]

    start_xy = start[["x", "y"]].mean().to_numpy()
    end_xy = end[["x", "y"]].mean().to_numpy()

    start_z = start["z"].mean()
    end_z = end["z"].mean()

    delta_z = end_z - start_z
    horizontal_distance = np.linalg.norm(end_xy - start_xy)

    print(f"Start average Z: {start_z:.3f}")
    print(f"End average Z: {end_z:.3f}")
    print(f"Elevation change: {delta_z:.3f}")
    print(f"Horizontal distance: {horizontal_distance:.3f}")

    if horizontal_distance == 0:
        print("Could not compute slope: horizontal distance is zero.")
        return

    slope = delta_z / horizontal_distance

    print(f"Slope ratio: {slope:.5f}")
    print(f"Slope percent: {slope * 100:.2f}%")


def run_analysis() -> None:
    if not ROI_PATH.exists():
        raise FileNotFoundError(f"Could not find ROI file: {ROI_PATH}")

    print(f"Analyzing ROI file: {ROI_PATH}")

    df = load_ply_with_labels(ROI_PATH)

    print_geometry_stats(df)
    print_label_counts(df)

    print_class_elevation_stats(df, 1)  # Ground
    print_class_elevation_stats(df, 2)  # Road markings
    print_class_elevation_stats(df, 6)  # Pole
    print_class_elevation_stats(df, 7)  # Car

    estimate_rough_ground_slope(df)


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    run_analysis()

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        with redirect_stdout(f):
            run_analysis()

    print(f"\nSaved analysis summary to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()