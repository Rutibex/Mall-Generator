import random
import math
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# ------------------------------
# Mall Block Generator (BSP)
# ------------------------------
class Rect:
    """Represents a rectangular area (shop or corridor) within a block."""
    def __init__(self, x, y, width, height):
        self.x, self.y, self.width, self.height = x, y, width, height

    def can_split(self, min_size):
        return self.width > 2 * min_size or self.height > 2 * min_size

    def split(self, min_size):
        can_split_horizontally = self.height > 2 * min_size
        can_split_vertically = self.width > 2 * min_size

        if can_split_horizontally and can_split_vertically:
            split_vertically = random.choice([True, False])
        elif can_split_vertically:
            split_vertically = True
        elif can_split_horizontally:
            split_vertically = False
        else:
            return None, None

        if split_vertically:
            split = random.randint(min_size, int(self.width - min_size))
            left = Rect(self.x, self.y, split, self.height)
            right = Rect(self.x + split, self.y, self.width - split, self.height)
            return left, right
        else:
            split = random.randint(min_size, int(self.height - min_size))
            top = Rect(self.x, self.y, self.width, split)
            bottom = Rect(self.x, self.y + split, self.width, self.height - split)
            return top, bottom

def generate_mall_block(block_width, block_height, min_size=30, max_iterations=6, corridor_width=10):
    """
    Generate a single mall block with shops (areas) and corridors.
    Coordinates are relative to the block.
    """
    initial = Rect(0, 0, block_width, block_height)
    areas = [initial]
    corridors = []
    iterations = 0

    while iterations < max_iterations:
        new_areas = []
        split_occurred = False
        for area in areas:
            if area.can_split(min_size + corridor_width):
                a, b = area.split(min_size + corridor_width)
                if a and b:
                    new_areas.extend([a, b])
                    # Create a corridor between the split parts.
                    if abs(a.x - b.x) < 1e-6:  # horizontal split
                        corridors.append(Rect(a.x, a.y + a.height, a.width, corridor_width))
                    else:  # vertical split
                        corridors.append(Rect(a.x + a.width, a.y, corridor_width, a.height))
                    split_occurred = True
                else:
                    new_areas.append(area)
            else:
                new_areas.append(area)
        areas = new_areas
        if not split_occurred:
            break
        iterations += 1

    return areas, corridors

def draw_mall_block(ax, areas, corridors, offset_x, offset_y, block_width, block_height, store_counter=None):
    """
    Draw a mall block at the specified offset.
    If a rectangle touches the block's edge, its outline is removed for seamless merging.
    If store_counter (a mutable [counter]) is provided, each shop is labeled with its unique number.
    """
    tol = 1e-6
    for area in areas:
        edge = 'black'
        if (abs(area.x) < tol or abs(area.y) < tol or
            abs((area.x + area.width) - block_width) < tol or
            abs((area.y + area.height) - block_height) < tol):
            edge = 'none'
        color = (random.random(), random.random(), random.random())
        shop_rect = patches.Rectangle((area.x + offset_x, area.y + offset_y),
                                      area.width, area.height,
                                      edgecolor=edge, facecolor=color, lw=2)
        ax.add_patch(shop_rect)
        # Label the shop if labeling is enabled.
        if store_counter is not None:
            cx = area.x + offset_x + area.width / 2
            cy = area.y + offset_y + area.height / 2
            ax.text(cx, cy, str(store_counter[0]), color='white',
                    weight='bold', ha='center', va='center', fontsize=8)
            store_counter[0] += 1
    for corridor in corridors:
        corridor_rect = patches.Rectangle((corridor.x + offset_x, corridor.y + offset_y),
                                          corridor.width, corridor.height,
                                          edgecolor='none', facecolor='gray', fill=True)
        ax.add_patch(corridor_rect)

