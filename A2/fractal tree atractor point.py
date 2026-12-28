from pathlib import Path
import json
import math
import random

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap #blends two colours
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, box #also importing box now


def attraction_heading(start, angle, target, strength):
    dx = target.x - start[0]            # horizontal distance from branch start to target
    dy = target.y - start[1]            # vertical distance from branch start to target
    if dx == 0 and dy == 0:             # branch starts exactly on the target
        return angle                    # nothing to steer towards, keep the heading
    bearing = math.degrees(math.atan2(dy, dx))        # direction of the target, in degrees
    turn = (bearing - angle + 180) % 360 - 180        # shortest turn, between -180 and 180
    return angle + strength * turn                    # strength 0 = no steering, 1 = face target

def growth_rule(start_point, angle, length, depth, params, scene):
    target = scene.get("target")                      # the attractor point (or None)
    new_angle = angle
    if target is not None:                            # only steer if a target exists
        new_angle = attraction_heading(
            start_point, angle, target, params["attraction"])
    new_length = length * params["shrink"]            # still shrink every generation
    return new_angle, new_length

def accept_segment(candidate, start_point, placed, depth, params, scene):
    if params["influence_a_on"]:                       # A: stop when branches touch each other
        start = Point(start_point)                     # the point where this branch starts
        for other in placed:                           # compare with every branch accepted so far
            hit = candidate.intersection(other)        # where the two lines meet (if they do)
            if not hit.is_empty and hit.distance(start) > 1e-6:
                return False                           # they touch somewhere other than the start, reject
    if params["influence_b_on"] and not candidate.within(scene["boundary"]):
        return False                                   # B: reject branches that leave the boundary box
    return True  

def endpoint( #Define a function called endpoint
        start_point, #Where the branch starts.
        angle, #Direction of the branch.
        length): #How long the branch is.
    step = rotate(Point(length, 0), #Create a point and the length move the point, so if length is 40 the point becomes  (40,0)
                  angle, origin=(0, 0)) #Rotates the point around the origin. so if the angle is 90 the point goes from (40,0) to (0,40)
    return translate(step, xoff=start_point[0], yoff=start_point[1]).coords[0] #This line moves the rotated point to the branch's starting location.

def generate_fractal(
        start_point,
        angle,
        length,
        depth,
        params,
        scene,
        rng,
        placed=None):          # list of all accepted branches, shared by every recursive call
    records = []
    if placed is None:         # the first call creates the list, the recursive calls reuse it
        placed = []

    if depth >= params["max_depth"]: #It prevents the function from continuing forever, at the number max depth
        return records 

    end_point = endpoint(start_point, angle, length) #Uses the function endpoint, and calculate where the currect branch ends
    candidate = LineString([start_point, end_point]) #Creates a shapely line connecting the start and end points

    if not accept_segment(candidate, start_point, placed, depth, params, scene):
        return records                 # rejected: stop here, no children grow from it

    placed.append(candidate)           # remember this branch so later branches can check against it

    records.append({ #Stores the accepted branch in the records list.
        "geometry": candidate, #The actual Shapely line
        "depth": depth,        #The branch generation
        "angle": angle,        #Its direction
        "length": length,      #Its length
    }) 

    # the turn loop now come from params["turns"] and the shrinking now happens inside growth_rule
    for turn in params["turns"]: #this a for loop that creates 2 smaller branches and adds the degrees
        random_change = rng.uniform (-15,15) #this creates a random compoent, where its between -15 and 15
        child_angle, child_length = growth_rule( #this creates the growth rule for the next branches, so legth and direction
            end_point, 
            angle + turn + random_change, #the turn is -15 so the angle becomes 75 degrees, and then it adds the wind bend from groth_rule and adds the random 
            length, depth, #this calculate the legth of the next branch and makes it smaller. "," the comma means unpacking, It means Python receives two values from the function and puts them into two different variables. so the maths will minus the 2 values
            params, 
            scene
        )
        records.extend(
            generate_fractal(end_point, child_angle, child_length,
                             depth + 1,
                             params,
                             scene,
                             rng,
                             placed)      # new: share the same list
        )

    return records #this returns the fuction when the branches have been generated


