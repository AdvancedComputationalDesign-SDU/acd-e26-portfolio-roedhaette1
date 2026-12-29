from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# --------------------------------------------------
# 1. Create the coordinate grid
# --------------------------------------------------

canvas_size = 96
domain_size = 1.0

x_coords = np.linspace(0, domain_size, canvas_size)
y_coords = np.linspace(0, domain_size, canvas_size)

x, y = np.meshgrid(x_coords, y_coords)


# --------------------------------------------------
# 2. Set the random seed and generate random number
# --------------------------------------------------

seed = 3
rng = np.random.default_rng(seed)

random_number = rng.integers(1, 11)

print("Random seed:", seed)
print("Random number:", random_number)


# --------------------------------------------------
# 3. Create the first field (vertical stripes)
# --------------------------------------------------

field1 = 0.5 + 0.5 * np.sin(
    2 * np.pi * random_number * x
)


# --------------------------------------------------
# 4. Three-value parameter study
# --------------------------------------------------

# These are the three frequencies being compared
frequency_values = [1, 5, 10]

# Create a figure with three square images
study_fig, study_axes = plt.subplots(
    1, 3, figsize=(12, 5)
)

# Calculate and display each version
for ax, frequency in zip(study_axes, frequency_values):

    # Create the second field using the selected frequency
    field2 = 0.5 + 0.5 * np.sin(
        3 * np.pi * frequency * y
    )


    # Combine the two fields
    field = (field1 + field2) / 2

    # Define the RGB channels
    red = 0.4 * field1
    green = 0.3 * field2
    blue = 0.5 * field

    # Combine the RGB channels
    canvas_rgb = np.stack(
        (red, green, blue),
        axis=-1
    )

    # Check the RGB image
    if canvas_rgb.shape != (canvas_size, canvas_size, 3):
        raise ValueError("Incorrect RGB shape")

    if not np.isfinite(canvas_rgb).all():
        raise ValueError("RGB values must be finite")

    if canvas_rgb.min() < 0 or canvas_rgb.max() > 1:
        raise ValueError("RGB values must be between 0 and 1")

    # Display the image
    ax.imshow(
        canvas_rgb,
        origin="lower",
        extent=(0, domain_size, 0, domain_size),
        aspect="equal"
    )

    ax.set_title(f"Frequency = {frequency}")
    ax.axis("off")


# --------------------------------------------------
# 5. Add a title and adjust layout
# --------------------------------------------------

study_fig.suptitle(
    "Three-Value Parameter Study: Horizontal Frequency"
)

study_fig.tight_layout()


# --------------------------------------------------
# 6. Save the comparison image
# --------------------------------------------------

output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(exist_ok=True)

study_fig.savefig(
    output_dir / "frequency_study.png",
    dpi=150,
    bbox_inches="tight"
)

print("Parameter study saved to:", output_dir / "frequency_study.png")


# --------------------------------------------------
# 7. Display the three images
# --------------------------------------------------

plt.show()
plt.close(study_fig)


