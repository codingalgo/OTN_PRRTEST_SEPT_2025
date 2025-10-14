# run_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading, time, queue
from export_utils import export_to_html

try:
    from connection_tab import sanitize_line
except Exception:
    def sanitize_line(s): return s or ""

class RunTab:
    POLL_MS = 100

    def __init__(self, notebook, editor_tab, connection_tab):
        self.frame = ttk.Frame(notebook)
        self.editor_tab = editor_tab
        self.connection_tab = connection_tab

        self.running = False
        self.stop_flag = False
        self.results = []
        self.pattern_matches = []
        self.iterations = tk.IntVar(value=1)
        self.execution_start_time = None
        self.execution_time = None

        self.ui_queue = queue.Queue()

        top = ttk.Frame(self.frame)
        top.pack(fill="x", pady=4)
        ttk.Label(top, text="Iterations:").pack(side="left")
        ttk.Entry(top, textvariable=self.iterations, width=5).pack(side="left", padx=4)
        ttk.Button(top, text="Run All", command=self.run_all).pack(side="left", padx=4)
        self.stop_button = ttk.Button(top, text="Stop", command=self.stop, state="disabled")
        self.stop_button.pack(side="left", padx=4)
        self.export_button = ttk.Button(top, text="Export HTML", command=self.export_html, state="disabled")
        self.export_button.pack(side="left", padx=4)

        opts = ttk.Frame(self.frame)
        opts.pack(fill="x", pady=(0,6))
        self.debug_mode = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Debug Mode", variable=self.debug_mode).pack(side="left", padx=6)
        self.immediate_export = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Enable Export Immediately", variable=self.immediate_export).pack(side="left", padx=6)

        cols = ("iteration","command_name","command","expected","negative","wait_till","print_after","message","retries","found","result")
        self.tree = ttk.Treeview(self.frame, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)
        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure("pending", background="#e2e3e5")
        self.tree.tag_configure("running", background="#fff3cd")
        self.tree.tag_configure("pass", background="#d4edda")
        self.tree.tag_configure("fail", background="#f8d7da")

        log_frame = ttk.LabelFrame(self.frame, text="Live Logs")
        log_frame.pack(fill="both", expand=True, pady=6)
        self.log_text = tk.Text(log_frame, height=12, wrap="word")
        self.log_text.pack(fill="both", expand=True, side="left")
        s = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        s.pack(side="right", fill="y")
        self.log_text['yscrollcommand'] = s.set

        search_frame = ttk.Frame(self.frame)
        search_frame.pack(fill="x")
        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var, width=30).pack(side="left", padx=4)
        ttk.Button(search_frame, text="Find", command=self.search_log).pack(side="left", padx=4)

        self.frame.after(self.POLL_MS, self._poll_queues)

    def _append_log_to_text(self, msg):
        clean_msg = sanitize_line(msg)
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {clean_msg}\n"
        self.log_text.insert("end", line)
        self.log_text.see("end")
        with open("session.log", "a", encoding="utf-8", buffering=1) as f:
            f.write(line)
            f.flush()

    def _extract_snippet(self, found_text, print_after, n_chars):
        """Extract snippet from found_text matching HTML export logic"""
        try:
            n = int(str(n_chars or "50"))
            after = (print_after or "").strip()
            if after and after in found_text:
                idx = found_text.find(after) + len(after)
                return found_text[idx: idx + n]
            else:
                return found_text[:n]
        except Exception:
            return found_text[:50]

    def enqueue_log(self, msg, level="INFO"):
        if level == "DEBUG" and not self.debug_mode.get():
            return
        self.ui_queue.put(msg)

    def search_log(self):
        self.log_text.tag_remove("search", "1.0", "end")
        term = self.search_var.get()
        if not term:
            return
        start = self.log_text.search(term, "1.0", "end")
        if start:
            end = f"{start}+{len(term)}c"
            self.log_text.tag_add("search", start, end)
            self.log_text.tag_config("search", background="yellow")
            self.log_text.see(start)

    def _poll_queues(self):
        try:
            while True:
                msg = self.ui_queue.get_nowait()
                self._append_log_to_text(msg)
        except queue.Empty:
            pass
        if self.connection_tab and hasattr(self.connection_tab, "shared_queue"):
            try:
                while True:
                    line = self.connection_tab.shared_queue.get_nowait()
                    self._append_log_to_text(f"[LIVE] {line}")
            except queue.Empty:
                pass
        self.frame.after(self.POLL_MS, self._poll_queues)

    def _process_pattern_at_end(self, cmd):
        """Process PATTERN monitoring using complete log history after all tests finish"""
        pattern = (cmd.get("expected") or "").strip()
        print_after = (cmd.get("print_after") or "").strip()
        n_chars = cmd.get("n_chars", "50")
        conn = self.connection_tab
        
        if not pattern:
            self.enqueue_log("[PATTERN] No pattern specified in 'expected' field")
            return
        
        # Monitor entire session history for pattern
        matches = []
        with conn.history_lock:
            for line in conn.history:
                if pattern in line:
                    # Extract snippet using same logic as normal tests
                    snippet = self._extract_snippet(line, print_after, n_chars)
                    timestamp = time.strftime("%H:%M:%S")
                    matches.append({
                        "timestamp": timestamp,
                        "line": line,
                        "snippet": snippet
                    })
        
        # Store pattern results
        pattern_result = {
            "pattern_name": cmd.get("command_name", ""),
            "pattern": pattern,
            "print_after": print_after,
            "message": cmd.get("message", ""),
            "n_chars": n_chars,
            "matches": matches,
            "total_count": len(matches)
        }
        self.pattern_matches.append(pattern_result)
        
        # Update all matching tree items for this pattern
        for item_id in self.tree.get_children():
            values = list(self.tree.item(item_id, "values"))
            if values[1] == cmd.get("command_name", ""):
                found_text = f"Found {len(matches)} occurrences"
                values[9] = found_text
                values[10] = "PASS"
                self.tree.item(item_id, values=values, tags=("pass",))
        
        self.enqueue_log(f"[PATTERN] {cmd.get('command_name', '')}: Found {len(matches)} occurrences of '{pattern}'")

    def run_all(self):
        if self.running:
            return
        if not self.connection_tab or not getattr(self.connection_tab, "serial_conn", None) or not self.connection_tab.serial_conn.is_open:
            messagebox.showerror("Not Connected", "Connect to a port first.")
            return

        self.results.clear()
        self.pattern_matches.clear()
        self.active_patterns = []  # Store pattern configs to monitor throughout run
        for r in self.tree.get_children():
            self.tree.delete(r)

        # Separate PATTERN commands from normal commands
        for cmd in list(self.editor_tab.data):
            if cmd.get("command_name", "").upper().startswith("PATTERN"):
                self.active_patterns.append(cmd)

        for it in range(1, self.iterations.get()+1):
            for cmd in list(self.editor_tab.data):
                row_values = (
                    it,
                    cmd.get("command_name",""),
                    cmd.get("command",""),
                    cmd.get("expected",""),
                    cmd.get("negative",""),
                    cmd.get("wait_till",""),
                    cmd.get("print_after",""),
                    cmd.get("message",""),
                    cmd.get("retries",""),
                    "", "PENDING"
                )
                self.tree.insert("", "end", values=row_values, tags=("pending",))

        self.running = True
        self.stop_flag = False
        self.execution_start_time = time.time()
        self.execution_time = None
        self.stop_button["state"] = "normal"
        if self.immediate_export.get():
            self.export_button["state"] = "normal"
        else:
            self.export_button["state"] = "disabled"

        threading.Thread(target=self._run_loop, daemon=True).start()

    def _run_loop(self):
        conn = self.connection_tab
        first_command_done = False
        items = list(self.tree.get_children())

        for idx, item_id in enumerate(items, start=1):
            if self.stop_flag:
                break

            values = list(self.tree.item(item_id, "values"))
            it = values[0]
            cmd = {
                "command_name": values[1],
                "command": values[2],
                "expected": values[3],
                "negative": values[4],
                "wait_till": values[5],
                "print_after": values[6],
                "message": values[7],
                "retries": values[8],
                "n_chars": values[9] if len(values)>9 else "50"
            }

            self.enqueue_log(f"[DEBUG] Starting command: {cmd['command_name']} ({cmd['command']})", level="DEBUG")
            self.tree.item(item_id, tags=("running",))
            self.tree.set(item_id, "result", "RUNNING")
            self.tree.see(item_id)  # Auto-scroll to current running test

            # Skip PATTERN commands during execution - they'll be processed at the end
            if cmd['command_name'].upper().startswith("PATTERN"):
                self.tree.item(item_id, tags=("pass",))
                self.tree.set(item_id, "result", "MONITORING")
                values[10] = "MONITORING"
                continue

            retries = int(cmd.get("retries", "1") or "1")
            if retries < 1:
                retries = 1

            final_result = "FAIL"
            found_text = ""

            for attempt in range(retries):
                if self.stop_flag:
                    break

                command = (cmd.get("command") or "").strip()

                if command.lower().startswith("sleep"):
                    parts = command.split()
                    secs = None
                    if len(parts) >= 2:
                        try:
                            secs = float(parts[1])
                        except Exception:
                            secs = None
                    if secs is None:
                        try:
                            secs = float(cmd.get("wait_till", "1") or "1")
                        except Exception:
                            secs = 1.0
                    self.enqueue_log(f"[SLEEP] Sleeping for {secs} seconds...")
                    slept = 0.0
                    step = 0.1
                    start_sleep = time.time()
                    while slept < secs and not self.stop_flag:
                        time.sleep(step)
                        slept = time.time() - start_sleep
                    self.enqueue_log(f"[SLEEP] Awake after {slept:.2f}s")
                    found_text = f"<SLEPT {secs}s>"
                    final_result = "PASS"
                    break

                self.enqueue_log(f"[SEND] {command}")
                try:
                    conn.serial_conn.write((command + "\r").encode())
                except Exception as e:
                    self.enqueue_log(f"[ERROR] {e}")
                    continue

                with conn.history_lock:
                    start_idx = len(conn.history)

                timeout = float(cmd.get("wait_till", "1") or "1")
                if timeout < 0.1:
                    timeout = 1.0
                end_time = time.time() + timeout

                success = False
                self.enqueue_log(f"[DEBUG] Waiting up to {timeout:.1f}s for response...", level="DEBUG")

                while time.time() < end_time and not self.stop_flag:
                    self.enqueue_log(f"[DEBUG] Loop tick {time.time():.2f} < {end_time:.2f}", level="DEBUG")
                    with conn.history_lock:
                        new_lines = conn.history[start_idx:]
                    if new_lines:
                        response = "\n".join(new_lines)
                        found_text = response.strip()

                        expected = (cmd.get("expected") or "").strip()
                        negative = (cmd.get("negative") or "").strip()

                        self.enqueue_log(f"[DEBUG] Checking response:\n{response}", level="DEBUG")
                        self.enqueue_log(f"[DEBUG] expected='{expected}' negative='{negative}'", level="DEBUG")

                        if expected:
                            if expected in response:
                                self.enqueue_log("[DEBUG] Expected string found → PASS", level="DEBUG")
                                success = True
                        else:
                            if response.strip():
                                self.enqueue_log("[DEBUG] No expected string, response present → PASS", level="DEBUG")
                                success = True

                        if negative and negative in response:
                            self.enqueue_log("[DEBUG] Negative string found → FORCE FAIL", level="DEBUG")
                            success = False

                        if success:
                            final_result = "PASS"
                            break
                        else:
                            self.enqueue_log("[DEBUG] No match yet, still waiting...", level="DEBUG")
                    time.sleep(0.05)

                if not success and final_result != "PASS":
                    final_result = "FAIL"
                    self.enqueue_log("[DEBUG] Timeout reached, marking FAIL", level="DEBUG")

                if final_result == "PASS":
                    break

            found_snippet = self._extract_snippet(found_text, cmd.get("print_after",""), cmd.get("n_chars","50"))
            values[9] = found_snippet
            values[10] = final_result
            self.tree.item(item_id, values=values, tags=("pass" if final_result=="PASS" else "fail",))

            self.enqueue_log(f"[{final_result}] {cmd['command_name']} (Retries {retries})")
            self.enqueue_log(f"[DEBUG] Finished command: {cmd['command_name']} → {final_result}", level="DEBUG")
            self.enqueue_log("[DEBUG] Moving to next command...", level="DEBUG")

            result_entry = {
                "iteration": it,
                "command_name": cmd.get("command_name",""),
                "command": cmd.get("command",""),
                "expected": cmd.get("expected",""),
                "negative": cmd.get("negative",""),
                "wait_till": cmd.get("wait_till",""),
                "print_after": cmd.get("print_after",""),
                "message": cmd.get("message",""),
                "retries": cmd.get("retries",""),
                "found": found_text,
                "result": final_result,
                "n_chars": cmd.get("n_chars","50")
            }
            self.results.append(result_entry)

            if not first_command_done and not self.immediate_export.get():
                first_command_done = True
                self.frame.after(0, lambda: self.export_button.config(state="normal"))

        # Process pattern monitoring after all tests complete
        if self.active_patterns:
            self.enqueue_log("[PATTERN] Processing pattern monitoring results...")
            for pattern_cmd in self.active_patterns:
                self._process_pattern_at_end(pattern_cmd)
        
        self.running = False
        if self.execution_start_time:
            self.execution_time = time.time() - self.execution_start_time
            self.enqueue_log(f"[INFO] Test execution finished in {self.execution_time:.2f} seconds.")
        else:
            self.enqueue_log("[INFO] Test execution finished.")
        self.frame.after(0, lambda: self.stop_button.config(state="disabled"))

    def stop(self):
        self.stop_flag = True
        self.enqueue_log("[STOP] Execution stopped by user.")

    def export_html(self):
        if not self.results and not self.pattern_matches:
            messagebox.showerror("No Results", "No results to export.")
            return
        export_to_html(self.results, execution_time=self.execution_time, pattern_matches=self.pattern_matches)
