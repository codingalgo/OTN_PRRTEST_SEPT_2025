# main.py
import tkinter as tk
from tkinter import ttk
from connection_tab import ConnectionTab
from editor_tab import EditorTab
from run_tab import RunTab

def main():
    root = tk.Tk()
    root.title("Test Tool - Baseline v4.3")
    root.geometry("1200x800")

    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)

    connection = ConnectionTab(nb)
    nb.add(connection.frame, text="Connection")

    editor = EditorTab(nb)
    nb.add(editor.frame, text="Editor")

    run = RunTab(nb, editor, connection)
    nb.add(run.frame, text="Run & Export")

    root.mainloop()

if __name__ == "__main__":
    main()
