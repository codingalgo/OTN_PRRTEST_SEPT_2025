# editor_tab.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json

DEFAULT_ROW = {
    "command_name": "New Command",
    "command": "",
    "expected": "",
    "negative": "",
    "wait_till": "2",
    "print_after": "",
    "message": "",
    "retries": "1",
    "n_chars": "50"
}

class EditorTab:
    def __init__(self, notebook):
        self.frame = ttk.Frame(notebook)
        self.data = []

        ctrl = ttk.Frame(self.frame)
        ctrl.pack(fill="x", pady=4)
        ttk.Button(ctrl, text="Load JSON", command=self.load_json).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Save JSON", command=self.save_json).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Add Row", command=self.add_row).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Duplicate Row", command=self.duplicate_selected).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Delete Row", command=self.delete_selected).pack(side="left", padx=4)

        cols = ("command_name","command","expected","negative","wait_till","print_after","message","retries","n_chars")
        self.tree = ttk.Treeview(self.frame, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140)
        self.tree.pack(fill="both", expand=True, padx=4, pady=4)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.tree.bind("<ButtonPress-1>", self._on_button_press, True)
        self.tree.bind("<B1-Motion>", self._on_motion, True)
        self.tree.bind("<ButtonRelease-1>", self._on_button_release, True)
        self._dragging_item = None
        self._dragging_index = None
        self._last_highlight = None

        self.tree.tag_configure("dragging", background="#cfe8ff")
        self.tree.tag_configure("drop_target", background="#ffd8a8")

        self.edit_vars = {k: tk.StringVar() for k in DEFAULT_ROW.keys()}
        edit_frame = ttk.LabelFrame(self.frame, text="Edit Row")
        edit_frame.pack(fill="x", padx=4, pady=4)
        
        # Row 0: command_name (full width)
        ttk.Label(edit_frame, text="command_name").grid(row=0, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["command_name"], width=80).grid(row=0, column=1, columnspan=5, padx=4, pady=2, sticky="ew")
        
        # Row 1: command (full width)
        ttk.Label(edit_frame, text="command").grid(row=1, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["command"], width=80).grid(row=1, column=1, columnspan=5, padx=4, pady=2, sticky="ew")
        
        # Row 2: expected | negative
        ttk.Label(edit_frame, text="expected").grid(row=2, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["expected"], width=35).grid(row=2, column=1, padx=4, pady=2, sticky="w")
        ttk.Label(edit_frame, text="negative").grid(row=2, column=2, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["negative"], width=30).grid(row=2, column=3, padx=4, pady=2, sticky="w")
        
        # Row 3: wait_till | print_after | retries | n_chars
        ttk.Label(edit_frame, text="wait_till").grid(row=3, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["wait_till"], width=8).grid(row=3, column=1, padx=4, pady=2, sticky="w")
        ttk.Label(edit_frame, text="print_after").grid(row=3, column=2, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["print_after"], width=20).grid(row=3, column=3, padx=4, pady=2, sticky="w")
        ttk.Label(edit_frame, text="retries").grid(row=3, column=4, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["retries"], width=6).grid(row=3, column=5, padx=4, pady=2, sticky="w")
        
        # Row 4: message | n_chars
        ttk.Label(edit_frame, text="message").grid(row=4, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["message"], width=50).grid(row=4, column=1, columnspan=3, padx=4, pady=2, sticky="ew")
        ttk.Label(edit_frame, text="n_chars").grid(row=4, column=4, sticky="w", padx=4, pady=2)
        ttk.Entry(edit_frame, textvariable=self.edit_vars["n_chars"], width=6).grid(row=4, column=5, padx=4, pady=2, sticky="w")
        
        # Buttons
        ttk.Button(edit_frame, text="Apply", command=self.apply_edit).grid(row=5, column=0, columnspan=2, pady=6, padx=4, sticky="w")
        ttk.Button(edit_frame, text="Clear", command=self.clear_edit).grid(row=5, column=2, columnspan=2, pady=6, padx=4, sticky="w")

    def refresh_table(self):
        sel_idx = None
        sel = self.tree.selection()
        if sel:
            sel_idx = self.tree.index(sel[0])
        for r in self.tree.get_children():
            self.tree.delete(r)
        for item in self.data:
            values = [item.get(k, "") for k in self.edit_vars.keys()]
            self.tree.insert("", "end", values=values)
        if sel_idx is not None and sel_idx < len(self.tree.get_children()):
            iid = self.tree.get_children()[sel_idx]
            self.tree.selection_set(iid)

    def add_row(self):
        new = DEFAULT_ROW.copy()
        self.data.append(new)
        self.refresh_table()

    def duplicate_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a row to duplicate.")
            return
        vals = self.tree.item(sel[0], "values")
        new = {k: vals[i] for i, k in enumerate(self.edit_vars.keys())}
        self.data.append(new)
        self.refresh_table()

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a row to delete.")
            return
        index = self.tree.index(sel[0])
        del self.data[index]
        self.refresh_table()
        self.clear_edit()

    def on_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        index = self.tree.index(sel[0])
        row = self.data[index]
        for k in self.edit_vars:
            self.edit_vars[k].set(row.get(k, ""))

    def apply_edit(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a row to apply changes.")
            return
        index = self.tree.index(sel[0])
        for k in self.edit_vars:
            self.data[index][k] = self.edit_vars[k].get()
        self.refresh_table()

    def clear_edit(self):
        for k in self.edit_vars:
            self.edit_vars[k].set("")

    def load_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files","*.json"),("All files","*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                arr = json.load(f)
            if isinstance(arr, list):
                for i, item in enumerate(arr):
                    for k in DEFAULT_ROW:
                        if k not in item:
                            item[k] = DEFAULT_ROW[k]
                self.data = arr
            else:
                messagebox.showerror("Format", "JSON must be a list of command objects.")
                return
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def save_json(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files","*.json")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
            messagebox.showinfo("Saved", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    def _on_button_press(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        self._dragging_item = iid
        self._dragging_index = self.tree.index(iid)
        self._set_item_tag(iid, "dragging")

    def _on_motion(self, event):
        if not self._dragging_item:
            return
        target = self.tree.identify_row(event.y)
        if self._last_highlight and self._last_highlight != self._dragging_item:
            self._clear_item_tag(self._last_highlight, "drop_target")
            self._last_highlight = None
        if target and target != self._dragging_item:
            self._set_item_tag(target, "drop_target")
            self._last_highlight = target

    def _on_button_release(self, event):
        if not self._dragging_item:
            return
        target = self.tree.identify_row(event.y)
        src_index = self._dragging_index
        self._clear_item_tag(self._dragging_item, "dragging")
        if self._last_highlight:
            self._clear_item_tag(self._last_highlight, "drop_target")
            self._last_highlight = None
        if not target or src_index is None:
            self._dragging_item = None
            self._dragging_index = None
            return
        dst_index = self.tree.index(target)
        bbox = self.tree.bbox(target)
        if bbox:
            _, y0, _, h = bbox
            mid = y0 + h/2
            if event.y > mid:
                dst_index += 1
        if src_index != dst_index and 0 <= src_index < len(self.data):
            item = self.data.pop(src_index)
            if src_index < dst_index:
                dst_index -= 1
            if dst_index < 0:
                dst_index = 0
            if dst_index > len(self.data):
                dst_index = len(self.data)
            self.data.insert(dst_index, item)
        self.refresh_table()
        self._dragging_item = None
        self._dragging_index = None

    def _set_item_tag(self, iid, tag):
        current_tags = list(self.tree.item(iid, "tags"))
        if tag not in current_tags:
            current_tags.append(tag)
        self.tree.item(iid, tags=current_tags)

    def _clear_item_tag(self, iid, tag):
        current_tags = list(self.tree.item(iid, "tags"))
        if tag in current_tags:
            current_tags.remove(tag)
        self.tree.item(iid, tags=current_tags)
