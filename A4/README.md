# Assignment 4: Parametric Structural Canopy Documentation

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Design Variations](#design-variations)
- [Challenges and Solutions](#challenges-and-solutions)
  - [Development Record](#development-record)
- [References and AI Acknowledgments](#references-and-ai-acknowledgments)
  - [AI Assistance Record](#ai-assistance-record)

## Pseudo-Code

Overview of the Grasshopper Definition

My project consists of three main Python 3 components in Rhino 8 Grasshopper. Together, they generate a parametric structural canopy consisting of a shaped roof surface, a recursive branching support structure and a subdivided panel system.

The three components are:

surface_generation.py – generates the reference roof surface using a NumPy heightmap.

branching_supports.py – generates the vertical branching supports using recursive growth and object-oriented programming.

adaptive_panelization.py – subdivides the reference surface into quadrilateral panels using an adaptive tessellation method.

The surface component provides the main geometry for the other two components. Both the supports and panels use the same reference surface, ensuring that the structural system and roof geometry relate to each other.

Grasshopper component connections
              ┌─────────────────────┐
                    │   Generate Surface  │
                    │                     │
                    │ NumPy Heightmap     │
                    │ NURBS Reference     │
                    └──────────┬──────────┘
                               │
                    Reference Surface
                         ┌─────┴─────┐
                         │           │
                         ▼           ▼
               ┌──────────────┐  ┌──────────────┐
               │ Generate     │  │ Generate     │
               │ Supports     │  │ Panels       │
               │              │  │              │
               │ Recursive    │  │ Adaptive     │
               │ Branching    │  │ Tessellation │
               └──────────────┘  └──────────────┘
The surface is therefore the central geometry connecting the definition. The supports use it as their attachment target, while the panel component uses it to generate and evaluate the roof subdivisions.

#### Generate Surface

File: surface_generation.py

Description:

This component generates the main canopy geometry. It uses NumPy to create a two-dimensional heightmap and converts the height values into Z coordinates. The resulting three-dimensional point grid is used to construct a NURBS reference surface in Rhino.

Inputs:

width – total width of the canopy.

depth – total depth of the canopy.

uv_spacing – approximate spacing between sampled grid points.

height_scale – controls the vertical height of the canopy.

base_height – determines the starting elevation of the canopy.

Outputs:

surface – generated NURBS reference surface.

lifted_points – three-dimensional points used to construct and inspect the surface.

Assumptions:

Width, depth and UV spacing must be positive.

The canopy begins at base_height.

The heightmap is normalized between 0 and 1.

The canopy has a symmetrical dome-like shape.

The surface is constructed using an interpolated point grid.

Pseudo-code:

Import NumPy and RhinoScriptSyntax.

Define a heightmap function.

For each normalized U and V coordinate, calculate the height using:

sin(π × U) × sin(π × V)

Check that width, depth and UV spacing are positive.

Calculate the number of sample points in the U and V directions based on the footprint dimensions and UV spacing.

Generate evenly spaced normalized U and V coordinates between 0 and 1.

Combine the coordinates into a two-dimensional grid using NumPy meshgrid.

Evaluate the heightmap at every grid coordinate.

Convert the normalized height values into actual elevations by multiplying them by height_scale and adding base_height.

Combine the X, Y and Z coordinates into three-dimensional points.

Convert the point grid into a Python list of XYZ coordinates.

Determine the surface degree, using a maximum degree of 3 in each direction.

Use RhinoScriptSyntax to generate an interpolated surface through the point grid.

Generate the lifted points for visual inspection.

Return the surface and lifted points to Grasshopper.

#### Generate Supports

File: branching_supports.py

Description:

This component generates the structural support system using recursive branching. The branching logic is adapted from my previous Assignment 2 fractal tree, but it has been modified so that the branches grow upwards and inwards towards the middle of the canopy.

The supports begin at four corner positions underneath the canopy and recursively divide into smaller branches. The branches stop when they reach the roof surface. Branches that fail to reach the roof, or whose descendants do not reach the roof, are removed.

This component uses object-oriented programming through a custom Branch class.

Inputs:

surface – reference NURBS canopy surface.

length – initial branch length.

max_depth – maximum branching depth.

seed – random seed controlling reproducibility.

roots – optional custom starting points.

twist – controls the three-dimensional rotation of the branching structure.

jitter – adds random variation to branch angles.

Outputs:

support_curves – successful branch segments.

branch_depths – depth of each successful branch.

contact_points – endpoints that intersect the roof.

contact_gaps – measured distances between the contact endpoints and the reference surface.

Assumptions:

The roof is the intended attachment target.

If no custom roots are provided, four roots are generated near the footprint corners.

The roots begin at Z = 0.

Branches grow upwards and are directed towards the horizontal centre of the canopy.

Branch length decreases with each branching generation.

A branch must either contact the roof itself or produce a descendant that contacts the roof.

Maximum depth is restricted to between 1 and 8.

The same random seed produces reproducible branching decisions.

Pseudo-code:

Import Python's random module and RhinoScriptSyntax.

Define first_hit() to find the first intersection between a branch line and the roof surface.

Delete the temporary intersection line after checking it.

Return the closest intersection point to the branch starting point, or None if no intersection exists.

Define under_roof() to check whether a point has the roof directly above it.

Define growth_rule() to calculate the direction and length of a new branch.

Rotate the parent heading around a side axis.

Calculate a vector pointing towards the middle of the canopy.

Blend the rotated heading with the inward vector using the inward bending parameter.

Reduce the branch length using the shrink factor.

Create the Branch class.

Branch class (OOP):

Each Branch instance stores:

Starting point.

Heading direction.

Branch length.

Branch depth.

Branch label.

Current growth decision.

Define side_axis() to calculate the three-dimensional rotation axis using a cross product and apply twist and jitter.

Define grow() to calculate the endpoint and determine whether the branch intersects the roof.

If the branch hits the roof, record the contact and stop growing that branch.

If the branch reaches maximum depth without contact, remove it.

If the endpoint is no longer underneath the roof, remove it.

Otherwise, calculate two new branch directions using the predefined turning angles.

Create two child Branch instances with smaller lengths and increased depth.

Recursively call grow() on both children.

If neither child produces a successful roof contact, remove the parent branch.

If at least one child reaches the roof, keep the parent branch as part of the structural system.

Repeat the process until all branches have either reached the roof or been removed.

Generate Rhino lines from the successful branch records.

Extract the endpoints of contacting branches.

Measure their distance to the reference surface.

Return the support curves, contact points and contact gap measurements.

#### Generate Panels

File: adaptive_panelization.py

Description:

This component generates a quadrilateral panel system across the reference canopy surface. It uses an adaptive subdivision method to determine where the panels need to become smaller.

Instead of using a completely uniform grid, the component measures the deviation between each panel and the original reference surface. If a panel exceeds the specified fit tolerance, its corresponding U or V strip can be subdivided.

The component uses a greedy refinement method that prioritizes the strip with the largest weighted deviation.

Inputs:

surface – reference NURBS canopy surface.

u_count – initial number of subdivisions in the U direction.

v_count – initial number of subdivisions in the V direction.

fit_tolerance – maximum accepted centroid deviation.

pass_limit – maximum number of adaptive subdivision passes.

Outputs:

panel_surfaces – generated quadrilateral panel surfaces.

panel_errors – measured deviation of each panel from the reference surface.

panel_vertices – shared grid vertices.

panel_edges – connecting lines between neighbouring vertices.

Assumptions:

The input surface is a valid Rhino surface.

The initial U and V subdivision counts are positive integers.

Fit tolerance is nonnegative.

Panels are generated from four points sampled on the reference surface.

The centroid deviation is used as an approximation of panel fit.

Each refinement pass divides one selected U or V interval at its midpoint.

Pseudo-code:

Import math and RhinoScriptSyntax.

Define surface_point() to evaluate the reference surface at normalized U and V coordinates.

Define panel_gap() to calculate the deviation between a panel's area centroid and the closest point on the reference surface.

Define grid_points() to generate the three-dimensional point grid from the normalized UV coordinates.

Define build_layout() to construct the initial quadrilateral panel layout.

For every grid cell, collect its four corner points.

Create a quadrilateral surface using these four points.

Calculate the panel area and centroid deviation.

Store the panel information in a list.

Define score_strip() to calculate the total error score of a strip.

The score is calculated using:

panel area × max(0, panel gap − fit tolerance)

Define insert_division() to identify which strip should be subdivided next.

Calculate the score of every U and V strip.

Select the strip with the highest score.

If two scores are approximately equal, select the wider strip.

Insert a new UV coordinate at the midpoint of the selected strip.

Delete the previous panel geometry.

Rebuild the panel layout using the updated UV grid.

Repeat the process until no strip exceeds the fit tolerance or the maximum number of passes is reached.

Extract the final panel surfaces and their error measurements.

Generate shared vertices and connecting edges from the final point grid.

Print the number of completed passes, total panels and panels exceeding tolerance.

Return the final panel geometry and measurements to Grasshopper.

## Technical Explanation

1. **Heightmap Generation**
   - 1. Heightmap Generation

The canopy surface is generated using a mathematical heightmap created with NumPy. The heightmap uses a combination of two sine functions:

[H(U,V)=\sin(\pi U)\sin(\pi V)]

Both U and V are normalized between 0 and 1.

The sine functions create a symmetrical dome-like shape. At the edges of the canopy, the heightmap evaluates to zero, while at the centre it reaches its maximum value of one.

The main parameters controlling the canopy are:

width: 25 controls the overall width.

depth: 15 controls the overall depth.

uv_spacing: 6x4 controls the approximate density of the sampled point grid.

height_scale: 2 controls the maximum vertical variation.

base_height: 7 controls the starting elevation.

The advantage of using a mathematical heightmap is that the surface can be modified by changing a few parameters rather than manually adjusting individual points.

2. **Point Grid Creation**
   - After defining the heightmap, I create a two-dimensional grid of sample coordinates using NumPy's meshgrid() function.

The number of points in each direction is calculated using:

[n_u=\left\lceil\frac{width}{uv_spacing}\right\rceil+1]

[n_v=\left\lceil\frac{depth}{uv_spacing}\right\rceil+1]

The linspace() function distributes the coordinates evenly between 0 and 1.

Using meshgrid() with indexing='ij' creates two coordinate arrays that represent the U and V directions.

These coordinates are then multiplied by the actual canopy width and depth to obtain their corresponding X and Y positions.

This produces a regular rectangular grid of points that follows the footprint of the canopy.

3. **Point Grid Manipulation**
   - The normalized heightmap values are converted into actual Z coordinates using:

[Z=base_height+height_scale\times H(U,V)]

This means that the heightmap controls the vertical variation while the base height determines where the entire canopy begins.

For example, at the centre of the canopy:

[U=0.5,\qquad V=0.5]

[H(0.5,0.5)=1]

Therefore:

[Z=base_height+height_scale]

At the corners, the heightmap evaluates to zero, meaning:

[Z=base_heigh]

Sample verification:

Location -  U - V - Expected Z

Corner - 0 - 0 - base_height

Centre - 0.5 - 0.5 - base_height + height_scale

For my final report, I will compare the expected centre elevation with the actual Z coordinate of the corresponding lifted point in Rhino.

Expected Z: 9

Observed Z: 8.99

Difference: 0.1


4. **Surface Construction**
   - Once the three-dimensional point grid has been generated, the coordinates are combined into XYZ points using NumPy's stack() function.

The grid is then flattened into a list of Python coordinate tuples.

The surface degree is determined using:

[degree=(\min(3,n_u-1),\min(3,n_v-1))]

This ensures that the surface does not request a degree higher than the number of available points can support.

Finally, rs.AddSrfPtGrid() creates the reference surface using the sampled points.

The resulting NURBS surface represents the main canopy geometry and is passed to the support and panel components.

5. **Tessellation**
   - The tessellation component uses the reference surface to generate quadrilateral panels.

Initially, the surface is divided into a regular grid based on u_count and v_count. The normalized UV coordinates are evaluated on the reference surface to obtain the panel corner points.

Each panel is created using four neighbouring points.

However, because the reference surface is curved, the generated panels can deviate from it. To control this, I measure the distance between each panel's area centroid and the closest point on the original surface.

This measurement is called the panel gap.

The adaptive subdivision method identifies the U or V strip with the largest weighted error. It then divides that strip at its midpoint and rebuilds the panel layout.

The process continues until the fit tolerance is achieved or the maximum number of subdivision passes has been completed.

The component outputs:

Panel surfaces, which represent the roof subdivisions.

Panel errors, which describe the measured deviations.

Shared vertices and edges, which describe the panel grid.

The adaptive method concentrates additional subdivisions in areas with larger measured deviations rather than increasing the subdivision count everywhere.

Important limitation: The gap is measured at the panel centroid, not across every point on the panel. Therefore, the tolerance controls the sampled centroid deviation rather than guaranteeing the maximum deviation over the entire panel.

6. **Support Structure Generation**
   -  The support structure uses recursive branching to create a three-dimensional system beneath the canopy.

The starting points are generated near the four corners of the canopy footprint, unless custom roots are provided.

Each starting point produces an initial vertical branch. The branching direction is then modified using a combination of rotation and an inward bending vector pointing towards the centre of the canopy.

The growth rule uses several parameters:

shrink = 0.8: reduces branch length at each generation.

turns = (-25.0, 30.0): defines the two branching angles.

inward_bend = 0.45: controls the attraction towards the canopy centre.

tip_reach = 1.5: extends the final branches to improve their chance of reaching the roof.

twist: controls three-dimensional rotation.

jitter: introduces random variation.

seed: makes the random variation reproducible.

The recursion stops when a branch intersects the roof, reaches the maximum depth without contact, or leaves the space underneath the roof.

A branch that does not make contact can still remain in the final structure if one of its descendants successfully reaches the roof.

This pruning rule ensures that unsuccessful branches are removed while retaining the structural paths that lead to successful roof attachments.

The function first_hit() checks the intersection between a branch and the reference surface. If an intersection is found, the branch stops at the first contact point.

The contact point is then compared with the reference surface to calculate the remaining distance.

The final output consists of the successful branch curves and their verified contact points.


## Design Variations

I will test how the branch depth change how the trees look

### Parameter Tables
Design - Height Scale - Grid divisions - Branch length - Branch angle - Depth - seed - Twist - Jitter 
A        2              [6 x 4]          55              -25/ 30        8       3      -5.021  2.221
B        2              [6 x 4]          55              -25/ 30        5       3      -5.021  2.221
C        2              [6 x 4]          55              -25/ 30        2       3      -5.021  2.221
The branching angles are fixed in the current code. The inward bend, shrink factor and tip reach are also fixed. The twist can be adjusted through optional inputs.

1. **Variation A — reference**
   - ![Design A top](<images/Design A top.png>)
   - ![Design A front](<images/Design A front.png>)
   - ![Design A Rigth](<images/Design A Rigth.png>)
2. **Variation B — comparison**
   - ![Design B top](<images/Design B top.png>)
   - ![Design B Front](<images/Design B Front.png>)
   - ![Design B Rigth](<images/Design B Rigth.png>)
3. **Variation C — comparison**
   - ![Design C top](<images/Design C top.png>)
   - ![Design C Front](<images/Design C Front.png>)
   - ![Design C Rigth](<images/Design C Rigth.png>)

Identify your complete canopy and include a close-up of a terminal branch. Name its target, measured endpoint gap and tolerance in model units. The same figures can also show your object example.

---

## Challenges and Solutions

2. Branches Missing the Roof

A challenge was making sure that the recursive branches actually reached the canopy surface.

If branches continued growing without checking their position, they could potentially extend above the roof or grow outside the intended space.

I addressed this by implementing the first_hit() and under_roof() functions.

The first function checks whether a branch intersects the surface, while the second checks whether the branch remains underneath the roof.

I also introduced a pruning rule. A branch is removed if it fails to reach the roof and does not produce a successful descendant.

This helps ensure that the final support structure contains only branches that contribute to a roof connection.

### Examples

Excessive panel distortion, an unexpected height, or a branch attachment that misses the canopy are possible topics. Choose a challenge you actually encountered. What did you observe, what did you change, and how did you check the result?

### Development Record

Every student completes this compact record; reuse your comparison and integration evidence.

- **Intention and prediction:** 
My intention was to combine the three components into one integrated parametric canopy system.

I expected the heightmap to generate a smooth dome-like roof, the recursive branching system to create supports underneath it, and the adaptive tessellation component to generate panels that follow the shape of the reference surface.

I also expected that changing individual parameters would produce different canopy configurations while keeping the underlying Grasshopper definition unchanged.

- **Meaningful revision:** 
One important development was adapting the fractal branching method from Assignment 2.

Originally, the branching system was designed to grow towards an attractor point. For this assignment, I adapted the growth rule so that the branches could grow towards the middle of the canopy while checking for intersections with the roof.

The main changes included:

Introducing the reference canopy surface as an input.

Adding first_hit() to detect roof intersections.

Adding under_roof() to check whether branches remain beneath the roof.

Introducing a pruning rule for unsuccessful branches.

Adding contact point and contact gap measurements.

This changed the branching system from a general fractal tree into a support structure that responds to the actual roof geometry.

- **Checks:** 
Surface check:

Expected: The heightmap should reach its maximum at the centre.

Observed: The highest point is at x 12.5 and y 7.5 so it is in the centre

Conclusion: The expected outcome is correct

Support check:

Expected: No branch go above the rof

Observed: some points go above the surface by a small amount

Conclusion: The part of the code that kills of braches that are higher then the surface needs work
![Point over surface](<images/Point over surface.png>)

Panel check:
Expected: The adaptive subdivision should reduce the number of panels exceeding the fit tolerance.

Observed: Of the 80 panels that design A have, 28 are over tolerance and the largest gap is 0.055

Conclusion: with a higher pass limit, every panal would be under the tolarence

- **Study conclusion:** 
The integration of the three components demonstrates how different computational methods can contribute to one architectural structure.

The heightmap determines the overall roof geometry, the recursive branching method creates the structural supports, and adaptive tessellation generates the panel system.

The controlled comparison helped me understand how changing a parameter affects the resulting geometry.

Based on my comparison, I selected max_depth because i wanted to see how they made the branches go into the center

Learning and Limitations

Through this assignment, I developed a better understanding of how parametric geometry can be generated by combining mathematical functions, recursive algorithms and object-oriented programming.

I learned that OOP can be useful when individual geometric elements need to store their own properties and make decisions that affect the final design.

I also developed a better understanding of recursion, particularly how a parent branch can depend on the success of its child branches.

The heightmap demonstrated how mathematical functions can be mapped into physical model coordinates, while the adaptive panel system showed how geometric measurements can control subdivision.

One limitation of my current implementation is that the panel fit is measured only at the centroid. Another limitation is that the supports attach directly to the reference surface rather than using individual panel edges or shared vertices as attachment targets.

Further development could include more advanced panel fitting measurements, variable support thickness and more controlled attachment positions.?


### AI Assistance Record

AI Assistance Record

Tools and Scope

I used ChatGPT by OpenAI (GPT-6) through the ChatGPT web interface in chat mode.

Approximate date: 28 December 2026.

The purpose was to assist with documenting and explaining my existing Grasshopper Python 3 scripts for Assignment 4.

The assistance concerned:

Explaining the mathematical principles behind the heightmap.

Describing the recursive branching method.

Explaining the Branch class and its decisions.

Describing the adaptive panel subdivision method.

Organising the technical documentation and pseudo-code.

Identifying information that needed to be checked in Rhino before completing the report.

The three existing Python components were supplied as the basis for the documentation. The report explanations were generated from those scripts.

Selected Interaction 1 – Technical Explanation and Pseudo-Code

Request:

I supplied my Generate Surface, Generate Panels and Generate Supports code, together with the assignment brief, and requested that the report be completed.

AI contribution:

ChatGPT explained the relationship between the three components and converted their implementation into structured pseudo-code.

It also explained the sine-based heightmap, normalized UV coordinates, surface construction, adaptive subdivision and recursive branch growth.

Decision:

I used the explanations to organise my report around the actual structure of my code. I retained my existing implementation and did not treat the generated explanations as proof that the geometry had been successfully tested.

Check and learning:

I need to compare the described behaviour with the actual Grasshopper output and verify the numerical values in Rhino.

This helped me understand how the three components exchange geometry and how the mathematical rules influence the final canopy.

Selected Interaction 2 – Object-Oriented Programming and Recursive Branching

Request:

I supplied the Generate Supports Python script containing the Branch class and requested documentation for the assignment.

AI contribution:

ChatGPT explained how the class stores the starting point, heading, length, depth, label and growth decision.

It also explained how the grow() method determines whether a branch should stop, create children or be removed.

Decision:

I retained the existing Branch class and used the explanation to document the role of OOP in the project.

Check and learning:

I will inspect an individual branch in the final Rhino model and trace its decision using its branch label and depth.

This helped me understand that the class represents an individual geometric element with its own state and that its decisions determine which parts of the support structure remain.

Selected Interaction 3 – Report Structure and Integration

Request:

I provided the Assignment 4 documentation template and requested a completed report based on my three scripts.

AI contribution:

ChatGPT organised the documentation into pseudo-code, technical explanation, design variations, challenges, development record and AI assistance record.

It also identified missing information that could not be established from the code alone, including actual parameter values, comparison images and measured geometric results.

Decision:

I used the suggested structure but need to insert my own Rhino screenshots, measured values and actual observations before submitting.

Check and learning:

I will compare the report with my Grasshopper definition to ensure that the described inputs, outputs and connections match the implemented components.

This helped me distinguish between what the code is designed to do and what I have actually verified in the final model.


### AI Assistance Record

Tools and Scope

I used Claude (Anthropic), Claude Sonnet 5.5 , through the claude.ai web chat interface in chat mode.

Approximate date: 27–28 December 2026.

The purpose was to write and revise the Python code for my three Grasshopper components in Assignment 4. I supplied the assignment brief, the three starter scripts and my A2 fractal tree (`fractal_generator.py`).

The assistance affected:

- `surface_generation.py`: dome heightmap, base height, clearance above the ground and a sample check of one lifted point.
- `adaptive_panelization.py`: my strip-refinement logic was kept; shared vertices and edges were added as outputs and replaced panels are deleted.
- `branching_supports.py`: the whole component, including the Branch class, the recursive growth rule, cutting of missed branches and the four corner roots.

Request:

I supplied my A2 fractal tree and asked: "Can you make the supports code based on this fractral tree, where all 4 supports grows into the middle, and where branches that dont hit the surface get cut, and where the branches cant go above the surface".

AI contribution:

Claude rewrote branching_supports.py using my tree's structure: growth_rule (my wind_bend became inward_bend), turns, shrink and a recursive generator. Each Branch object stores its start, heading, length, depth, label and decision. Its grow() method stops the branch at its first roof hit, cuts it if it misses, or keeps it if a descendant makes contact. Roof hits are found with rs.CurveSurfaceIntersection.

Decision:

I kept my own tree's rules as the base and used the AI to extend them to 3D. 

Check and learning:

My expectation was that no support ends above the roof and that all four supports lean toward the middle. 

Selected Interaction 3 – Raising the roof and placing the roots

Request:

I asked: "can you raise the surface?", "can you make it so the surface doesnt hit the ground, and is in the air" and "can you make it so the roots in generate supports, start in the corners on the surface?". I also asked for wave_mix and wave_count to be removed, so the roof is a plain dome.

AI contribution:

Claude added a clearance input to the surface script that lifts the whole canopy so its lowest point is at least that height above Z = 0. It changed the supports script so that without a roots input one support starts at each corner of the footprint, moved slightly inward (corner_inset).

Check and learning:

I expected the lowest roof point to be at or above the clearance, and four supports to start at the corners. This helped me understand that the support length has to grow with the roof height.