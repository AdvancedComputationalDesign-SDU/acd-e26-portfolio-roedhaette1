# Assignment 1: [Moire pattern]

I have made 2 patterns, Moire pattern, heighmaps
I have only made the desription for Moire pattern
![Moiré pattern](images/fig3_moire_pattern.png)
![Heighmaps](images/Heightmaps.png)
![Heighmaps topview](images/Top_view.png)
File used to generate the moire pattern are Moire pattern.py

*Algorithm and Parameters for Moire pattern*

State your visual question:
How can two continuous sine-wave patterns, combined with a seeded random frequency, create a Moiré-like visual composition? I want to explore how the interaction between vertical and horizontal wave patterns produces areas of visual interference, and how changing the frequency affects the appearance of the composition.

1. The composition is created on a square coordinate domain ranging from 0 to 1 in both the x and y directions. The domain is sampled using a 96 × 96 grid, resulting in 9,216 coordinate points. The x and y coordinates are evenly distributed using linear spacing. A meshgrid is then created to give every point in the domain an x and y coordinate.

2. Two continuous sine-wave fields are created. The first field produces vertical stripes by oscillating in the x direction: the random number determines how many cycles occour between x=0 and x=1.
# f1 = 0.5 + 0.5 * np.sin(2 * np.pi * random_number * x)
The second field produces horizontal stripes by oscillating in the y direction:
# f2 = 0.5 + 0.5 * np.sin(3 * np.pi * 8 * y)
The two fields produce values between 0 and 1. They are then combined by taking their average:
# f_combiend = field = (field1 + field2) / 2
The interaction between the two patterns creates the combined Moire pattern composition.

3. A random number generator is initialized with seed 3 to ensure reproducibility. One integer is generated between 1 and 10. This number, represented by (r), controls the frequency of the first sine-wave field. The same seed produces the same frequency each time the program runs. Three colour channels are defined using the continuous fields:
# red = 0.4 * field1  
# green = 0.3 * field2 
# blue = 0.5 * field
The multipliers control the maximum brightness of each channel. Since the original fields range between 0 and 1, the resulting red, green and blue values also remain between 0 and 1. 

4. The composition is displayed using Matplotlib. The individual fields are displayed separately to show their patterns, while the combined field is displayed as the final two-dimensional composition. The combined field is exported as a PNG image in an images folder.


| Setting | Your recorded value or rule |
Environment and execution:
Python using NumPy for numerical calculations and Matplotlib for displaying and exporting images. The script is run from a Python environment.

Domain and sampling:
Square coordinate domain from 0 to 1 in both x and y directions. Canvas size is 96 × 96 pixels, giving 9,216 sample points. The RGB array has shape (96, 96, 3) when the three channels are stacked.

| Design parameters | [Names, values, and visual roles] |:
	canvas_size = 96 controls the image resolution. domain_size = 1.0 defines the coordinate range. field1 creates vertical sine-wave stripes using x coordinates. 
    field2 creates horizontal sine-wave stripes using y coordinates. field combines the two fields by calculating their average.


| Randomness | [Seed and realized random values] |:
	Random seed = 3. A random integer between 1 and 10 is generated using rng.integers(1, 11). This number controls the frequency of the first sine wave and therefore the number of vertical oscillations. The fixed seed ensures the same random number is generated each time.

| Channels and value treatment | [RGB rules and any remapping or clipping] |
Red = 0.4 × field1, green = 0.3 × field2, and blue = 0.5 × field. The channels are combined using np.stack((red, green, blue), axis=-1). All values remain between 0 and 1, so no additional clipping or normalization is needed. The RGB array is checked for the correct shape and finite values.

| Height and display | [Height rule, axis limits, vertical aspect ratio] |
Its a 2D RGB image so no height

| Sampling, boundaries, and orientation | [Surface samples, crop/shifts, display/export orientation] |
The composition uses 96 × 96 samples across a square domain. Both x and y range from 0 to 1. No cropping or shifting is applied. Images are displayed and exported using origin="lower". The final RGB image is saved as my_pattern.png inside an images folder.

*Technical Explanation*

My visual intention was to create a Moiré-like composition by combining two continuous sine-wave patterns. I wanted to explore how different frequencies and directions interact to create a repeated, structured visual pattern.

The composition uses a square coordinate domain ranging from 0 to 1 in both the x and y directions, sampled on a 96 × 96 grid. The first field is calculated using a sine function that oscillates along the x-axis, creating vertical stripes. Its frequency is controlled by a seeded random integer between 1 and 10. The second field oscillates along the y-axis, creating horizontal stripes with a fixed frequency of 12 cycles across the domain.

The two fields are combined by taking their average. This creates a new continuous field in which the patterns interact. The RGB channels use different relationships to these fields: red is 0.4 times the first field, green is 0.3 times the second field, and blue is 0.5 times the combined field. The multipliers control the brightness and contribution of each colour.

I selected this approach because it produces a structured composition while allowing variation through the random frequency. The individual fields preserve their own directional patterns, while the combined RGB image brings them together into one visual result. However, combining the fields into RGB also means that their individual structures become less immediately distinguishable. The RGB representation preserves colour and spatial variation, but does not display each mathematical field separately.

A height mapping is not included in this version of the composition.

*Results*

### Selected Square RGB Image
markdown
![Vertical lines](images/fig1_vertical_lines.png)
Figure 2. First sine-wave field, producing vertical stripes.