# ------------------------------
# Overall Mall Layouts
# ------------------------------
def draw_exterior(ax, canvas_width, canvas_height):
    """
    Draw the exterior of the mall property.
    A light-green grass background with some parking lot patches.
    """
    ax.add_patch(patches.Rectangle((0, 0), canvas_width, canvas_height,
                                   facecolor='lightgreen', edgecolor='none'))
    num_parking = 8
    for _ in range(num_parking):
        pw = random.randint(40, 80)
        ph = random.randint(20, 40)
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            x = random.randint(0, canvas_width - pw)
            y = canvas_height - ph - random.randint(0, 10)
        elif side == "bottom":
            x = random.randint(0, canvas_width - pw)
            y = random.randint(0, 10)
        elif side == "left":
            x = random.randint(0, 10)
            y = random.randint(0, canvas_height - ph)
        else:
            x = canvas_width - pw - random.randint(0, 10)
            y = random.randint(0, canvas_height - ph)
        ax.add_patch(patches.Rectangle((x, y), pw, ph,
                                       facecolor='lightgray', edgecolor='none'))

def draw_grid_layout(ax, rows, cols, block_width, block_height, margin,
                     min_size, max_iterations, corridor_width, label_stores, store_counter):
    """
    Arrange blocks in a grid cluster centered within the canvas.
    """
    cluster_width = cols * block_width
    cluster_height = rows * block_height
    canvas_width = cluster_width + 2 * margin
    canvas_height = cluster_height + 2 * margin
    ax.set_xlim(0, canvas_width)
    ax.set_ylim(0, canvas_height)
    draw_exterior(ax, canvas_width, canvas_height)
    for r in range(rows):
        for c in range(cols):
            offset_x = margin + c * block_width
            offset_y = margin + r * block_height
            areas, corridors = generate_mall_block(block_width, block_height,
                                                   min_size=min_size, 
                                                   max_iterations=max_iterations,
                                                   corridor_width=corridor_width)
            draw_mall_block(ax, areas, corridors, offset_x, offset_y, block_width, block_height,
                            store_counter if label_stores else None)

def draw_line_layout(ax, num_blocks, block_width, block_height, margin,
                     min_size, max_iterations, corridor_width, label_stores, store_counter):
    """
    Arrange blocks in a horizontal line centered vertically.
    """
    cluster_width = num_blocks * block_width
    canvas_width = cluster_width + 2 * margin
    canvas_height = block_height + 2 * margin
    ax.set_xlim(0, canvas_width)
    ax.set_ylim(0, canvas_height)
    draw_exterior(ax, canvas_width, canvas_height)
    y_offset = margin
    for i in range(num_blocks):
        offset_x = margin + i * block_width
        areas, corridors = generate_mall_block(block_width, block_height,
                                               min_size=min_size, 
                                               max_iterations=max_iterations,
                                               corridor_width=corridor_width)
        draw_mall_block(ax, areas, corridors, offset_x, y_offset, block_width, block_height,
                        store_counter if label_stores else None)

def draw_crescent_layout(ax, top_count, bottom_count, vertical_count, block_width, block_height, margin,
                         min_size, max_iterations, corridor_width, label_stores, store_counter):
    """
    Create one contiguous U-shaped (blocky crescent) layout as a grid.
    
    The grid dimensions are:
      - Total rows = vertical_count + 2.
      - Total columns = max(top_count, bottom_count) + 1.
      
    In the grid:
      - The top row (row 0) is filled only in its rightmost top_count cells.
      - The bottom row (last row) is filled only in its rightmost bottom_count cells.
      - Every middle row (rows 1 to vertical_count) is filled only in the rightmost column.
    """
    total_rows = vertical_count + 2
    total_cols = max(top_count, bottom_count) + 1
    canvas_width = margin + total_cols * block_width + margin
    canvas_height = margin + total_rows * block_height + margin
    ax.set_xlim(0, canvas_width)
    ax.set_ylim(0, canvas_height)
    draw_exterior(ax, canvas_width, canvas_height)
    
    # Top row (row 0): fill only the rightmost top_count cells.
    start_col_top = total_cols - top_count
    y_top = margin
    for col in range(start_col_top, total_cols):
        x = margin + col * block_width
        areas, corridors = generate_mall_block(block_width, block_height,
                                               min_size=min_size,
                                               max_iterations=max_iterations,
                                               corridor_width=corridor_width)
        draw_mall_block(ax, areas, corridors, x, y_top, block_width, block_height,
                        store_counter if label_stores else None)
    
    # Bottom row (last row): fill only the rightmost bottom_count cells.
    start_col_bottom = total_cols - bottom_count
    y_bottom = margin + (total_rows - 1) * block_height
    for col in range(start_col_bottom, total_cols):
        x = margin + col * block_width
        areas, corridors = generate_mall_block(block_width, block_height,
                                               min_size=min_size,
                                               max_iterations=max_iterations,
                                               corridor_width=corridor_width)
        draw_mall_block(ax, areas, corridors, x, y_bottom, block_width, block_height,
                        store_counter if label_stores else None)
    
    # Middle rows: for rows 1 to total_rows-2, fill only the rightmost column.
    x_right = margin + (total_cols - 1) * block_width
    for row in range(1, total_rows - 1):
        y = margin + row * block_height
        areas, corridors = generate_mall_block(block_width, block_height,
                                               min_size=min_size,
                                               max_iterations=max_iterations,
                                               corridor_width=corridor_width)
        draw_mall_block(ax, areas, corridors, x_right, y, block_width, block_height,
                        store_counter if label_stores else None)

