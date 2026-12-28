

from pathlib import Path
from turtle import distance
import numpy as np
import matplotlib.pyplot as plt


canvas_size = 96 #the number of pixels along each axis of the square canvas so 96x96 pixels
domain_size = 1.0 #the physical size of the domain in arbitrary units, so the coordinates will range from 0 to 1.0
x_coords = np.linspace(0, domain_size, canvas_size)  #Linear spacing creates evenly spaced numbers so np.linspace(0, 1.0, 96) will create an array of 96 evenly spaced numbers between 0 and 1.0 in the x direction
y_coords = np.linspace(0, domain_size, canvas_size)  #Linear spacing creates evenly spaced numbers so np.linspace(0, 1.0, 96) will create an array of 96 evenly spaced numbers between 0 and 1.0 in the y direction
x, y = np.meshgrid(x_coords, y_coords) # Meshgrid creates a rectangular grid out of two given one-dimensional arrays representing the Cartesian indexing or Matrix indexing. In this case, it will create a grid of x and y coordinates for the 2D space defined by the domain size and canvas size.


seed = 3 # this sets a number that will be used to initialize the random number generator, ensuring that the same random numbers are generated each time the code is run. This is useful for reproducibility in experiments and simulations.
rng = np.random.default_rng(seed) #This creates a new random number generator instance using the specified seed.
random_numbers = [] #empty list to store the random numbers that will be generated in the next step. These random numbers will be used to control the width of the hills in the height field, allowing for variability in the pattern while still being reproducible due to the fixed seed.
for i in range(3): #This loop will run three times, generating three random numbers that will be used to control the width of the hills in the height field. Each iteration of the loop generates a new random number and appends it to the random_numbers list. The range(3) function specifies that the loop should run three times, with i taking on the values 0, 1, and 2 in each iteration.
    random_number = rng.uniform(0.05, 0.3) #the range of the random numbers is between 0.05 and 0.3, which controls the width of the hills in the height field. A smaller value will create narrower, sharper hills, while a larger value will create wider, more gradual hills.
    random_numbers.append(random_number) #this adds the newly generated random number to the random_numbers list, allowing you to keep track of all three random numbers that will be used to control the width of the hills in the height field.
print(random_numbers)
width1 = random_numbers[0] #random number 1
width2 = random_numbers[1] #random number 2
width3 = random_numbers[2] #random number 3


width = 0.1 #This variable controls the width of the hills in the height field. A smaller value will create narrower, sharper hills, while a larger value will create wider, more gradual hills.
center_x = 0.5 #This variable controls the x-coordinate of the center of the
center_y = 0.5 #This variable controls the y-coordinate of the center of the

hill1 = np.exp(-((x - 0.5)**2 + (y - 0.5)**2) / (2 * width1**2))

hill2 = np.exp(-((x - 0.25)**2 + (y - 0.25)**2) / (2 * width2**2))

hill3 = np.exp(-((x - 0.8)**2 + (y - 0.8)**2) / (2 * width3**2))

field = hill1 + hill2 + hill3
print("field:", field)

#other possible components to inspect separately before composing:
# wave = 0.5 + 0.5 * np.sin(2 * np.pi * 3 * x)
# distance = np.sqrt((x - domain_size / 2)**2 + (y - domain_size / 2)**2)

#Each pixel needs a the red, green, and blue channel to be defined. In the case, all three channels are set to the same value as the field, resulting in a grayscale image.
red = 0.2 * field #Control the display of the red channel, by typing mathematical expressions you can control the display of the red channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.
green = 0.3 * field #Control the display of the green channel by typing mathematical expressions you can control the display of the green channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.
blue = 0.5 * field #Control the display of the blue channel by typing mathematical expressions you can control the display of the blue channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.

