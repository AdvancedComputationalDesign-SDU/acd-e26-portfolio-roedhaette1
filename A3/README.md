
## Run Instructions

The project is created in Rhino 8 using Grasshopper and two Python 3 Script components.

The first component, Surface Generation, creates the reference surface. It takes four inputs: width, depth, uv_spacing and height_scale. NumPy is used to generate a heightmap, which lifts a regular XY point grid along the Z-axis. The lifted points are then used by rs.AddSrfPtGrid to create an interpolated NURBS surface.

The second component, Adaptive Panelization, receives the reference surface from the first component. It takes u_count, v_count, pass_limit and fit_tolerance as additional inputs. It creates an initial regular quad layout and measures how closely each panel follows the reference surface.

To reproduce the results:

Open adaptive_panelization.gh in Rhino 8.

Check that both Python 3 Script components have the correct code.

Connect the outputs of Surface Generation (surface and lifted_points) to the corresponding outputs and inputs.

Connect the reference surface to the Adaptive Panelization component.

Set the desired starting grid using u_count and v_count.

Set fit_tolerance to 0.10 model units.

Change pass_limit to reproduce the different refinement checkpoints.

Use the Gradient and Custom Preview components to visualise the panel errors.

Two starting grids are tested: a 1 × 1 grid and a denser 3 × 2 grid. The checkpoints used for comparison are 0, 2, 4, 8 and 16 passes, unless the algorithm stops earlier because all panels meet the tolerance.

The Python component preview should be disabled when using Custom Preview so that the error colours remain visible.

## Algorithm

1. Heightmap generation

The first script uses NumPy to generate a heightmap based on normalised U and V coordinates.

The heightmap() function combines a sinusoidal wave with four Gaussian bumps. These create an uneven surface with a raised back-right corner, a lowered front-left corner and smaller height variations elsewhere.

The height is calculated using:

A sinusoidal wave along the U direction.

A positive Gaussian bump at (1, 1).

A negative Gaussian bump at (0, 0).

A positive Gaussian bump at (1, 0).

A smaller positive Gaussian bump at (0, 1).

The resulting height values are multiplied by 6.0 and the height_scale input.

![surface](<images/surface.png>)
![surface 2 ](<images/surface 2.png>)

2. Lifted point grid

The source_grid() function converts the normalised coordinates into model coordinates.

The transformation is:

X = width × U

Y = depth × V

Z = heightmap(U, V)

The build_surface() function calculates the number of sample points using the requested UV spacing. It then generates a regular grid using np.meshgrid and np.linspace.

The resulting points are converted into XYZ coordinates and passed to rs.AddSrfPtGrid, which creates the reference NURBS surface.

The lifted_points output makes it possible to inspect the point grid in Rhino.

3. Panel generation

The second script samples the reference surface at regular UV intervals.

The surface_point() function converts normalised UV coordinates into Rhino surface parameters and evaluates the surface at those coordinates.

The grid_points() function creates a two-dimensional collection of evaluated surface points.

The build_layout() function loops through the U and V intervals and collects four corner points for each panel. The points are ordered cyclically before being passed to rs.AddSrfPt.

Each panel is stored together with its U index, V index, surface ID, area and fit gap.

4. Panel fit measurement

The panel_gap() function measures how far each panel deviates from the reference surface.

First, rs.SurfaceAreaCentroid() calculates the area centroid of the panel. Then, rs.SurfaceClosestPoint() finds the closest position on the reference surface.

Finally, rs.EvaluateSurface() evaluates the reference surface at that position, and rs.Distance() measures the distance between the centroid and the reference surface.

This distance is used as the panel's fit error in model units.

5. Strip scoring

The scoring rule is based on area multiplied by excess gap.

For each panel:

Score = Area × max(0, Gap − Fit tolerance)

The panel contributions are added together to calculate the score of each complete U or V strip.

This means that panels with larger areas and larger deviations above the tolerance have a greater influence on the selection.

Panels that are already within tolerance contribute zero.

The score_strip() function performs this calculation.

