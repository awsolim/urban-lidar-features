# LiDAR Interview Prep Lab Log

## Purpose

This lab is for building practical familiarity with point cloud inspection, annotation/QC thinking, and basic LiDAR workflow concepts for the transportation infrastructure interview.

The focus so far is CloudCompare and a real urban point cloud dataset with semantic labels.

---

## Dataset

I used Toronto urban point cloud `.ply` files.

The point cloud includes a scalar field called `Label`, with these semantic classes:

| Label ID | Class |
|---:|---|
| 0 | Unclassified |
| 1 | Ground |
| 2 | Road_markings |
| 3 | Natural |
| 4 | Building |
| 5 | Utility_line |
| 6 | Pole |
| 7 | Car |
| 8 | Fence |

This is useful for interview prep because it lets me inspect labeled point cloud data in a way that relates to annotation and quality control.

---

## Phase A — Label Inspection in CloudCompare

### What I did

I loaded the Toronto point cloud tiles into CloudCompare and focused on one tile:

`L004 - Cloud`

I inspected the scalar fields available in the file:

- `Intensity`
- `GPSTime`
- `ScanAngleRank`
- `Label`

I switched the active scalar field to:

`Label`

I also changed the color scale to:

`High contrast`

### Why this matters

The `Label` scalar field represents semantic classes, not continuous values.

Using a high-contrast color scale made it easier to visually distinguish categories such as ground, road markings, buildings, vegetation, cars, poles, and fences.

### Interview takeaway

I can explain that I inspected a labeled urban point cloud in CloudCompare and used the semantic `Label` field to understand how different object classes appear in 3D LiDAR data.

---

## Phase B — Isolating Specific Classes

### What I did

I used the `Label` scalar field to isolate specific semantic classes.

The main classes I focused on were:

- `Ground = 1`
- `Road_markings = 2`

I used CloudCompare’s scalar field filtering to view these classes separately.

### Why this matters

This helped me understand how annotation/QC can be done class by class.

For example:

- Ground points should appear as continuous road/sidewalk/ground-like surfaces.
- Road marking points should appear as thin painted markings on the road surface.

### Interview takeaway

I can explain that I practiced filtering labeled point cloud data by class to check whether individual semantic labels made visual sense.

---

## Phase C — Cropping a Region of Interest

### What I did

I cropped a smaller road-section region of interest from the full `L004 - Cloud` tile.

The cropped ROI included:

- road surface
- road markings
- nearby roadside context

I exported the cropped region as a separate point cloud file.

### Why this matters

The full tile is large, so cropping a smaller region makes the data easier to inspect and work with.

This reflects a realistic LiDAR workflow where large datasets are broken into smaller areas before detailed annotation, QC, or feature analysis.

### Interview takeaway

I can explain that I selected a manageable road-section ROI from a larger urban point cloud so I could inspect it more carefully instead of trying to analyze the entire tile at once.

---

## Phase D — Cross-Section / Profile Inspection

### What I did

I used the cropped intersection ROI and created a cross-section/profile view in CloudCompare.

The cross-section was taken through a crosswalk/roadside area and viewed from the side. This allowed me to inspect the vertical structure of the scene instead of only viewing it from above.

### What I observed

The profile view showed:

- a mostly flat road/ground surface near the bottom
- road marking/crosswalk points lying on the road surface
- a curb-side or sidewalk-side elevation change near the edge
- vertical roadside objects such as poles, cars, or vegetation
- how labeled classes appear in a side-profile view

### Why this matters

A cross-section view is useful because many transportation infrastructure features are geometric. Curbs, ramps, slopes, sidewalk edges, and obstructions are easier to reason about when looking at height/elevation changes in profile view.

### Interview takeaway

I can explain that I used a cross-section of a cropped intersection ROI to inspect road, crosswalk, curb-side, and vertical object geometry. This helped me understand why LiDAR profile views are useful for annotation/QC and for extracting features such as curb transitions, slope, and elevation differences.

---

## Phase E — Python ROI Analysis