canvas_rgb = np.stack((red, green, blue), axis=-1) #This combines the three color, the -1 tells numpy to create a new dimension, so before stacking the shape of the arrays is (96, 96) and after stacking the shape is (96, 96, 3). This means you can think of each pixel as having three values, [0.5, 0.5, 0.5]. 
if canvas_rgb.shape != (canvas_size, canvas_size, 3): # this checks if RGB has the correct dimension so (96, 96, 3) and if not it raises an error.
    raise ValueError("Square RGB must have shape (canvas_size, canvas_size, 3)") #if the shape is not correct, this error message will be printed to the console.
if not np.isfinite(canvas_rgb).all(): #This checks if all the RGB values are valid numbers, meaning they are not NaN (not a number) or infinite. If any value is not finite, it raises an error.
    raise ValueError("RGB values must be finite") #if the values are not finite, this error message will be printed to the console.

rgb_min = canvas_rgb.min() # Finds the samllest value in the RGB array and assigns it to rgb_min.
rgb_max = canvas_rgb.max() # Finds the largest value in the RGB array and assigns it to rgb_max.

print("RGB range:", rgb_min, rgb_max) # This prints the range of RGB values to the console, which helps you understand the distribution of colors in your pattern.
if rgb_min < 0.0 or rgb_max > 1.0: #Checks if the RGB values are within the valid range of 0 to 1. If any value is outside this range, it raises an error. the higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.
    raise ValueError(
        "RGB values must be in [0, 1]. Inspect your fields and choose an "
        "explicit remapping, or document deliberate clipping before this check."
    )


height_field = 10 * field #the height_field is a 2D array that represents the height values for each pixel in the pattern. It generates a Z-coordinate (height) for every corresponding X and Y position in your grid.
#height_field = (1 * red+ 0.587 * green+ 1 * blue), can also be done like this, it just needs to match the coordinate grid so 96 x 96

height_limits = None #tells python that you want to automatically determine the height limits based on the data in the height_field. If you set this to a specific tuple of (min, max), it will use those values instead of calculating them from the data.

if height_field.shape != x.shape: #Checks wheather the heigth field has the same shape as the coordinate grid, both should be 96 x 96. If they don't match, it raises an error. 
    raise ValueError("Height must have the same shape as the coordinate arrays") # This error message will be printed to the console if the shapes don't match.
if not np.isfinite(height_field).all(): #this checks if all the height values are valid numbers, meaning they are not NaN (not a number) or infinite. If any value is not finite, it raises an error.
    raise ValueError("Height values must be finite; inspect your height mapping") #this error message will be printed to the console if any height value is not finite.
height_min = height_field.min() #This finds the minimum value in the height field and assigns it to height_min. This is useful for understanding the range of heights in your surface plot.
height_max = height_field.max() #This finds the maximum value in the height field and assigns it to height_max. This is useful for understanding the range of heights in your surface plot.


if height_limits is None: #Checks whether you have chosen your own height limits for the 3D surface plot. if not the next line run
    padding = 0.05 * max(height_max - height_min, abs(height_min), abs(height_max), 1.0) #This calculates some extra space around the surface 
    height_limits = (height_min - padding, height_max + padding) #The extra padding prevents the surface from appearing cramped against the boundaries of the graph.

if (not np.isfinite(height_limits).all() #Checks if the height limits are valid numbers, meaning they are not NaN (not a number) or infinite. If any value is not finite, it raises an error.
        or height_limits[0] >= height_limits[1]): # This checks if the lower limit is less than the upper limit. If not, it raises an error.
    raise ValueError("Height limits must be finite and ordered from low to high") #if the height limits are not valid, this error message will be printed to the console.

if height_min < height_limits[0] or height_max > height_limits[1]: #This checks whether the minimum and maximum height values fit inside your chosen display limits.
    raise ValueError("Height limits must contain all heights; widen the limits") # if the height values are outside the display limits, this error message will be printed to the console.

print("Coordinates / height:", x.shape, y.shape, height_field.shape)
print("Shape:", canvas_rgb.shape, "Range:", canvas_rgb.min(), canvas_rgb.max())
print("Height range:", height_min, height_max, "Display limits:", height_limits)
print("Seed:", seed)

