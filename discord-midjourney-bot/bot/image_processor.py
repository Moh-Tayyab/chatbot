import os
from PIL import Image
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def split_midjourney_grid(image_path, output_folder="downloads"):
    """
    Splits a 4-grid Midjourney image into four individual images.

    Args:
        image_path (str): The absolute path to the 4-grid image.
        output_folder (str): The folder where individual images will be saved.
    Returns:
        list: A list of paths to the saved individual images.
    """
    try:
        img = Image.open(image_path)
        width, height = img.size

        if width % 2 != 0 or height % 2 != 0:
            logging.warning(f"Image dimensions are not even, might result in imperfect split: {image_path}")

        # Calculate dimensions for each quadrant
        half_width = width // 2
        half_height = height // 2

        # Define the coordinates for cropping each of the four images
        quadrants = {
            "top_left": (0, 0, half_width, half_height),
            "top_right": (half_width, 0, width, half_height),
            "bottom_left": (0, half_height, half_width, height),
            "bottom_right": (half_width, half_height, width, height),
        }

        base_name = os.path.splitext(os.path.basename(image_path))[0]
        saved_image_paths = []

        for i, (quadrant_name, coords) in enumerate(quadrants.items()):
            cropped_img = img.crop(coords)
            output_filename = os.path.join(output_folder, f"{base_name}_{i+1}.png")
            cropped_img.save(output_filename)
            saved_image_paths.append(output_filename)
            logging.info(f"Saved individual image: {output_filename}")

        return saved_image_paths

    except FileNotFoundError:
        logging.error(f"Image file not found: {image_path}")
        return []
    except Exception as e:
        logging.error(f"Error splitting image {image_path}: {e}")
        return []
