import cv2 as cv
import numpy as np
import os
import openpyxl
from openpyxl.styles import Font
import glob
import re

# Main function containing the backbone of the program
def main():
    print("+-------------------------------+")
    print("| King Domino points calculator |")
    print("+-------------------------------+")
    dataset_path = r"D:\Uni\AI programmering\P0data"
    image_files = glob.glob(os.path.join(dataset_path, "*.jpg"))
    
    # Sort image files numerically by extracting the number from the filename
    def get_image_number(filename):
        # Extract the numeric part (e.g., "3" from "3.jpg")
        base = os.path.basename(filename).split(".")[0]
        # Convert to integer, handling non-numeric cases safely
        return int(re.search(r'\d+', base).group()) if re.search(r'\d+', base) else float('inf')
    
    image_files = sorted(image_files, key=get_image_number)
    
    # Create an Excel workbook
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # Remove default sheet
    
    for image_path in image_files:
        print(f"\nProcessing {image_path}")
        if not os.path.isfile(image_path):
            print(f"Error: Image not found at {image_path}")
            continue
        image = cv.imread(image_path)
        if image is None:
            print(f"Error: Could not load image at {image_path}")
            continue
        tiles = get_tiles(image)
        
        # Create a new sheet for this image
        image_name = os.path.basename(image_path).split(".")[0]
        ws = wb.create_sheet(title=image_name)
        
        # Define fonts (try Aptos Narrow, fallback to Arial Narrow)
        try:
            aptos_font = Font(name="Aptos Narrow", bold=True)
            aptos_font_regular = Font(name="Aptos Narrow")
            print(f"Using font: Aptos Narrow")
        except Exception as e:
            print(f"Warning: Could not use Aptos Narrow ({e}). Falling back to Arial Narrow.")
            aptos_font = Font(name="Arial Narrow", bold=True)
            aptos_font_regular = Font(name="Arial Narrow")
        
        # Write header row
        headers = ["Tile Position", "H", "S", "V"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col)
            cell.value = header
            cell.font = aptos_font  # Bold font for headers
        
        # Write tile data
        row_idx = 2
        print("Tile Position / H / S / V")
        for y, row in enumerate(tiles):
            for x, tile in enumerate(row):
                hue, saturation, value = get_terrain(tile)
                # Tile Position (bold)
                cell = ws.cell(row=row_idx, column=1)
                cell.value = f"({x}, {y})"
                cell.font = aptos_font  # Bold font for Tile Position
                # HSV values (regular)
                for col, val in enumerate([hue, saturation, value], start=2):
                    cell = ws.cell(row=row_idx, column=col)
                    cell.value = round(val, 1)
                    cell.font = aptos_font_regular  # Regular font for HSV
                print(f"({x}, {y})/{hue:.1f}/{saturation:.1f}/{value:.1f}")
                row_idx += 1
    
    # Save the Excel file
    output_path = r"D:\Uni\AI programmering\tile_hsv_values_all_images.xlsx"
    wb.save(output_path)
    print(f"\nResults saved to {output_path}")

# Break a board into tiles
def get_tiles(image):
    tiles = []
    for y in range(5):
        tiles.append([])
        for x in range(5):
            tiles[-1].append(image[y*100:(y+1)*100, x*100:(x+1)*100])
    return tiles

# Compute the average HSV values for a tile
def get_terrain(tile):
    hsv_tile = cv.cvtColor(tile, cv.COLOR_BGR2HSV)
    hue, saturation, value = np.mean(hsv_tile, axis=(0,1))
    return hue, saturation, value

if __name__ == "__main__":
    main()