# Displaying the RGB image
image_fig, image_ax = plt.subplots(figsize=(5, 5)) #This creates a new figure and axes for displaying the RGB image. The figsize argument specifies the size of the figure in inches.
image_ax.imshow(canvas_rgb, origin="lower", #This displays the RGB array as an image on the axes. 
                extent=(0, domain_size, 0, domain_size), aspect="equal") #makes sure the x-axis and y-axis have the same scale.
image_ax.set_title("Top view") #This sets the title of the image plot.
image_ax.axis("off") #Removes the axis ticks and labels
image_fig.tight_layout() #Automatically adjusts the spacing in the figure

#Turing the 2D RGB image into a 3D surface plot
sample_step = 1 #This variable controls how many pixels to skip when sampling the data for the 3D surface plot. A value of 1 means no skipping, so every pixel is used. Increasing this value will reduce the resolution of the surface plot, which can be useful for performance reasons or to create a different visual effect.
plot_x = x[::sample_step, ::sample_step] #this selects the x coordinates for the surface plot, skipping pixels according to sample_step. The slicing syntax [::sample_step, ::sample_step] means "take every sample_step-th element along both dimensions of the array."
plot_y = y[::sample_step, ::sample_step] # this selects the y coordinates for the surface plot, skipping pixels according to sample_step. The slicing syntax [::sample_step, ::sample_step] means "take every sample_step-th element along both dimensions of the array."
plot_z = height_field[::sample_step, ::sample_step] #This selects the height values for the surface plot, skipping pixels according to sample_step. The slicing syntax [::sample_step, ::sample_step] means "take every sample_step-th element along both dimensions of the array."
plot_rgb = canvas_rgb[::sample_step, ::sample_step] #This selects the RGB color values for the surface plot, skipping pixels according to sample_step. The slicing syntax [::sample_step, ::sample_step] means "take every sample_step-th element along both dimensions of the array."

surface_fig = plt.figure(figsize=(14, 10)) #This creates a new figure for the 3D surface plot. The figsize argument specifies the size of the figure in inches on the screen.
surface_ax = surface_fig.add_subplot(projection="3d") #tells Matplotlib that you want a three-dimensional graph instead of a normal two-dimensional graph.
surface_ax.plot_surface(plot_x, plot_y, plot_z, facecolors=plot_rgb, #Create the 3D surface plot using the sampled x, y, and z coordinates, along with the corresponding RGB colors. The facecolors argument specifies the colors of the surface based on the RGB values.
                        rstride=1, cstride=1, shade=False, linewidth=0,
                        antialiased=False)

surface_ax.set(xlabel="x coordinate", ylabel="y coordinate", #This sets the labels for the x and y axes of the 3D surface plot. The xlabel and ylabel arguments specify the text to display for each axis.
               zlabel="z coordinate", zlim=height_limits) #This sets the label for the z-axis and the limits for the z-axis based on the height mapping. The zlabel argument specifies the text to display for the z-axis, and the zlim argument sets the minimum and maximum values for the z-axis based on the height_limits variable.

surface_ax.set_box_aspect((domain_size, domain_size, 1), zoom=0.85) #This controls the proportions of your 3D graph. so x-size and y-size are equal to the domain size, while the z-size is set to 0.4. The zoom argument adjusts the overall scale of the plot, making it slightly smaller or larger in the figure.
surface_fig.subplots_adjust(left=0.02, right=0.86, bottom=0.10, top=0.98) #This helps position the graph properly within the figure.

#Saving the image
output_dir = Path(__file__).resolve().parent / "images" 
output_dir.mkdir(exist_ok=True)


plt.imsave(output_dir / "Top_View.png", canvas_rgb, origin="lower")
surface_fig.savefig(output_dir / "Heightmaps.png", dpi=180) #Controls the name

# Open both saved files and check that orientation and colors correspond.
plt.show()
plt.close(image_fig)
plt.close(surface_fig)
