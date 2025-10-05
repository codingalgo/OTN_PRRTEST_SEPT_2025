# connection_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import re

try:
    import serial
    import serial.tools.list_ports
except Exception:
    serial = None

_ansi_re = re.compile(r'\x1B[@-_][0-?]*[ -/]*[@-~]')

def sanitize_line(s: str) -> str:
    if s is None:
        return ""
    if not isinstance(s, str):
        try:
            s = str(s)
        except Exception:
            s = ""
    s = _ansi_re.sub('', s)
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    s = ''.join(ch for ch in s if ch == '\n' or ch == '\t' or (0x20 <= ord(ch) <= 0x7E) or ord(ch) > 0x7F)
    return s.strip('\n')

class ConnectionTab:
    def __init__(self, notebook):
        self.frame = ttk.Frame(notebook)
        self.serial_conn = None

        # Shared queues/buffers for RunTab
        self.shared_queue = queue.Queue()
        self.history = []
        self.history_lock = threading.Lock()

        self.reader_thread = None
        self.stop_reader = False

        # UI
        ttk.Label(self.frame, text="Select Port:").pack(pady=5)
        self.port_var = tk.StringVar()
        self.port_dropdown = ttk.Combobox(self.frame, textvariable=self.port_var, width=32, state="readonly")
        self._refresh_ports()
        self.port_dropdown.pack(pady=5)

        ttk.Label(self.frame, text="Baudrate:").pack(pady=5)
        self.baud_var = tk.StringVar(value="115200")
        self.baud_dropdown = ttk.Combobox(
            self.frame,
            textvariable=self.baud_var,
            width=12,
            state="readonly",
            values=["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"]
        )
        self.baud_dropdown.pack(pady=5)

        self.connect_button = ttk.Button(self.frame, text="Connect", command=self.connect)
        self.connect_button.pack(pady=5)
        self.disconnect_button = ttk.Button(self.frame, text="Disconnect", command=self.disconnect, state="disabled")
        self.disconnect_button.pack(pady=5)

        self.status_label = ttk.Label(self.frame, text="Status: Not connected", foreground="red")
        self.status_label.pack(pady=5)

    def _refresh_ports(self):
        ports = []
        if serial:
            try:
                ports = [p.device for p in serial.tools.list_ports.comports()]
            except Exception:
                ports = []
        self.port_dropdown["values"] = ports or ["No ports found"]
        if ports:
            self.port_dropdown.current(0)
        else:
            self.port_var.set("No ports found")

    def connect(self):
        if not serial:
            messagebox.showerror("Missing dependency", "pyserial not installed (pip install pyserial)")
            return
        selected = self.port_var.get()
        if selected == "No ports found" or not selected:
            messagebox.showerror("No Ports", "No serial ports detected.")
            return
        try:
            baud = int(self.baud_var.get())
            self.serial_conn = serial.Serial(selected, baudrate=baud, timeout=1)
            self.status_label.config(text=f"Status: Connected to {selected} @ {baud}", foreground="green")
            self.connect_button["state"] = "disabled"
            self.disconnect_button["state"] = "normal"

            # Start reader thread
            self.stop_reader = False
            self.reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
            self.reader_thread.start()
        except Exception as e:
            self.serial_conn = None
            messagebox.showerror("Connection Failed", str(e))

    def _reader_loop(self):
        while not self.stop_reader:
            try:
                if not self.serial_conn or not self.serial_conn.is_open:
                    import time; time.sleep(0.2)
                    continue
                raw = self.serial_conn.readline()
                if not raw:
                    continue
                try:
                    line = raw.decode(errors="ignore")
                except Exception:
                    line = str(raw)
                clean = sanitize_line(line)
                if not clean:
                    continue
                with self.history_lock:
                    self.history.append(clean)
                self.shared_queue.put(clean)
            except Exception:
                import time; time.sleep(0.1)
                continue

    def disconnect(self):
        self.stop_reader = True
        try:
            if self.reader_thread and self.reader_thread.is_alive():
                self.reader_thread.join(timeout=0.2)
        except Exception:
            pass
        if self.serial_conn and self.serial_conn.is_open:
            try:
                self.serial_conn.close()
            except Exception:
                pass
        self.serial_conn = None
        self.status_label.config(text="Status: Not connected", foreground="red")
        self.connect_button["state"] = "normal"
        self.disconnect_button["state"] = "disabled"