The insert_division() function compares all U and V strips and selects the strip with the highest score.

If two scores are approximately equal, the wider UV interval is selected. This tie-breaking rule favours dividing the larger interval first.

The midpoint of the winning interval is inserted into the UV list. This adds one complete grid line across the surface.

6. Adaptive subdivision

The insert_division() function is repeated until all panels meet the fit tolerance or the maximum number of passes is reached.

After each successful subdivision, the previous panel surfaces are deleted and the layout is rebuilt on the original reference surface.

The new panels are measured again, and the next strip is selected using the same scoring rule.

The shared_geometry() function creates the shared vertices and edges of the final panel grid.

## Settings
Setting - Value

Height field - Sinusoidal wave with four Gaussian bumps

Height field amplitude - 6.0 × height_scale

XY footprint - width × depth model units

Source point spacing - 1

Source U sample count - 61

Source V sample count - 41

Starting grid 1 - 1 × 1

Starting grid 2 - 3 × 2

Fit tolerance - 0.10 model units

Pass checkpoints - 0, 2, 4, 8 and 16

Grasshopper gradient bounds - 0 to 1

Strip ranking - Area × excess gap

Tie-break - Wider UV interval wins

The same reference surface, height scale, scoring method and fit tolerance are used for both starting grids.

The Gradient bounds are kept fixed to ensure that the colour differences represent actual differences in panel error rather than changes in the colour scale.

## Comparison

Starting grid 1: 1 × 1

The first test begins with a single quad covering the entire reference surface.

This provides a simple starting point for observing how the algorithm identifies areas with poor fit. Since the entire surface is represented by one panel, the initial panel may have a relatively large deviation from the reference surface.

The algorithm then inserts one complete U or V grid line per pass, depending on which direction produces the highest strip score.

Pass limit - Passes completed - Quad count - Panels over tolerance - Largest sampled gap
0            0                  1            1                       2.05            
2            2                  4            4                       2.28
4            4                  9            8                       2.12
8            8                  24           19                      1.03
16           16                 81           56                      0.5

Visual observations:
![1 x 1, pass 0](<images/1 x 1, pass 0.png>)
![1 x 1, pass 2](<images/1 x 1, pass 2.png>)
![1 x 1, pass 4](<images/1 x 1, pass 4.png>)
![1 x 1, pass 8](<images/1 x 1, pass 8.png>)
![1 x 1, pass 16](<images/1 x 1, pass 16.png>)

The initial grid has only one panel, so the first subdivision decision is based on the total fit error of that panel. As new lines are inserted, the surface is divided into smaller regions.

The middle of the surface imporve the best where every panel comes under the tolerance, and the cornes the worst where the panels over tolerance are

Starting grid 2: 3 × 2

The second test begins with six quad panels.

Compared with the 1 × 1 grid, the initial layout already provides a better approximation of the reference surface because the surface is divided into smaller regions.

The algorithm calculates the score of each U and V strip and selects the strip with the greatest total area-weighted excess gap.

Pass limit - Passes completed - Quad count - Panels over tolerance - Largest sampled gap
0            0                  6            6                       1.17            
2            2                  12           12                      1.10
4            4                  20           19                      1.10
8            8                  42           36                      0.82
16           16                 108          38                      0.40

Visual observations:

![3 x 2, pass 0](<images/3 x 2, pass 0.png>)
![3 x 2, pass 2](<images/3 x 2, pass 2.png>)
![3 x 2, pass 4](<images/3 x 2, pass 4.png>)
![3 x 2, pass 8](<images/3 x 2, pass 8.png>)
![3 x 2, pass 16](<images/3 x 2, pass 16.png>)
The denser starting grid distributes the initial surface deviation across more panels. This allows the scoring algorithm to identify which strips contribute most to the overall error.

It follows the same idea as the 1 x 1 where the middle become good, and the corners are still lacking

Comparison and discussion

The two starting grids demonstrate how the initial panel distribution affects adaptive refinement.

