from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

#Creating a grid of x and y coordinates for the 2D space defined by the domain size and canvas size.
canvas_size = 96 #the number of pixels along each axis of the square canvas so 96x96 pixels
domain_size = 1.0 #the physical size of the domain in arbitrary units, so the coordinates will range from 0 to 1.0
x_coords = np.linspace(0, domain_size, canvas_size)  #Linear spacing creates evenly spaced numbers so np.linspace(0, 1.0, 96) will create an array of 96 evenly spaced numbers between 0 and 1.0 in the x direction
y_coords = np.linspace(0, domain_size, canvas_size)  #Linear spacing creates evenly spaced numbers so np.linspace(0, 1.0, 96) will create an array of 96 evenly spaced numbers between 0 and 1.0 in the y direction
x, y = np.meshgrid(x_coords, y_coords) # Meshgrid creates a rectangular grid out of two given one-dimensional arrays representing the Cartesian indexing or Matrix indexing. In this case, it will create a grid of x and y coordinates for the 2D space defined by the domain size and canvas size.

#Creates a random number between 1 and 9, this number will be used to control the frequency of the sine wave that creates the moire pattern, in the verital stripes.
seed = 3 # this sets a number that will be used to initialize the random number generator, ensuring that the same random numbers are generated each time the code is run. This is useful for reproducibility in experiments and simulations.
rng = np.random.default_rng(seed) #This creates a new random number generator instance using the specified seed.
random_number = rng.integers(1, 11) #Generates a random integer between 1 and 10 (inclusive) using the random number generator instance created above. This random number will be used to control the frequency of the sine wave that creates the moire pattern in the vertical stripes.
print("Random number:", random_number) #Prints the random number generated above to the console for reference.

#Creating the field, the field is a map where every position have a numerical value, each point in the grid has a value between 0 and 1, that create a color
field1 = 0.5 + 0.5 * np.sin(2 * np.pi * random_number * x) #Makes the moire pattern by creating a sine wave that oscillates in the x direction. The sine function generates values between -1 and 1, which are then scaled and shifted to produce values between 0 and 1. The frequency of the sine wave is determined by the factor of 6, which controls how many oscillations occur across the domain.
field2 = 0.5 + 0.5 * np.sin(3 * np.pi * 8 * y) #Makes the moire pattern by creating a sine wave that oscillates in the y direction. The sine function generates values between -1 and 1, which are then scaled and shifted to produce values between 0 and 1. The frequency of the sine wave is determined by the factor of 6, which controls how many oscillations occur across the domain.
field = (field1 + field2) / 2 #Combines the two fields to create a combined moire pattern.

#Each pixel needs a the red, green, and blue channel to be defined. 
red = 0.4 * field1  #Control the display of the red channel, by typing mathematical expressions you can control the display of the red channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.
green = 0.3 * field2 #Control the display of the green channel by typing mathematical expressions you can control the display of the green channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.
blue = 0.5 * field #Control the display of the blue channel by typing mathematical expressions you can control the display of the blue channel. The higher the number the brighter the color, and the lower the number the darker the color. 0 is black and 1 is white.

canvas_rgb = np.stack((red, green, blue), axis=-1)    #
if canvas_rgb.shape != (canvas_size, canvas_size, 3):
    raise ValueError("Square RGB must have shape (canvas_size, canvas_size, 3)")
if not np.isfinite(canvas_rgb).all():
    raise ValueError("RGB values must be finite")
rgb_min = canvas_rgb.min()
rgb_max = canvas_rgb.max()
print("RGB range:", rgb_min, rgb_max)
if rgb_min < 0.0 or rgb_max > 1.0:
    raise ValueError(
        "RGB values must be in [0, 1]. Inspect your fields and choose an "
        "explicit remapping, or document deliberate clipping before this check."
    )



# Displaying the RGB image
#Display field1
image_fig1, image_ax = plt.subplots(figsize=(7, 7)) #This creates a new figure and axes for displaying the RGB image. The figsize argument specifies the size of the figure in inches.
image_ax.imshow(field1, origin="lower", cmap="Reds") #This displays the first field as an image on the axes. The cmap argument specifies the colormap to use for displaying the data. In this case, it uses a red colormap.
image_ax.set_title("Vertical lines") #This sets the title of 2D image.
image_ax.axis("off") #Removes the axis ticks and labels

#Display field2
image_fig2, image_ax = plt.subplots(figsize=(7, 7)) #This creates a new figure and axes for displaying the RGB image. The figsize argument specifies the size of the figure in inches.
image_ax.imshow(field2, origin="lower", cmap="Blues") #This displays the second field as an image on the axes. The cmap argument specifies the colormap to use for displaying the data. In this case, it uses a blue colormap.
image_ax.set_title("horizontal lines") #This sets the title of 2D image.
image_ax.axis("off") #Removes the axis ticks and labels

#Display the combind RGB image so field
image_fig3, image_ax = plt.subplots(figsize=(7, 7)) #This creates a new figure and axes for displaying the RGB image. The figsize argument specifies the size of the figure in inches.
image_ax.imshow(canvas_rgb, origin="lower", #This displays the RGB array as an image on the axes.
                extent=(0, domain_size, 0, domain_size), aspect="equal") #makes sure the x-axis and y-axis have the same scale.
image_ax.set_title("Moiré pattern") #This sets the title of 2D image.
image_ax.axis("off") #Removes the axis ticks and labels
image_fig3.tight_layout() #Automatically adjusts the spacing in the figure

#Saving the image
output_dir = Path(__file__).resolve().parent / "images" 
output_dir.mkdir(exist_ok=True)

plt.imsave(output_dir / "my_pattern.png", canvas_rgb, origin="lower")#Controls the name
image_fig1.savefig(output_dir / "fig1_vertical_lines.png")
image_fig2.savefig(output_dir / "fig2_horizontal_lines.png")
image_fig3.savefig(output_dir / "fig3_moire_pattern.png")

# Open both saved files and check that orientation and colors correspond.
plt.show()
plt.close(image_fig1)
plt.close(image_fig2)
plt.close(image_fig3)