# ------------------------------
# Shop List Generator
# ------------------------------
def generate_shop_list(total_shops, filename="mall_shops.txt"):
    """
    Generate a text file listing each shop number and a randomly selected shop type.
    """
    shop_types = [
        "Clothing Store", "Electronics", "Bookstore", "Coffee Shop", "Toy Store",
        "Jewelry Boutique", "Cosmetics", "Furniture Outlet", "Sporting Goods",
        "Pharmacy", "Supermarket", "Music Store", "Art Gallery", "Pet Store",
        "Garden Center", "Footwear", "Bakery", "Ice Cream Parlor", "Fast Food",
        "Fine Dining", "Shoe Repair", "Hardware Store", "Craft Supplies", "Stationery",
        "Vintage Shop", "Health Foods", "Mobile Phone Store", "Video Games", "Optical Shop",
        "Luggage & Bags", "Home Decor", "Automotive Accessories", "Kids' Clothing", "Thrift Store",
        "Outdoor Gear", "Gift Shop", "Sunglasses", "Bicycle Shop", "Organic Market",
        "Fitness Apparel", "Cosplay Supplies", "Comic Book Store", "Tea House", "Specialty Foods",
        "Delicatessen", "Travel Agency", "Music Instruments", "Sushi Bar", "Artisan Crafts"
    ]
    with open(filename, "w") as f:
        for shop_number in range(1, total_shops + 1):
            shop_type = random.choice(shop_types)
            f.write(f"Shop {shop_number}: {shop_type}\n")
    print(f"Shop list saved to '{filename}'.")

# ------------------------------
# Interface (Tkinter)
# ------------------------------
def generate_layout():
    try:
        layout_type = layout_var.get()
        rows = int(rows_entry.get())
        cols = int(cols_entry.get())
        num_line = int(num_line_entry.get())
        block_width = int(block_width_entry.get())
        block_height = int(block_height_entry.get())
        margin = int(margin_entry.get())
        min_size = int(min_size_entry.get())
        max_iterations = int(iterations_entry.get())
        corridor_width = int(corridor_entry.get())
        label_stores = label_var.get()
        # Crescent layout specific options.
        cres_top = int(cres_top_entry.get())
        cres_bottom = int(cres_bottom_entry.get())
        cres_vertical = int(cres_vertical_entry.get())
    except Exception as e:
        messagebox.showerror("Invalid Input", f"Please check your entries.\n{e}")
        return

    # Initialize a mutable counter for shop numbering.
    store_counter = [1]

    fig, ax = plt.subplots(figsize=(12, 9))
    plt.axis('off')
    
    if layout_type == "Grid":
        draw_grid_layout(ax, rows, cols, block_width, block_height, margin,
                         min_size, max_iterations, corridor_width, label_stores, store_counter)
    elif layout_type == "Line":
        draw_line_layout(ax, num_line, block_width, block_height, margin,
                         min_size, max_iterations, corridor_width, label_stores, store_counter)
    elif layout_type == "Crescent":
        draw_crescent_layout(ax, cres_top, cres_bottom, cres_vertical, block_width, block_height, margin,
                             min_size, max_iterations, corridor_width, label_stores, store_counter)
    else:
        messagebox.showerror("Error", "Unknown layout type selected.")
        return

    output_filename = "overall_mall_layout.png"
    plt.savefig(output_filename, bbox_inches='tight', pad_inches=0)
    plt.close()
    messagebox.showinfo("Success", f"Mall layout saved as '{output_filename}'.")
    
    # Generate shop list text file if labeling is enabled.
    # store_counter[0] is now one more than the number of shops.
    total_shops = store_counter[0] - 1
    generate_shop_list(total_shops)