The 1 × 1 layout begins with one large panel, meaning that the first subdivision decisions are made from a single overall fit measurement. The 3 × 2 layout begins with six panels, allowing the algorithm to distinguish between different areas of the surface immediately.

The scoring rule favours strips containing panels with large areas and significant deviations above the fit tolerance. This means that refinement is directed towards areas where subdivision is expected to have the greatest effect.

Each inserted grid line divides the existing panels in one direction, increasing the number of quads while preserving the previous UV coordinates.

The comparison shows the relationship between panel count and fit accuracy. More panels generally allow the layout to follow the reference surface more closely, although the improvement depends on where the subdivision lines are inserted.

Final comparison:
The 3×2 starting grid produced the best fit at the 16-pass checkpoint, with a final panel count of 108 and a largest remaining gap of 0.40. In comparison, the 1×1 starting grid produced 81 panels and a largest remaining gap of 0.50. The 3×2 grid also had fewer panels over tolerance (38 compared with 56).

I would keep the 3×2 starting grid at the 16-pass checkpoint because it provides the best fit accuracy and reduces the number of panels over tolerance. Although it requires more panels (108 instead of 81), the improvement in surface fit makes this a worthwhile trade-off.

## Development Record

**Prediction**
Before running the algorithm, I expected the initial layout to fit poorly around the areas where the heightmap changes most rapidly.

In particular, I expected the raised back-right corner and the lowered front-left corner to create larger deviations because a single planar quad cannot follow the curvature of the reference surface very closely.

I also expected the denser 3 × 2 starting grid to provide a better initial approximation because it divides the surface into smaller regions.

- **Revision**
The subdivision process uses an area-weighted excess-gap score rather than simply selecting the panel with the largest gap.

This was chosen because it considers both the size of the panel and how far it deviates from the tolerance.

The tie-breaking rule also favours wider UV intervals when scores are approximately equal. This gives the algorithm a consistent way to select between similar strip scores.

[ADD ANY OTHER ACTUAL CODE OR PARAMETER CHANGES YOU MADE AND EXPLAIN THEIR EFFECT.]

- **Checks**. 
The following checks are used to verify the geometry and algorithm.

Height-to-Z sample

For a known UV coordinate, the heightmap should return the corresponding Z coordinate.

For example, at the centre of the surface:

U = 0.5

V = 0.5

Z = [INSERT VALUE CALCULATED OR PRINTED BY PYTHON]

The expected result should match the value generated by the heightmap() function.

Coarse quad count

For a starting grid of 3 × 2:

U divisions: 3

V divisions: 2

Total panels: 3 × 2 = 6

The script should therefore create six quad surfaces at pass 0.

The strip-selection process was checked by examining the panel gaps and areas used in the score calculation.

During one adaptive refinement step, the algorithm selected the V direction, strip index 1, with a winning score of 646.247536. It inserted a new division at UV midpoint 0.750000.

The new UV list should remain sorted, preserve the original endpoints and contain exactly one additional coordinate.

After inserting a new grid line, the previous panel surfaces are deleted and the layout is rebuilt.

The panel count and fit gaps are then recalculated to check whether the refinement improved the fit.

The initial 3 × 2 grid contained 6 panels. After one adaptive refinement pass, the panel count increased to 12. After refinement, all 12 panels were still over the fit tolerance, and the largest sampled gap was 1.1655.

**Conclusion**
This assignment demonstrates how an adaptive panelisation process can use measured geometric error to decide where additional subdivisions are needed.

The heightmap creates a non-planar reference surface, while the initial regular grid provides the starting panel layout.

The area-weighted excess-gap score makes it possible to identify which complete U or V strip should be subdivided next.

The comparison between the 1 × 1 and 3 × 2 starting grids helps demonstrate how the initial subdivision affects the refinement process.

I learned that adaptive panelisation is not only about increasing the number of panels. The position and direction of each new grid line are also important because they determine how effectively the panels approximate the reference surface.