![horizontal lines](images/fig2_horizontal_lines.png)
Figure 3. Second sine-wave field, producing horizontal stripes.

### Matching Colored Surface
markdown
![Moiré pattern](images/fig3_moire_pattern.png)
Figure 1. Final RGB composition created by combining two continuous sine-wave fields. The red, green and blue channels use different mathematical relationships to produce the final colour pattern.


*Three-Value Parameter Study*

To investigate how horizontal frequency affects the Moiré pattern, I created a three-value parameter study using frequencies of 1, 5 and 10. I kept the other parameters unchanged so that the effect of horizontal frequency could be compared directly.

My prediction was that increasing the frequency would increase the number of complete sine-wave cycles across the domain from 0 to 1. This would reduce the distance between the horizontal stripes and create more intersections with the vertical stripes.

The results support this prediction. At frequency 1, the horizontal wave changes slowly, so the vertical stripes are more prominent. At frequency 5, the horizontal stripes become more closely spaced and interact with the vertical stripes to produce a clearer grid-like Moiré effect. At frequency 10, the stripes are even closer together, producing a denser pattern with finer details.

I found that the higher frequency created a more complex visual interaction between the two waves. The frequency 10 result gives the densest pattern in this comparison, while frequency 5 provides a more open and easily distinguishable pattern. This demonstrates that frequency controls the spacing of the wave patterns and changes the visual structure created where the waves intersect.

A further comparison can be made by increasing the grid resolution from 96 × 96 to 192 × 192. My prediction is that the overall mathematical pattern will remain the same, but the larger grid will represent it with more sample points and smoother, finer details. This would demonstrate the difference between the continuous sine-wave functions and their digital representation on a finite grid.

![frequency_study](images/frequency_study.png)
*Development Record*

- **Intention and prediction:**
My intention was to create a Moiré-like visual composition by combining two continuous sine-wave fields. One field creates vertical stripes, while the other creates horizontal stripes.

I expected that combining two patterns with different frequencies and directions would create an interesting repeated structure. I also wanted to explore how changing the frequency would affect the final image.


- **Meaningful revision:** 
During development, I changed the way the individual fields were combined and displayed. Initially, I displayed the combined field as a single image. I then created separate red, green and blue channels and combined them into an RGB array using np.stack(). This revision allowed the individual mathematical fields to contribute differently to the final image through the RGB channels.

- **Study conclusion:**
I compared three frequency values: 1, 5 and 10. Increasing the frequency increased the number of horizontal oscillations while keeping the other settings unchanged.


- **Numerical and sampling checks:**
I used a 96 × 96 coordinate grid.

I also checked that the RGB values were finite and within the range 0 to 1. This ensured that the image could be displayed correctly.

For a finer-resolution comparison, I would use a 192 × 192 grid while keeping the same coordinate domain, mathematical formulas, random seed and realized random frequency. I expect the same overall pattern to appear with more sample points and finer detail.


- **Learning and limitations:** 
Through this project, I developed a better understanding of how continuous mathematical functions can create visual patterns. I learned how sine-wave frequency affects the number of stripes, how separate fields can be combined, and how RGB channels control the colours of an image.

One limitation is that combining the three channels into one RGB image makes the individual mathematical fields less easy to distinguish. Displaying the fields separately helps explain how the final composition was created.

*AI Assistance Record*
Tools and Scope

Tool: ChatGPT by OpenAI
Model: GPT-6
Mode: Conversational chat
Approximate date: 6 November 2026
Purpose: Understanding Python, NumPy and Matplotlib; developing mathematical fields and RGB channels; debugging code; planning parameter experiments; and drafting explanations of the algorithm and visual results.

Affected parts of the submission: Algorithm explanation, RGB channel calculations, Python code, parameter study, technical explanation, Development Record and README documentation.

*Meaningfull Interactions*
For Moire pattern
Request 1: Can you explain every line of code
Request 2: Can you make zebra like stripes going the vertical and horizontal

For Heightmaps
Request 1: Can you create a for loop that happens 3 times and create a random value between 0.05, 0.3

For Moire pattern test black and white
Everything is AI, just wanted to see how you could animate something

Ai have also been used to write everything in this page except the meaningfull interactions in the AI-assistance record


*Selected Interactions*

**Interaction 1: Understanding continuous fields and RGB channels**

Request: I asked how colours are controlled by the RGB channels in my Python code.

AI contribution: ChatGPT explained how the mathematical fields produce values between 0 and 1 and how the red, green and blue multipliers control the contribution of each colour channel.

Decision: I used this explanation to understand the relationship between my fields and RGB values. I retained and adapted the channel calculations in my code.

Check and learning: I inspected the resulting image and learned that changing the RGB multipliers changes the colour contribution while keeping the underlying mathematical pattern unchanged.

**Interaction 2: Creating a three-value parameter study**

Request: I asked how to create a comparison of three versions of my visual composition.

AI contribution: ChatGPT suggested changing the frequency of the second sine-wave field while keeping the other parameters fixed. It provided an example using three frequency values and Matplotlib subplots.

Decision: I used the suggested approach as a starting point for comparing frequency values of 6, 8 and 10. I retained the original coordinate domain, resolution, random seed and RGB multipliers.

Check and learning: I compared the resulting images to investigate how frequency changes the number of horizontal oscillations and affects the combined visual pattern.



