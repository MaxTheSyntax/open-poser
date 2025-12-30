import tkinter as tk
from annotator_gui import OpenPoseAnnotator

def main():
    root = tk.Tk()
    root.title("OpenPose Annotator")
    root.geometry("1024x768")
    
    app = OpenPoseAnnotator(root)
    
    root.mainloop()

if __name__ == "__main__":
    main()