My preferred final layout is the 1×1 starting grid at the 16-pass checkpoint, because it provides a largest remaining gap of 0.50, which is close to the 3×2 grid's result of 0.40, while using only 81 panels instead of 108. This offers a good balance between fit accuracy and panel count.
![1 x 1, pass 16](<images/1 x 1, pass 16.png>)


## AI Assistance Record

Tools and Scope

Tool: ChatGPT

Model: GPT-6

Interface: ChatGPT web interface

Approximate date: 27 December 2026

Mode: Conversational assistance

Purpose: Code explanation, algorithm feedback, report organisation and documentation.

Affected parts: Python script explanations, algorithm description, pseudo-code and README preparation.

The original Python scripts and assignment brief were provided as context. ChatGPT was used to help explain the existing functions, connect the code to the assignment requirements and prepare a structured written report.

Selected Interactions

Interaction 1: Code and algorithm explanation

Request:

I provided the two Python scripts and the assignment brief and asked ChatGPT to help complete the assignment documentation.

Contribution:

ChatGPT explained the heightmap generation, lifted point grid, NURBS surface creation, panel fit measurement and adaptive subdivision process.

A relevant example was the explanation of the strip scoring method:

Area × max(0, Gap − fit_tolerance)

Decision:

I used this explanation to describe how the algorithm prioritises strips with larger areas and greater deviations above the tolerance.

Interaction 2: README preparation

Request:

I provided the README template and asked ChatGPT to fill out its sections.

Contribution:

ChatGPT prepared the Run Instructions, Algorithm, Settings, Comparison, Development Record and AI Assistance Record sections.

Decision:

I used the generated structure as a starting point for my documentation. Experimental measurements, screenshots and final conclusions must be checked and completed using my own Rhino and Grasshopper results.

Check and Learning

The expected result was that the written explanation would match the functions and workflow implemented in the Python scripts.

I checked the explanations against the supplied code and assignment brief, including the heightmap function, surface generation, centroid gap calculation, strip scoring and midpoint insertion.

I learned how the area-weighted error score connects panel geometry to the adaptive subdivision decision.

The actual geometric results and strip-selection decisions still need to be verified in Rhino before submission. The AI-generated report has not independently tested the Grasshopper definition.


Tools and Scope

Tool: Claude (Anthropic)

Model: Claude Sonnet 5.5

Interface: Claude web/mobile chat interface (claude.ai)

Approximate date: 27 December 2026

Mode: Conversational assistance, with Claude writing and editing code in the chat

Purpose: Explaining the assignment, completing the Python functions, debugging a Grasshopper input problem, changing the height function, and preparing this record.

Affected parts: surface_generation.py (build_surface, heightmap), adaptive_panelization.py (build_layout, score_strip, insert_division), and the README documentation.

The assignment brief and the two starter scripts were provided as context. My own earlier sampling code (sample_surface, quad_indices, the heightmap and the AddSrfPtGrid call) was provided to Claude and merged into the starters.

Selected Interactions

Interaction 1: Building the surface and the quad layout

Request:

can you intergreate this code into the "build_surface"

can you also implement the code into the build layout?

Contribution:

Claude moved my surface code into build_surface and my sampling and quad code into build_layout. The main changes were:

Source point counts nu and nv are calculated from width, depth and uv_spacing.
meshgrid uses indexing="ij", so the first index follows U (X) and the second follows V (Y).
Sampling uses the values in grid["u"] and grid["v"] instead of even spacing, so it still works after uneven insertions.
Each panel is built with rs.AddSrfPt in cyclic corner order, and its area and centroid gap are measured with rs.SurfaceArea, rs.SurfaceAreaCentroid and rs.SurfaceClosestPoint.

Decision:

I kept my own heightmap, point-lifting and quad ideas and accepted the restructuring needed to fit the starter's function signatures. 

## References

- **Python for CAD Applications**:
  - Rhino.Python Guides
  - RhinoScriptSyntax Documentation

- **Grasshopper and GhPython**:
  - Grasshopper Primer

- **Mathematical Functions and Array Operations**:
  - NumPy Mathematical Functions
  - NumPy Array Indexing