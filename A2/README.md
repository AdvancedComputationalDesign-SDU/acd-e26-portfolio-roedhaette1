# Assignment 2: Fractal Generation Documentation

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Geometric Influences](#geometric-influences)
- [Parameters & Seeds](#parameters--seeds)
- [Appearance Mapping](#appearance-mapping)
- [Experiments](#experiments)
- [Challenges and Solutions](#challenges-and-solutions)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

---

## Pseudo-Code

### Algorithm Specification

**Intention**

The intention of my program is to generate a fractal tree that bends due to strong wind

My first version used two child branches at every generation, random changes to the branch angles, and a constant wind bend. In my second version, I added an attraction point and two geometric influences. Influence A checks whether a new branch intersects an existing branch. Influence B checks whether a new branch stays inside a defined boundary.

**Inputs and representation**

The main inputs are:

- `start_point`: the starting position of a branch, represented by an `(x, y)` coordinate.
- `angle`: the direction of the branch, measured in degrees.
- `length`: the length of the branch.
- `depth`: the current recursion generation, starting at 0 and increasing by 1 for each child.
- `params`: a dictionary containing the design parameters.
- `scene`: a dictionary containing geometric objects that influence growth.
- `rng`: a seeded random-number generator.
- `placed`: a shared list of branches that have already been accepted.

Shapely represents branches as `LineString` objects, the attraction target as a `Point`, and the growth boundary as a polygon created with `box()`.

### Function contracts

| Function | Inputs | Expected return |
|---|---|---|
| `generate_fractal` | Position, heading, length, depth, settings, scene, shared random generator and shared accepted-branch list | A list of branch records; `[]` if no branch is produced |
| `growth_rule` | Current branch state, settings and scene | A new `(angle, length)` pair |
| `accept_segment` | Candidate line, starting point, accepted branches, depth, settings and scene | `True` if accepted, otherwise `False` |
| `build_design` | Settings and scene | A fresh seeded run of the generator |
| `draw_result` | Matplotlib axes, records, scene and settings | Draws the returned branch geometry |

### Pseudo-code for the generating logic

**1. `build_design(params, scene)`**

1. Check that `max_depth` is an integer between 0 and 10.
2. Check that the starting angle and length are finite numbers.
3. Check that `start_point` contains exactly two finite coordinates.
4. Check that the initial length is positive.
5. Create a new random-number generator using `params["seed"]`.
6. Call `generate_fractal()` with the initial position, angle, length and depth 0.
7. Return the generated branch records.

**2. `generate_fractal(start_point, angle, length, depth, params, scene, rng, placed)`**

1. Create an empty list for the records produced by this recursive call.
2. If `placed` has not been created yet, create an empty shared list.
3. If the current depth is greater than or equal to `max_depth`, return the empty records list.
4. Calculate the endpoint from the starting point, angle and length.
5. Create a candidate `LineString` from the start point to the endpoint.
6. Call `accept_segment()` to test the candidate against the active geometric influences.
7. If the candidate is rejected, return the empty records list. Do not create children from it.
8. If it is accepted, add the candidate to the shared `placed` list.
9. Add a record containing the candidate geometry, depth, angle and length to the records list.
10. For each turning value in `params["turns"]`:
    - Generate a random angle change between -15 and 15 degrees.
    - Add the turn and random change to the current angle.
    - Pass the proposed angle and current length to `growth_rule()`.
    - Call `generate_fractal()` again from the current endpoint, with the returned angle and length and with depth increased by 1.
    - Extend the current records list with the records returned by that child call.
11. Return the records list after both child calls have been processed.

One recursive call attempts to create one branch and, if that branch is accepted and has not reached the depth limit, two child branches. The child calls share the same `placed` list so that each new candidate can be checked against branches accepted earlier in the run.

**3. `growth_rule(start_point, angle, length, depth, params, scene)`**

1. Get the attraction target from `scene`.
2. Start with the proposed angle.
3. If a target exists, calculate the direction from the branch starting point to the target.
4. Calculate the shortest angular difference between the proposed angle and the target direction.
5. Adjust the proposed angle by the attraction strength.
6. Multiply the current length by the shrink value.
7. Return the adjusted angle and shorter length.

**4. `accept_segment(candidate, start_point, placed, depth, params, scene)`**

1. If Influence A is active, compare the candidate with every previously accepted branch.
2. Calculate the intersection between the candidate and each existing branch.
3. If an intersection exists and is farther than the small tolerance from the candidate's starting point, reject the candidate.
4. If Influence B is active, check whether the complete candidate line is within the scene boundary.
5. If the candidate is not within the boundary, reject it.
6. If neither active influence rejects the candidate, return `True`.

**5. `draw_result(ax, records, scene, params)`**

1. Create a colour gradient from the trunk colour to the tip colour.
2. Sort the records by recursion depth so thicker, lower-depth branches are drawn first.
3. Calculate a normalised depth value for each branch.
4. Use the depth value to select the branch colour and line width.
5. Draw each branch with rounded line ends.
6. Draw the attraction target.
7. Set equal axis proportions and hide the axes.

### Stopping conditions and progress

The recursion stops when the current depth reaches `max_depth`, or when a proposed branch is rejected by an active geometric influence. A rejected branch does not produce child branches.

For every accepted child branch, the depth increases by one and the length is multiplied by the shrink value. The records returned by each child call are added to the parent call's records using `records.extend()`.

---

## Technical Explanation

My program uses recursion to generate a fractal tree. Recursion means that a function calls itself to repeat a process. In my program, the recursive function is `generate_fractal()`.

The first branch starts at `(0, 0)`, has an angle of 90 degrees and a length of 70. This creates the starting trunk. The program then attempts to create two smaller branches using the turning values in `params["turns"]`, which are -15 and 20 degrees.

I add a random angle change using `rng.uniform(-15, 15)`. This makes the branch directions vary and prevents every part of the tree from being perfectly symmetrical. The random generator is created from a seed, so a run with the same seed and the same execution path can be repeated.

The branch length becomes shorter at every generation:

\[
L_{n+1}=L_n \times s
\]

where \(L_n\) is the current length and \(s\) is the shrink value. In my settings, \(s=0.8\), so each child branch is 80% of its parent's length.

The depth starts at 0 and increases by 1 for every child generation. The function stops creating branches when `depth >= params["max_depth"]`. This gives the recursion a clear stopping condition.

My first version used a constant wind bend. The growth rule added the same wind-bend value to each proposed branch angle. In my second version, I replaced that rule with attraction towards a target point. The attraction calculation uses `math.atan2()` to find the direction from the branch's starting point to the target. It then calculates the shortest angular difference and adjusts the branch angle according to the attraction strength.

I use Shapely to represent and test the geometry. The `endpoint()` function rotates a point by the branch angle and translates it to the branch's starting position. A `LineString` is then created between the start and end coordinates. The geometric influences test this candidate line before it is stored or allowed to produce children.

The combination of recursion, geometric calculations and controlled randomness creates a branching structure whose growth can be affected by its surrounding geometry.

---

## Geometric Influences

My second version includes two optional geometric influences. They are controlled separately using Boolean values in the `params` dictionary.

### Influence A: Branch intersection avoidance

**Purpose**

Influence A prevents a new branch from crossing an already accepted branch, except at the new branch's starting point. I wanted to reduce unwanted intersections between different parts of the tree.

**Query and input**

The program uses Shapely's `.intersection()` method. It compares the candidate `LineString` with each line in the shared `placed` list.

**Output and rule**

The intersection query returns the geometry where the two lines meet. If the intersection is not empty and its distance from the candidate's starting point is greater than `1e-6`, the candidate is rejected.

The check is controlled by `params["influence_a_on"]`. If it is `False`, the intersection test is skipped.

**Expected check**

If a candidate crosses an existing branch away from its starting point while Influence A is on, `accept_segment()` should return `False`, and that candidate should not produce child branches.

### Influence B: Boundary restriction

**Purpose**

Influence B keeps accepted branches inside a defined area. I wanted to investigate how limiting the available growing space changes the tree.

**Query and input**

The program uses Shapely's `.within()` method. It checks whether the complete candidate `LineString` is within the boundary polygon stored in `scene["boundary"]`.

**Output and rule**

`.within()` returns a Boolean value. If the candidate is not within the boundary, it is rejected.

The check is controlled by `params["influence_b_on"]`. If it is `False`, the boundary test is skipped.

**Expected check**

If a candidate extends outside the boundary while Influence B is on, the `.within()` test should return `False`, and the candidate should be rejected.

### Attraction point

The second version also contains an attraction point. It is defined in the scene as `Point(-100, 50)`.

The `attraction_heading()` function calculates the bearing from a branch's starting point to the target using `math.atan2()`. It then calculates the shortest angular turn towards the target. The `growth_rule()` function applies a fraction of that turn using the `attraction` parameter.

With an attraction strength of 0.1, the proposed direction moves 10% of the angular difference towards the target. Attraction changes the growth direction; it does not accept or reject a candidate branch.

In the current code, attraction is active in all four A/B comparison cases because there is no separate attraction on/off switch.

### Different roles and combined effect

Influence A checks the relationship between a candidate branch and previously accepted branches. Influence B checks the relationship between a candidate branch and the boundary of the scene. They therefore perform different checks.

When both are active, a candidate must pass both checks to be accepted. If either influence rejects it, that branch stops and no children are generated from it.

The depth convention follows the starter: the initial branch has depth 0, and depth increases by 1 for every generation.

---

## Parameters & Seeds

The parameters are stored in the `params` dictionary. This makes it possible to change the design without rewriting the recursive functions.

### Main parameters

| Parameter | Value in the second version | Purpose |
|---|---:|---|
| `start_point` | `(0.0, 0.0)` | Starting coordinate |
| `angle` | `90` | Initial direction in degrees |
| `length` | `70.0` | Initial branch length |
| `max_depth` | `10` | Maximum recursion depth |
| `seed` | `67` | Controls the random-number sequence |
| `turns` | `(-15, 20)` | The two child turning angles |
| `shrink` | `0.8` | Child length as a fraction of parent length |
| `attraction` | `0.1` | Strength of attraction towards the target |
| `trunk_color` | `#5a1a14` | Colour at the trunk |
| `tip_color` | `#e0392e` | Colour towards the tips |
| `trunk_width` | `5.0` | Base line width |
| `background` | `#6b9a47` | Figure background colour |
| `influence_a_on` | `False` initially | Enables intersection avoidance |
| `influence_b_on` | `False` initially | Enables boundary restriction |

The scene contains the attraction target `Point(-100, 50)` and the boundary `box(-200, -10, 150, 250)`.

### Four comparison configurations

Use the same settings for each figure and change only the two influence switches.

| Figure | Initial angle | Depth | Initial length | Scale | Influence A | Influence B | Seed |
|---|---:|---:|---:|---:|---|---|---:|
| Baseline | 90° | 10 | 70 | 0.8 | Off | Off | 67 |
| A only | 90° | 10 | 70 | 0.8 | On | Off | 67 |
| B only | 90° | 10 | 70 | 0.8 | Off | On | 67 |
| A + B | 90° | 10 | 70 | 0.8 | On | On | 67 |

The attraction strength remains at 0.1 in all four cases. Therefore, these experiments compare the effects of A and B while keeping the attraction rule as a shared part of the growth system.

### Random seeds

The program creates the random generator with:

```python
rng = random.Random(params["seed"])
```

A seed makes the random-number sequence repeatable. If the same seed and the same sequence of random calls are used, the same random angle changes are produced.

There is an important detail when comparing the four cases: rejected branches do not create children, so they also do not make the random calls that those children would otherwise have made. As a result, later branches can receive different random values in different influence configurations, even though the seed is the same. The seed makes each individual run reproducible, but it does not guarantee that corresponding branches in different configurations receive identical random changes.

---

## Appearance Mapping

I use colour and line width to show the recursion depth of each branch.

### Colour

The program creates a colour gradient between the trunk colour `#5a1a14` and the tip colour `#e0392e` using `LinearSegmentedColormap.from_list()`.

The normalised depth is calculated as:

\[
t=\frac{\text{depth}}{\max(\text{max depth}-1,1)}
\]

At depth 0, the branch uses the trunk end of the colour gradient. As depth increases, the colour moves towards the tip colour. This makes the generations easier to distinguish visually.

### Line width

The line width is based on the normalised depth:

\[
W=\max(0.5,\ W_0(1-t)^2)
\]

where \(W_0\) is the initial trunk width and \(t\) is the normalised depth. The squared term makes the branches become thinner towards the tips. The minimum width of 0.5 prevents the lines from becoming too thin to see.

### Background and drawing order

The background is set to `#6b9a47`. I chose a green background to contrast with the brown and red branches.

The drawing function sorts branches by depth and draws lower-depth branches first. This means the thicker trunk and larger branches are drawn before the thinner branches, helping the smaller branches remain visible on top.

---

## Experiments

I compare four outputs: the baseline, A only, B only, and A + B. I keep the starting position, angle, length, depth, turns, shrink value, attraction strength and seed the same. Only the two influence switches change.

**Before exporting the figures:** use the same axis limits for all four images so that their scale and framing can be compared fairly. The current drawing code does not set common `xlim` and `ylim` values, so these should be added consistently to each experiment.

### Experiment 1: Baseline — both influences off

**Settings:** Influence A off; Influence B off; seed 67.

**Prediction:** With both optional checks disabled, branches are not rejected because of intersections or the boundary. The attraction rule remains active, so branch directions are still adjusted towards the target.

![Baseline fractal tree](images/baseline.png)

*Figure 1. Baseline fractal tree with Influence A and Influence B switched off.*

**Observation:** The tree grows freely and trys to reach the atractor point

### Experiment 2: Influence A only

**Settings:** Influence A on; Influence B off; seed 67.

**Prediction:** Candidates that intersect previously accepted branches away from their starting point should be rejected. This is expected to reduce some crossings and may reduce the total number of accepted branches.

![Fractal tree with Influence A](images/influence_a.png)

*Figure 2. Fractal tree with intersection avoidance enabled.*

**Observation:** The branches are now limited and few because they stop when they grow into eachother

### Experiment 3: Influence B only

**Settings:** Influence A off; Influence B on; seed 67.

**Prediction:** Candidates that are not completely within the boundary should be rejected. The tree should therefore remain inside the defined boundary, and some branches may stop earlier than in the baseline.

![Fractal tree with Influence B](images/influence_b.png)

*Figure 3. Fractal tree with the boundary restriction enabled.*

**Observation:** Most of the branches are free as they dont hit the boundry box, but the top branches get cut off

### Experiment 4: Both influences active

**Settings:** Influence A on; Influence B on; seed 67.

**Prediction:** A candidate must avoid prohibited intersections and remain within the boundary. This gives the growth process both an internal restriction and an environmental restriction.

![Fractal tree with both influences](images/influence_a_and_b.png)

*Figure 4. Fractal tree with intersection avoidance and boundary restriction enabled.*

**Observation:** All most no viasble branches as they either hit eachother or the bounding box

### Comparison and parameter sensitivity

The four cases are designed to show the separate and combined effects of the two influences. Influence A checks branch-to-branch intersections. Influence B checks whether a candidate remains inside the boundary. When both are active, either check can stop a branch from growing further.

Other parameters also affect the fractal:

- Increasing `max_depth` allows more generations to be produced.
- Decreasing `shrink` makes branch lengths decrease more quickly.
- Increasing `attraction` makes new branch directions turn more strongly towards the target.
- Changing `turns` changes the angles between parent and child branches.
- Changing the seed changes the random angle variations.

**Repeatability check:** Run the same configuration twice with the same seed and compare the results. The expected result is the same geometry and branch records, provided the code and settings are unchanged. Record the outcome of this check here: [add your observed result].

---

## Challenges and Solutions

### Challenge 1: Creating the recursive structure

I needed to understand how a function could call itself to generate more branches.

**Solution:** I used `generate_fractal()` to create a branch and then call itself for two child branches. I increased the depth by one for each child call.

### Challenge 2: Controlling the number of branches

Without a stopping condition, the recursive function could continue creating branches.

**Solution:** I used `max_depth` to limit the number of generations. The function returns an empty list when the current depth reaches the maximum.

### Challenge 3: Adding randomness while keeping the design recognisable

I wanted the tree to look less symmetrical, but uncontrolled random changes could make the structure difficult to compare.

**Solution:** I used a limited random angle change between -15 and 15 degrees and created the random generator from a fixed seed.

### Challenge 4: Checking intersections

I needed a way to compare each proposed branch with branches that had already been accepted.

**Solution:** I used Shapely's `.intersection()` method and stored accepted branches in a shared list called `placed`. Each candidate is checked against the lines in this list when Influence A is active.

### Challenge 5: Restricting the growing area

I wanted to limit the area in which branches could grow.

**Solution:** I created a boundary polygon with Shapely's `box()` function and used `.within()` to check whether the complete candidate line is inside it.

### Challenge 6: Steering branches towards a target

I wanted to make branch direction respond to a point in the scene.

**Solution:** I used `math.atan2()` to calculate the direction towards the target, then adjusted the proposed angle using the attraction strength.

### Challenge 7: Collecting branches created by recursion

Branches are created across many recursive calls, so I needed a way to collect them for drawing.

**Solution:** Each call returns a list of records. The parent call combines the child lists using `records.extend()`. The shared `placed` list separately stores accepted geometry for intersection checking.

---

## Development Record

### Intention and prediction

I wanted to investigate how recursive branching changes when branches respond to geometric conditions in their environment.

My first version used two child branches, random angle changes, a shrink factor and a constant wind bend. I expected this to create a branching tree with some irregularity.

In the second version, I replaced the constant wind bend with attraction towards a target and added two optional geometric checks. I expected intersection avoidance to reduce branch crossings and the boundary restriction to keep growth within a chosen area.

### Meaningful revision

One important revision was changing the growth rule.

**Before — first version:**

```python
new_angle = angle + params["wind_bend"]
new_length = length * params["shrink"]
```

This added the same wind bend to each proposed branch direction.

**After — second version:**

```python
target = scene.get("target")
new_angle = angle

if target is not None:
    new_angle = attraction_heading(
        start_point, angle, target, params["attraction"])

new_length = length * params["shrink"]
```

This changed the direction rule so that a branch turns partly towards the target point. The shrink rule remained the same.

Another revision was adding `accept_segment()`. This separates the decision about whether a candidate branch is allowed from the code that generates it. I also added the shared `placed` list so that candidates can be compared with previously accepted branches.

### Checks

The following checks should be completed and recorded using the actual program output.

1. **Recursion trace:** Use a small maximum depth and trace the starting branch and its child calls. Check that depth increases by one and that the length is multiplied by the shrink value at each generation.
2. **Attraction check:** Use a known starting point and target. Check that the calculated heading moves towards the target when attraction strength is greater than zero.
3. **Intersection check:** Test a candidate line that crosses an existing line away from its starting point. With Influence A active, it should be rejected.
4. **Boundary check:** Test a candidate line that extends outside the boundary. With Influence B active, it should be rejected.
5. **Seed check:** Run the same settings twice with the same seed. Compare the records or saved images to check repeatability.

**Observed results:** [Add what you tested, what happened, and whether the results matched your expectations.]

### Study conclusion

The four experiments compare the baseline, each influence separately and both influences together. The expected distinction is that Influence A controls intersections between branches, while Influence B controls whether branches stay inside the boundary. The combined case applies both restrictions.

My selected settings for the comparison are a maximum depth of 10, an initial length of 70, a shrink value of 0.8, an attraction strength of 0.1 and seed 67. [After comparing the four outputs, state which configuration you prefer and explain why.]

### Learning and limitations

I developed a better understanding of recursion and how a recursive function can build a larger structure from repeated smaller steps. I also learned how Shapely can be used to represent lines and points and to test spatial relationships.

One limitation is that Influence A compares each candidate with every previously accepted branch. This may become slower as the number of branches increases.

Another limitation is that the intersection check allows an intersection when its distance from the candidate's starting point is within the tolerance. This is intended to allow branches to connect to their parent, but it may also allow some overlapping geometry near the starting point.

The random sequence can also diverge between experiment cases because rejected branches do not create child calls and therefore do not consume the same later random values.

---

## AI Assistance Record

I used ChatGPT for help understanding the code where i got it to explain every line of code
I used Claude to help write new code based on what i wanted to happen
I used ChatGPT to write this entire document

### Selected Interactions

#### Interaction 1: Understanding the original code

**Request and response:** I supplied my first fractal-tree program with comments and asked for help understanding its functions. ChatGPT explained the recursive function, growth rule, endpoint calculation and drawing function.

**Contribution:** This supported my explanations of the original recursive structure and the role of the parameters.

**Decision:** I used the explanations to improve my understanding while keeping the original program's branching structure and parameter choices.

**Check and learning:** I compared the explanations with the code. This helped me understand how each recursive call creates child branches and how the depth limit stops the process.

#### Interaction 2: Adding a bounding box and deleting branches that touch eachother

**Request and response:** I supplied my second version of the code, fractal tree atractor point and asked claude to create 2 influces that i could turn on and off, one of them to create a bounding box and one to make it so if 2 branches hit eachother to delete them

**Contribution:** This create the infloueses

**Decision:** I implemented the new code to create more influences on my code

**Check and learning:** I learned how to use the scene paremeter and how box in shapely worked

#### Interaction 3: Structuring the README

**Request and response:** I supplied the assignment documentation structure and asked for help answering its questions using my two code versions. ChatGPT drafted text for the required sections.

**Contribution:** The draft provided a starting point for the pseudo-code, technical explanation, parameter table, experiment descriptions, development record and AI assistance record.

**Decision:** I used the draft as a starting point and retained placeholders where I still need to add my own experiment observations and results.

**Check and learning:** I need to compare each prediction with my four generated images and complete the observation fields myself. This reminds me that documentation should describe what the program actually produced, not only what I expected it to produce.

---

## References

The following documentation pages describe libraries and functions used in the program:

1. Python documentation — `random`: https://docs.python.org/3/library/random.html
2. Python documentation — `math`: https://docs.python.org/3/library/math.html
3. Shapely documentation: https://shapely.readthedocs.io/
4. Matplotlib documentation: https://matplotlib.org/stable/