### What I did

I wrote a Python script to analyze the cropped intersection ROI exported from CloudCompare.

The script read the `.ply` file and extracted:

- XYZ point coordinates
- RGB values
- scalar fields
- semantic label field: `scalar_Label`

The script produced a saved output file:

`outputs/roi_analysis_summary.txt`

### Results

The cropped ROI contained:

- 818,107 total points
- approximately 53.6 m range in X
- approximately 58.2 m range in Y
- approximately 15.8 m range in Z/elevation

The ROI label distribution was:

| Class | Points | Percent |
|---|---:|---:|
| Unclassified | 17,213 | 2.10% |
| Ground | 589,852 | 72.10% |
| Road_markings | 63,741 | 7.79% |
| Natural | 25,602 | 3.13% |
| Building | 13,718 | 1.68% |
| Utility_line | 5,906 | 0.72% |
| Pole | 13,633 | 1.67% |
| Car | 88,442 | 10.81% |

### Observations

Most of the ROI was labeled as ground, which makes sense for an intersection/road-section crop.

Road markings had a small elevation range of about 0.458 m and a mean elevation close to the ground mean. This makes sense because road markings lie on the road surface.

Poles had a much larger elevation range of about 14.573 m, which matches the expected shape of vertical roadside objects.

Cars had an elevation range of about 2.427 m, which is reasonable for vehicle-shaped objects sitting on the road.

The rough ground slope estimate was about 0.46%, based on comparing average ground elevation across the ROI.

### Why this matters

This phase connected visual point cloud inspection to quantitative analysis.

Instead of only viewing the point cloud in CloudCompare, I used Python to extract class counts, elevation statistics, and a rough slope estimate. This relates to the role because the project involves annotation/QC, Python workflows, and geometric feature extraction from LiDAR data.

### Interview takeaway

I can explain that I analyzed the cropped ROI with Python to compute label distributions and basic geometric/elevation measurements. I can also explain how those results support QC, such as checking whether road markings lie near ground elevation or whether poles have the expected vertical structure.

---

## Phase F — Open3D ROI Processing

### What I did

I set up a Python 3.12 virtual environment because Open3D did not install properly with Python 3.13.

Using Open3D, I loaded the cropped intersection ROI:

`data/processed/roi_road_section.ply`

I then performed a small point cloud processing workflow:

- loaded the ROI point cloud
- inspected the original XYZ ranges
- downsampled the point cloud using voxel downsampling
- estimated normals
- fit a plane to the downsampled point cloud
- saved the processed point cloud as `data/processed/roi_downsampled_open3d.ply`
- saved the summary output as `outputs/open3d_summary.txt`

### Results

The original ROI contained:

- 818,107 points

After voxel downsampling with voxel size `0.1`, the point cloud contained:

- 199,262 points

The plane fitting result was:

- plane inliers: 103,402 / 199,262
- approximate plane angle from horizontal: 0.211 degrees

### Why this matters

This phase connected the CloudCompare inspection workflow to scripted point cloud processing.

CloudCompare was useful for visual inspection, label viewing, class isolation, ROI cropping, and cross-section/profile inspection.

Open3D was useful for automated point cloud processing, including downsampling, normal estimation, plane fitting, and saving a processed point cloud.

### Interview takeaway

I can explain that I used Open3D to process the cropped ROI programmatically. I downsampled the point cloud, estimated normals, and fit a plane to approximate the main road/ground surface. This helped me understand how visual LiDAR inspection can connect to automated geometry extraction workflows.

## Conclusion

I built a small LiDAR prep lab using a real urban point cloud dataset. I used CloudCompare to inspect semantic labels, isolate classes like ground and road markings, crop an intersection ROI, and create a cross-section profile. Then I used Python to analyze the cropped ROI, including label counts, elevation statistics, and a rough slope estimate. Finally, I used Open3D to downsample the ROI, estimate normals, and fit a plane to approximate the main road surface. The goal was to understand the workflow from visual annotation/QC to basic geometric feature extraction.