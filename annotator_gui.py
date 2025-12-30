import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import json
import os

class OpenPoseAnnotator:
    # BODY_25 Keypoints
    BODY_25 = {
        "keypoints": [
            "Nose", "Neck", "RShoulder", "RElbow", "RWrist", "LShoulder", 
            "LElbow", "LWrist", "MidHip", "RHip", "RKnee", "RAnkle", 
            "LHip", "LKnee", "LAnkle", "REye", "LEye", "REar", "LEar", 
            "LBigToe", "LSmallToe", "LHeel", "RBigToe", "RSmallToe", "RHeel"
        ],
        "connections": [
            (0, 1), (1, 2), (2, 3), (3, 4), (1, 5), (5, 6), (6, 7), 
            (1, 8), (8, 9), (9, 10), (10, 11), (8, 12), (12, 13), (13, 14), 
            (0, 15), (15, 17), (0, 16), (16, 18), 
            (14, 19), (19, 20), (14, 21), 
            (11, 22), (22, 23), (11, 24)
        ],
        "colors": [
            (255, 0, 85), (255, 0, 0), (255, 85, 0), (255, 170, 0), 
            (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), 
            (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), 
            (0, 85, 255), (0, 0, 255), (255, 0, 0), (170, 0, 255), 
            (255, 0, 255), (255, 0, 170), (255, 0, 85), (255, 0, 85),
            (255, 0, 85), (255, 0, 85), (255, 0, 85), (255, 0, 85)
        ],
        "point_colors": None # None implies all white
    }

    # COCO-18 Format
    COCO_18 = {
        "keypoints": [
             "Nose", "Neck", "RShoulder", "RElbow", "RWrist", "LShoulder", 
             "LElbow", "LWrist", "RHip", "RKnee", "RAnkle", "LHip", 
             "LKnee", "LAnkle", "REye", "LEye", "REar", "LEar"
        ],
        "connections": [
            (1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), 
            (1, 11), (11, 12), (12, 13), (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)
        ],
        # Colors for bones (RGBA with 70% opacity -> 179 alpha)
        # Using full brightness RGB from user list + 179 alpha
        "colors": [
             (255, 0, 0, 179),    # 1,2 RShoulderblade
             (255, 85, 0, 179),   # 1,5 LShoulderblade
             (255, 170, 0, 179),  # 2,3 RArm
             (255, 255, 0, 179),  # 3,4 RForearm
             (170, 255, 0, 179),  # 5,6 LArm
             (85, 255, 0, 179),   # 6,7 LForearm
             (0, 255, 0, 179),    # 1,8 RTorso
             (0, 255, 85, 179),   # 8,9 RUpperLeg
             (0, 255, 170, 179),  # 9,10 RLowerLeg
             (0, 255, 255, 179),  # 1,11 LTorso
             (0, 170, 255, 179),  # 11,12 LUpperLeg
             (0, 85, 255, 179),   # 12,13 LLowerLeg
             (0, 0, 255, 179),    # 1,0 Head
             (255, 0, 170, 179),  # 0,14 REyebrow
             (170, 0, 255, 179),  # 14,16 LEyebrow
             (255, 0, 255, 179),  # 0,15 REar
             (85, 0, 255, 179)    # 15,17 LEar
        ],
        # Per-point colors (RGB)
        "point_colors": [
            (255, 0, 85),   # 0 nose
            (255, 0, 0),    # 1 neck
            (255, 85, 0),   # 2 RShoulder
            (255, 170, 0),  # 3 RElbow
            (255, 255, 0),  # 4 RWrist
            (170, 255, 0),  # 5 LShoulder
            (85, 255, 0),   # 6 LElbow
            (0, 255, 0),    # 7 LWrist
            (0, 255, 85),   # 8 RHip
            (0, 255, 170),  # 9 RKnee
            (0, 255, 255),  # 10 RAnkle
            (0, 170, 255),  # 11 LHip
            (0, 85, 255),   # 12 LKnee
            (0, 0, 255),    # 13 LAnkle
            (255, 0, 170),  # 14 REye
            (170, 0, 255),  # 15 LEye
            (255, 0, 255),  # 16 REar
            (85, 0, 255)    # 17 LEar
        ]
    }
    
    FORMATS = {
        "BODY_25": BODY_25,
        "COCO_18": COCO_18
    }

    def __init__(self, master):
        self.master = master
        self.current_format_name = "COCO_18"
        self.update_format_data()

        self.current_point_index = 0
        self.points = {}  # Format: {index: (x, y, confidence)}
        self.image = None
        self.photo = None
        self.original_image_width = 0
        self.original_image_height = 0
        self.image_path = ""
        
        # View transformations
        self.zoom_level = 1.0
        self.pan_x = 0
        self.pan_y = 0
        self.canvas_width = 1
        self.canvas_height = 1

        # Dragging state
        self.dragging_point_index = None
        self.is_panning = False
        self.pan_start_x = 0
        self.pan_start_y = 0

        # UI Setup
        self._setup_ui()
        
    def update_format_data(self):
        data = self.FORMATS[self.current_format_name]
        self.KEYPOINTS = data["keypoints"]
        self.CONNECTIONS = data["connections"]
        self.COLORS = data["colors"]
        self.POINT_COLORS = data["point_colors"]
        
    def _setup_ui(self):
        # Top Control Panel
        self.controls_frame = tk.Frame(self.master)
        self.controls_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        self.btn_load = tk.Button(self.controls_frame, text="Load Image", command=self.load_image)
        self.btn_load.pack(side=tk.LEFT, padx=5)

        self.btn_load_json = tk.Button(self.controls_frame, text="Load JSON", command=self.load_json)
        self.btn_load_json.pack(side=tk.LEFT, padx=5)

        # Format Selector
        self.format_var = tk.StringVar(value=self.current_format_name)
        self.opt_format = tk.OptionMenu(self.controls_frame, self.format_var, *self.FORMATS.keys(), command=self.change_format)
        self.opt_format.pack(side=tk.LEFT, padx=5)

        self.btn_skip = tk.Button(self.controls_frame, text="Skip (Space)", command=self.skip_point, state=tk.DISABLED)
        self.btn_skip.pack(side=tk.LEFT, padx=5)
        
        self.btn_undo = tk.Button(self.controls_frame, text="Undo (Ctrl+Z)", command=self.undo_point, state=tk.DISABLED)
        self.btn_undo.pack(side=tk.LEFT, padx=5)

        self.btn_save = tk.Button(self.controls_frame, text="Save JSON", command=self.save_json, state=tk.DISABLED)
        self.btn_save.pack(side=tk.LEFT, padx=5)

        self.btn_save_mask = tk.Button(self.controls_frame, text="Save Mask", command=self.save_mask, state=tk.DISABLED)
        self.btn_save_mask.pack(side=tk.LEFT, padx=5)
        
        self.btn_reset = tk.Button(self.controls_frame, text="Reset", command=self.reset_annotations, state=tk.DISABLED)
        self.btn_reset.pack(side=tk.LEFT, padx=5)

        self.lbl_instruction = tk.Label(self.controls_frame, text="Load an image to start.", font=("Arial", 14, "bold"), fg="blue")
        self.lbl_instruction.pack(side=tk.LEFT, padx=20)

        # Main Canvas
        self.canvas_frame = tk.Frame(self.master)
        self.canvas_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Events
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<B1-Motion>", self.on_left_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_left_release)
        
        self.canvas.bind("<Button-3>", self.on_right_click)
        self.canvas.bind("<B3-Motion>", self.on_right_drag)
        self.canvas.bind("<ButtonRelease-3>", self.on_right_release)
        # Windows mouse wheel
        self.canvas.bind("<MouseWheel>", self.on_zoom) 
        # Linux mouse wheel
        self.canvas.bind("<Button-4>", self.on_zoom)
        self.canvas.bind("<Button-5>", self.on_zoom)

        self.master.bind("<Configure>", self.on_resize)
        self.master.bind("<space>", lambda event: self.skip_point())
        self.master.bind("<Control-z>", lambda event: self.undo_point())

    def change_format(self, new_format):
        if new_format != self.current_format_name:
            if self.points and messagebox.askyesno("Confirm", "Changing format will clear current annotations. Continue?"):
                self.current_format_name = new_format
                self.update_format_data()
                self.reset_annotations()
            elif not self.points:
                self.current_format_name = new_format
                self.update_format_data()
                self.reset_annotations()
            else:
                self.format_var.set(self.current_format_name) # Revert selection

    def update_instruction(self):
        if self.current_point_index < len(self.KEYPOINTS):
            kp_name = self.KEYPOINTS[self.current_point_index]
            self.lbl_instruction.config(text=f"Click: {kp_name} ({self.current_point_index + 1}/{len(self.KEYPOINTS)})")
            self.btn_skip.config(state=tk.NORMAL)
        else:
            self.lbl_instruction.config(text="Done! Drag to edit. Press Save.")
            self.btn_skip.config(state=tk.DISABLED)

        if self.current_point_index > 0:
            self.btn_undo.config(state=tk.NORMAL)
        else:
            self.btn_undo.config(state=tk.DISABLED)

    # --- Coordinate Transformations ---
    def img_to_canvas(self, x_img, y_img):
        x_can = (x_img * self.zoom_level) + self.pan_x
        y_can = (y_img * self.zoom_level) + self.pan_y
        return x_can, y_can

    def canvas_to_img(self, x_can, y_can):
        x_img = (x_can - self.pan_x) / self.zoom_level
        y_img = (y_can - self.pan_y) / self.zoom_level
        return x_img, y_img

    # --- Loading & File Ops ---
    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if not file_path:
            return
        
        self.image_path = file_path
        self.image = Image.open(file_path).convert("RGBA") # Ensure RGBA for composition
        self.original_image_width, self.original_image_height = self.image.size
        
        self.reset_annotations()
        self.reset_view()

        self.btn_save.config(state=tk.NORMAL)
        self.btn_save_mask.config(state=tk.NORMAL)
        self.btn_reset.config(state=tk.NORMAL)
        self.btn_load_json.config(state=tk.NORMAL)
        
        self.display_image()
        self.update_instruction()

    def load_json(self):
        if not self.image:
             messagebox.showwarning("Warning", "Please load an image first to ensure dimensions match.")
             return

        file_path = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if not file_path:
            return
            
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Simple parser for OpenPose-like JSON
            # Expecting {"people": [{"pose_keypoints_2d": [...]}]}
            people = data.get("people", [])
            if not people:
                raise ValueError("No people found in JSON")
                
            kp = people[0].get("pose_keypoints_2d", [])
            if not kp:
                raise ValueError("No pose_keypoints_2d found")
                
            self.points = {}
            # Format is x, y, c, x, y, c...
            for i in range(0, len(kp), 3):
                idx = i // 3
                if idx >= len(self.KEYPOINTS):
                    break
                x, y, c = kp[i], kp[i+1], kp[i+2]
                if x == 0 and y == 0 and c == 0:
                     # Treat as missing
                     self.points[idx] = (0, 0, 0.0)
                else:
                     self.points[idx] = (x, y, c if c > 0 else 1.0)
            
            # Set to complete state
            self.current_point_index = len(self.KEYPOINTS)
            self.display_image()
            self.update_instruction()
            messagebox.showinfo("Success", "Loaded annotations.")

        except Exception as e:
             messagebox.showerror("Error", f"Failed to load JSON: {str(e)}")

    def reset_view(self):
        self.canvas.update() 
        self.canvas_width = self.canvas.winfo_width()
        self.canvas_height = self.canvas.winfo_height()
        
        if self.canvas_width <= 1: self.canvas_width = 800
        if self.canvas_height <= 1: self.canvas_height = 600

        # Fit image to screen
        if self.original_image_width > 0:
            scale_w = self.canvas_width / self.original_image_width
            scale_h = self.canvas_height / self.original_image_height
            self.zoom_level = min(scale_w, scale_h) * 0.9 # 90% fit
            
            # Center it
            scaled_w = self.original_image_width * self.zoom_level
            scaled_h = self.original_image_height * self.zoom_level
            self.pan_x = (self.canvas_width - scaled_w) / 2
            self.pan_y = (self.canvas_height - scaled_h) / 2
        else:
            self.zoom_level = 1.0
            self.pan_x = 0
            self.pan_y = 0

    def reset_annotations(self):
        self.points = {}
        self.current_point_index = 0
        self.update_instruction()
        self.display_image()

    # --- Interaction Events ---
    def on_left_click(self, event):
        if not self.image: return
        x_img, y_img = self.canvas_to_img(event.x, event.y)
        
        # If complete, we might be selecting a point to move
        if self.current_point_index >= len(self.KEYPOINTS):
            # Check proximity to existing visible points
            threshold = 10 / self.zoom_level # visual threshold
            closest_idx = -1
            min_dist = float('inf')
            
            for idx, pt in self.points.items():
                if pt[2] > 0: # Visible
                    dist = ((pt[0] - x_img)**2 + (pt[1] - y_img)**2)**0.5
                    if dist < min_dist:
                        min_dist = dist
                        closest_idx = idx
            
            if closest_idx != -1 and min_dist < threshold:
                self.dragging_point_index = closest_idx
                return
        
        # Normal annotation mode
        if self.current_point_index < len(self.KEYPOINTS):
            # Allow points outside bounds
            self.points[self.current_point_index] = (x_img, y_img, 1.0)
            self.current_point_index += 1
            self.display_image()
            self.update_instruction()

    def on_left_drag(self, event):
        if self.dragging_point_index is not None:
             x_img, y_img = self.canvas_to_img(event.x, event.y)
             # Update position
             c = self.points[self.dragging_point_index][2]
             self.points[self.dragging_point_index] = (x_img, y_img, c)
             self.display_image()

    def on_left_release(self, event):
        self.dragging_point_index = None

    def on_right_click(self, event):
        self.is_panning = True
        self.pan_start_x = event.x
        self.pan_start_y = event.y

    def on_right_drag(self, event):
        if self.is_panning:
            dx = event.x - self.pan_start_x
            dy = event.y - self.pan_start_y
            self.pan_x += dx
            self.pan_y += dy
            self.pan_start_x = event.x
            self.pan_start_y = event.y
            self.display_image()

    def on_right_release(self, event):
        self.is_panning = False

    def on_zoom(self, event):
        if not self.image: return
        
        # Determine scroll direction
        if event.num == 5 or event.delta < 0:
            factor = 0.9
        else:
            factor = 1.1

        # Zoom focused on mouse pointer
        x_mouse = self.canvas.canvasx(event.x)
        y_mouse = self.canvas.canvasy(event.y)
        
        x_img_before, y_img_before = self.canvas_to_img(x_mouse, y_mouse)
        
        self.zoom_level *= factor
        
        # Adjust pan to keep mouse over same image point
        self.pan_x = x_mouse - (x_img_before * self.zoom_level)
        self.pan_y = y_mouse - (y_img_before * self.zoom_level)
        
        self.display_image()

    def on_resize(self, event):
        self.canvas_width = event.width
        self.canvas_height = event.height
        if self.image:
             if self.photo is None: # First load or aggressive resize
                 self.reset_view()
                 self.display_image()

    def skip_point(self, event=None):
        if not self.image or self.current_point_index >= len(self.KEYPOINTS):
            return
            
        self.points[self.current_point_index] = (0, 0, 0.0) 
        self.current_point_index += 1
        self.display_image()
        self.update_instruction()

    def undo_point(self, event=None):
        if self.current_point_index > 0:
            self.current_point_index -= 1
            if self.current_point_index in self.points:
                del self.points[self.current_point_index]
            self.display_image()
            self.update_instruction()

    # --- Drawing with Opacity ---
    def display_image(self):
        if not self.image:
            return
            
        # Calculate displayed size
        disp_w = int(self.original_image_width * self.zoom_level)
        disp_h = int(self.original_image_height * self.zoom_level)
        
        if disp_w <= 0 or disp_h <= 0: return

        # Resize base image
        try:
            resized_base = self.image.resize((disp_w, disp_h), Image.Resampling.BILINEAR)
        except Exception:
            return

        # Create transparent annotation layer
        annotation_layer = Image.new("RGBA", (disp_w, disp_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(annotation_layer, "RGBA")
        
        # Draw connections (bones) with 70% opacity
        line_width = max(1, int(2 * self.zoom_level))
        
        for i, (p1_idx, p2_idx) in enumerate(self.CONNECTIONS):
            if p1_idx in self.points and p2_idx in self.points:
                pt1 = self.points[p1_idx]
                pt2 = self.points[p2_idx]
                
                if pt1[2] > 0 and pt2[2] > 0:
                    # Transform to canvas coords (without pan, as we are drawing on the resized image)
                    # Coordinates on the annotation layer are relative to the image top-left
                    x1 = pt1[0] * self.zoom_level
                    y1 = pt1[1] * self.zoom_level
                    x2 = pt2[0] * self.zoom_level
                    y2 = pt2[1] * self.zoom_level
                    
                    base_color = self.COLORS[i % len(self.COLORS)]
                    # If base_color is RGB (len 3), add alpha 179 (~70%). If already RGBA, use it.
                    if len(base_color) == 3:
                        color = base_color + (179,)
                    else:
                        color = base_color
                        
                    draw.line([x1, y1, x2, y2], fill=color, width=line_width)

        # Draw points
        r = max(2, int(2 * self.zoom_level)) # Half size for display
        for idx, pt in self.points.items():
            if pt[2] > 0:
                x = pt[0] * self.zoom_level
                y = pt[1] * self.zoom_level
                
                # Determine color for display
                # For editing/display, maybe stick to useful logic (green=last, cyan=drag)
                # Or use the format color?
                # User asked to "Update Point Rendering (Size/Color per format)"
                # But typically for interactive editing, highlighting active/last points is useful.
                # However, opacity fix and format colors were requested for OUTPUT (Mask).
                # But user said "points in the output images... Make them half as big...". 
                # They likely want the mask output fixed. 
                # But "Update Point Rendering" implies display too?
                # Let's use format colors for display too if available, but OVERRIDE for active interaction
                
                fill_color = (255, 255, 255, 255) # Default white
                if self.POINT_COLORS:
                    c = self.POINT_COLORS[idx % len(self.POINT_COLORS)]
                    fill_color = c + (255,) # Opaque
                
                # Overrides for interaction
                if idx == self.current_point_index - 1: fill_color = (0, 255, 0, 255) # Green
                if self.dragging_point_index == idx: fill_color = (0, 255, 255, 255) # Cyan
                
                draw.ellipse([x-r, y-r, x+r, y+r], fill=fill_color, outline=(0,0,0,255))

        # Composite
        combined = Image.alpha_composite(resized_base, annotation_layer)
        
        self.canvas.delete("all")
        self.photo = ImageTk.PhotoImage(combined)
        self.canvas.create_image(self.pan_x, self.pan_y, anchor=tk.NW, image=self.photo)
        
        # Text overlay
        for idx, pt in self.points.items():
            if pt[2] > 0:
                x_can = pt[0] * self.zoom_level + self.pan_x
                y_can = pt[1] * self.zoom_level + self.pan_y
                self.canvas.create_text(x_can, y_can-10, text=str(idx), fill="white", font=("Arial", 8))

    def save_json(self):
        if not self.image: return
        save_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
        if not save_path: return
            
        keypoints_list = []
        for i in range(len(self.KEYPOINTS)):
            if i in self.points:
                x, y, c = self.points[i]
                keypoints_list.extend([x, y, c])
            else:
                keypoints_list.extend([0, 0, 0])
                
        data = {"version": 1.3, "people": [{"person_id": [-1], "pose_keypoints_2d": keypoints_list}]}
        
        try:
            with open(save_path, 'w') as f:
                json.dump(data, f, indent=4)
            messagebox.showinfo("Success", f"Saved to {os.path.basename(save_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def save_mask(self):
        if not self.image: return
        save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Images", "*.png")])
        if not save_path: return

        # Transparent layer on black
        # User wants overlapping transparency. 
        # So we start with black background, but we need to alpha composite the lines ONTO it?
        # If we draw lines with alpha on a black RGB image, PIL mixes them with black.
        # But if we draw them on a transparent layer and then mix with black, same result.
        # Wait, if two lines overlap, we want their colors to mix.
        # ImageDraw with RGBA handles this mixing if drawing on RGBA.
        
        # Method:
        # 1. Create black RGBA background
        # 2. Draw lines with alpha on it.
        # 3. Convert to RGB to save (PNG supports RGBA but user likely wants just the visual result).
        # OR:
        # 1. Create transparent RGBA
        # 2. Draw lines
        # 3. Composite over Black
        
        mask = Image.new("RGBA", (self.original_image_width, self.original_image_height), (0, 0, 0, 255))
        # Wait, masking usually implies the background is black (0,0,0).
        # If we draw semi-transparent lines, they will blend with black.
        
        draw = ImageDraw.Draw(mask, "RGBA")
        line_width = max(1, int((self.original_image_width + self.original_image_height) / 300))
        
        for i, (p1_idx, p2_idx) in enumerate(self.CONNECTIONS):
            if p1_idx in self.points and p2_idx in self.points:
                pt1 = self.points[p1_idx]
                pt2 = self.points[p2_idx]
                if pt1[2] > 0 and pt2[2] > 0:
                    base_color = self.COLORS[i % len(self.COLORS)]
                    if len(base_color) == 3:
                         color = base_color + (179,)
                    else:
                         color = base_color
                    
                    draw.line([pt1[0], pt1[1], pt2[0], pt2[1]], fill=color, width=line_width)

        # Draw points
        # "Make them half as big" -> half of whatever point_radius was
        # Previous radius relative to line_width * 1.5. So 0.75?
        point_radius = max(1, int(line_width * 0.75))
        
        for idx, pt in self.points.items():
            if pt[2] > 0:
                fill_color = (255, 255, 255, 255) # Default
                if self.POINT_COLORS:
                    c = self.POINT_COLORS[idx % len(self.POINT_COLORS)]
                    fill_color = c + (255,)
                    
                draw.ellipse((pt[0]-point_radius, pt[1]-point_radius, pt[0]+point_radius, pt[1]+point_radius), fill=fill_color)

        try:
            mask.save(save_path)
            messagebox.showinfo("Success", f"Mask saved to {os.path.basename(save_path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save mask: {str(e)}")