def build_design(params, scene): #this function starts the tree geration process
    if type(params["max_depth"]) is not int or not 0 <= params["max_depth"] <= 10: #this checks if the depth is a intergre or higher then 10, if it is a error message runs
        raise ValueError("Use integer max_depth from 0 to 10 (start small).")
    
    if not all(math.isfinite(params[key]) for key in ("angle", "length")): #This checks that your starting angle and length are valid numbers.
        raise ValueError("Initial angle and length must be finite.") #If the angle or length is not a finite, if not this error message runs
    
    if len(params["start_point"]) != 2 or not all( #This checks your starting coordinate. it check if your point is 2 numbers
            math.isfinite(value) for value in params["start_point"]):
        raise ValueError("start_point must contain two finite coordinates.")#if there is more or less then 2 numbers you get this error
    
    if params["length"] <= 0: #this check if your legth is higher then 0 because it cant grow negative
        raise ValueError("Use a positive initial length.") #if it is negative you get this error
    
    rng = random.Random(params["seed"]) #this create a randon number generator

    return generate_fractal( #This starts the fractal-generation process.
        params["start_point"], #Starting position.
        params["angle"], #Starting angle.
        params["length"], #Starting length.
        0, #Starting depth of 0.
        params, #Design settings.
        scene, #Scene geometry
        rng #random generator
        ) 


def draw_result(#This function takes the branches generated earlier and draws them.  
        ax, #The area where the drawing will appear
        records, #all the generated branches
        scene, #Surrounding geometry
        params #Design settings
        ):         
    palette = LinearSegmentedColormap.from_list( #This creates a colour gradient. It uses two colours from settings trunk_color and tip_color
        "trunk_to_tip", [params["trunk_color"], params["tip_color"]]) #The gradient gradually transitions between them.
    
    last_depth = max(params["max_depth"] - 1, 1)# avoids dividing by zero

    # Draw the low depths first so thin bright twigs end up on top of thick ones.
    for record in sorted(records, key=lambda r: r["depth"]):  # this creates a loop that draws thick branches first
    #it takes the record of all the recorded branches and sort them from size
        t = record["depth"] / last_depth # 0.0 at trunk, 1.0 at tips
        x, y = record["geometry"].xy #this separete the x and y coordinat from all the points
        ax.plot(x, y, #this is where the branch is drawed
                color=palette(t), #this changes the color, so each branch gets a number that is eqaul to a color
                linewidth=max(0.5, params["trunk_width"] * (1 - t) ** 2), #controls how thick each line is, but never smaller then 0,5
                solid_capstyle="round")  #round ends hide gaps at joints
        ax.plot(scene["target"].x, scene["target"].y, "+", color="white", markersize=12) #draws the atrotor point
    ax.set_aspect("equal", adjustable="box") #This controls the proportions of the drawing.
    ax.axis("off") #turns axis off


def main():
    params = {
        "start_point": (0.0, 0.0), #the start point
        "angle": 90, #the start angle 
        "length": 70.0, #start length
        "max_depth": 10, #max depth
        "seed": 67, #creates the random seed
        "turns": (-15, 20), #Branch turning angles
        "shrink": 0.8, #Each generation shrinks to 80%
        "attraction": 0.1,# the attration stregth 0 = no pull, 1 = every branch points straight at the target
        "trunk_color": "#5a1a14", #trunk colour
        "tip_color": "#e0392e", #tip colour
        "trunk_width": 5.0, #Initial line thickness
        "background": "#6b9a47", #Green background
        "influence_a_on": True, #If sat to true, all branches that go into eachother stops to grow
        "influence_b_on": True, #if sat to true a bounding box comes around the tree and stops grow
    }

    scene = {
    "target": Point(-100, 50),                 # attractor
    "boundary": box(-200, -10, 150, 250),      # the size of the bounding box
}
    try:
        records = build_design(params, scene)
    except NotImplementedError as error:
        print(error)
        print("Complete the generating TODOs before exporting the four study cases.")
        return None
    
    fig, ax = plt.subplots(figsize=(10, 10)) #This creates the figure and the size of the drawing area.
    fig.patch.set_facecolor(params["background"]) #This changes the background colour of the whole figure.
    
    draw_result(ax, records, scene, params) #This calls the function draw results, and draws the tree
    if params["influence_b_on"]:
        bx, by = scene["boundary"].exterior.xy
        ax.plot(bx, by, "--", color="white")     # this draws th boundary box as a dashed box
    output_dir = Path(__file__).resolve().parent / "images"
    output_dir.mkdir(exist_ok=True) 
    fig.savefig(output_dir / "influence_a_and_b.png", dpi=180,  #this creates the folder
                bbox_inches="tight", pad_inches=0.1,
                facecolor=fig.get_facecolor()) #keeps the green in the saved PNG
    metadata = {
        "parameters": params,
        "scene_wkt": {name: geometry.wkt for name, geometry in scene.items()},
        "segments": len(records),
        "status": "Wind-swept tree: constant bend per generation, depth-based colour and width.",
    }
    (output_dir / "influence_a_and_b.pngjson").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(metadata)
    plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