# ------------------------------
# Tkinter GUI Setup
# ------------------------------
root = tk.Tk()
root.title("Mall Layout Generator")

mainframe = ttk.Frame(root, padding="10")
mainframe.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

# Layout Options
ttk.Label(mainframe, text="Layout Type:").grid(row=0, column=0, sticky=tk.W)
layout_var = tk.StringVar(value="Grid")
layout_menu = ttk.OptionMenu(mainframe, layout_var, "Grid", "Grid", "Line", "Crescent")
layout_menu.grid(row=0, column=1, sticky=tk.W)

# Grid Layout Options
ttk.Label(mainframe, text="Rows (Grid):").grid(row=1, column=0, sticky=tk.W)
rows_entry = ttk.Entry(mainframe, width=8)
rows_entry.insert(0, "5")
rows_entry.grid(row=1, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Columns (Grid):").grid(row=2, column=0, sticky=tk.W)
cols_entry = ttk.Entry(mainframe, width=8)
cols_entry.insert(0, "8")
cols_entry.grid(row=2, column=1, sticky=tk.W)

# Line Layout Options
ttk.Label(mainframe, text="Number of Blocks (Line):").grid(row=3, column=0, sticky=tk.W)
num_line_entry = ttk.Entry(mainframe, width=8)
num_line_entry.insert(0, "8")
num_line_entry.grid(row=3, column=1, sticky=tk.W)

# Crescent Layout Options
ttk.Label(mainframe, text="Top Row Count (Crescent):").grid(row=4, column=0, sticky=tk.W)
cres_top_entry = ttk.Entry(mainframe, width=8)
cres_top_entry.insert(0, "4")
cres_top_entry.grid(row=4, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Bottom Row Count (Crescent):").grid(row=5, column=0, sticky=tk.W)
cres_bottom_entry = ttk.Entry(mainframe, width=8)
cres_bottom_entry.insert(0, "4")
cres_bottom_entry.grid(row=5, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Vertical Count (Crescent):").grid(row=6, column=0, sticky=tk.W)
cres_vertical_entry = ttk.Entry(mainframe, width=8)
cres_vertical_entry.insert(0, "2")
cres_vertical_entry.grid(row=6, column=1, sticky=tk.W)

# Common Options for all layouts
ttk.Label(mainframe, text="Block Width:").grid(row=7, column=0, sticky=tk.W)
block_width_entry = ttk.Entry(mainframe, width=8)
block_width_entry.insert(0, "200")
block_width_entry.grid(row=7, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Block Height:").grid(row=8, column=0, sticky=tk.W)
block_height_entry = ttk.Entry(mainframe, width=8)
block_height_entry.insert(0, "150")
block_height_entry.grid(row=8, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Margin (Exterior):").grid(row=9, column=0, sticky=tk.W)
margin_entry = ttk.Entry(mainframe, width=8)
margin_entry.insert(0, "100")
margin_entry.grid(row=9, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Minimum Shop Size:").grid(row=10, column=0, sticky=tk.W)
min_size_entry = ttk.Entry(mainframe, width=8)
min_size_entry.insert(0, "30")
min_size_entry.grid(row=10, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Max Iterations (BSP):").grid(row=11, column=0, sticky=tk.W)
iterations_entry = ttk.Entry(mainframe, width=8)
iterations_entry.insert(0, "6")
iterations_entry.grid(row=11, column=1, sticky=tk.W)

ttk.Label(mainframe, text="Corridor Width:").grid(row=12, column=0, sticky=tk.W)
corridor_entry = ttk.Entry(mainframe, width=8)
corridor_entry.insert(0, "10")
corridor_entry.grid(row=12, column=1, sticky=tk.W)

# Option to label stores.
label_var = tk.BooleanVar(value=False)
ttk.Checkbutton(mainframe, text="Label Stores", variable=label_var).grid(row=13, column=0, columnspan=2, sticky=tk.W)

generate_button = ttk.Button(mainframe, text="Generate Mall Layout", command=generate_layout)
generate_button.grid(row=14, column=0, columnspan=2, pady=10)

root.mainloop()
