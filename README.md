# Urban LiDAR Feature Inspection Lab

Small preparation project for building familiarity with LiDAR point cloud inspection, annotation/QC workflows, and basic geometric processing.

## Purpose

This project explores a real urban point cloud dataset using CloudCompare, Python, and Open3D. The goal was not to build a full automated detection pipeline, but to understand the workflow from visual inspection to basic quantitative analysis.

## Dataset

This lab uses sample tiles from the Toronto-3D urban point cloud dataset.

Original dataset: Toronto-3D urban point cloud dataset  
Source: [Toronto-3D GitHub Repository](https://github.com/WeikaiTan/Toronto-3D)

The raw `.ply` files are not included in this repository due to file size. To reproduce the workflow, download the Toronto-3D dataset from the original source and place the selected `.ply` tile in:

`data/raw/`

For this lab, I used tile `L004.ply` and cropped a smaller intersection region of interest in CloudCompare.

## Label Matrix

The point cloud includes a semantic label scalar field. The labels used are:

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

## Workflow

1. Loaded the point cloud in CloudCompare
2. Inspected the `Label` scalar field using high-contrast coloring
3. Isolated semantic classes such as ground, road markings, and cars
4. Cropped an intersection region of interest
5. Created a cross-section/profile view through the ROI
6. Used Python to compute label counts, elevation statistics, and a rough ground slope estimate
7. Used Open3D to downsample the ROI, estimate normals, and fit a plane to the main surface

## Key Results

The cropped ROI contained 818,107 points across roughly a 53.6 m by 58.2 m area.

Class distribution included:

- Ground: 72.10%
- Road markings: 7.79%
- Cars: 10.81%
- Natural objects: 3.13%
- Buildings: 1.68%
- Poles: 1.67%
- Utility lines: 0.72%

The rough ground slope estimate was approximately 0.46%.

Using Open3D, the ROI was downsampled from 818,107 points to 199,262 points. A plane fit on the downsampled point cloud produced an approximate plane angle of 0.211 degrees from horizontal.

## Tools

- CloudCompare
- Python
- NumPy
- pandas
- plyfile
- Open3D

## Notes

This was a small exploratory lab for interview preparation. It focused on visual point cloud inspection, annotation/QC thinking, ROI extraction, cross-section analysis, and basic geometry processing.