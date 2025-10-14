# export_utils.py
import os
import datetime
import html
import webbrowser
import tkinter.messagebox as messagebox

def export_to_html(results, filename="results.html", execution_time=None, pattern_matches=None):
    if not results and not pattern_matches:
        messagebox.showerror("No Results", "No results to export.")
        return None
    
    if pattern_matches is None:
        pattern_matches = []

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    css = """
    <style>
    body { font-family: Arial, sans-serif; margin: 20px; background: #f8f9fa; }
    h1 { color: #343a40; margin-bottom: 10px; }
    
    .summary-box { 
        background: white; 
        padding: 20px; 
        border-radius: 8px; 
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .summary-stats {
        display: flex;
        gap: 20px;
        margin-top: 15px;
        flex-wrap: wrap;
    }
    .stat-card {
        padding: 15px 20px;
        border-radius: 6px;
        flex: 1;
        min-width: 150px;
        text-align: center;
    }
    .stat-card h3 { margin: 0 0 5px 0; font-size: 28px; }
    .stat-card p { margin: 0; color: #666; font-size: 14px; }
    .stat-total { background: #e7f3ff; border: 2px solid #2196F3; }
    .stat-pass { background: #d4edda; border: 2px solid #28a745; }
    .stat-fail { background: #f8d7da; border: 2px solid #dc3545; }
    .stat-time { background: #fff3cd; border: 2px solid #ffc107; }
    .pass-rate { color: #28a745; font-weight: bold; }
    .fail-rate { color: #dc3545; font-weight: bold; }
    
    .controls {
        background: white;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        align-items: center;
    }
    .btn {
        padding: 8px 16px;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        font-size: 14px;
        transition: all 0.3s;
    }
    .btn:hover { opacity: 0.8; }
    .btn-filter { background: #007bff; color: white; }
    .btn-filter.active { background: #0056b3; }
    .btn-toggle { background: #6c757d; color: white; }
    
    #searchBox {
        padding: 8px 12px;
        border: 1px solid #ced4da;
        border-radius: 4px;
        font-size: 14px;
        width: 250px;
    }
    
    .failed-section {
        background: #fff5f5;
        padding: 20px;
        border-radius: 8px;
        border: 2px solid #dc3545;
        margin-bottom: 20px;
    }
    .failed-section h2 { color: #dc3545; margin-top: 0; }
    
    .pattern-section {
        background: #e7f3ff;
        padding: 20px;
        border-radius: 8px;
        border: 2px solid #2196F3;
        margin-bottom: 20px;
    }
    .pattern-section h2 { 
        color: #2196F3; 
        margin-top: 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .pattern-box {
        background: white;
        padding: 15px;
        border-radius: 6px;
        margin-bottom: 15px;
        border-left: 4px solid #2196F3;
    }
    .pattern-box h3 {
        margin-top: 0;
        color: #333;
    }
    .pattern-box details summary {
        cursor: pointer;
        user-select: none;
        font-weight: bold;
        font-size: 16px;
        padding: 5px 0;
        color: #2196F3;
        transition: color 0.2s;
    }
    .pattern-box details summary:hover {
        color: #0d6efd;
    }
    .pattern-box details[open] summary {
        margin-bottom: 10px;
    }
    .pattern-box details details summary {
        font-weight: normal;
        font-size: 14px;
        color: #555;
    }
    .pattern-count {
        background: #2196F3;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 14px;
        font-weight: bold;
    }
    .pattern-table {
        width: 100%;
        margin-top: 10px;
        border-collapse: collapse;
    }
    .pattern-table th {
        background: #2196F3;
        color: white;
        padding: 10px;
        text-align: left;
    }
    .pattern-table td {
        padding: 8px;
        border-bottom: 1px solid #ddd;
    }
    .pattern-table tr:hover {
        background: #f5f5f5;
    }
    
    table { 
        border-collapse: collapse; 
        width: 100%; 
        margin-top: 20px;
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-radius: 8px;
        overflow: hidden;
    }
    th, td { border: 1px solid #dee2e6; padding: 8px; text-align: left; vertical-align: top; }
    th { 
        background-color: #343a40; 
        color: white; 
        font-weight: 600;
        position: sticky;
        top: 0;
    }
    tr.pass { background-color: #d4edda; }
    tr.fail { background-color: #f8d7da; }
    tr.running { background-color: #fff3cd; }
    tr.pending { background-color: #e2e3e5; }
    tr:hover { background-color: #f1f1f1; }
    .icon { font-size: 18px; }
    details { margin-top: 5px; }
    pre { background: #f1f3f4; padding: 10px; border-radius: 5px; white-space: pre-wrap; word-wrap: break-word; }
    
    .hidden { display: none !important; }
    .technical-col { background-color: #f8f9fa; }
    
    .iteration-group {
        border-top: 3px solid #007bff;
        background-color: #e7f3ff;
    }
    
    @media print {
        .controls, .btn { display: none; }
        .summary-box { box-shadow: none; border: 1px solid #ddd; }
        body { background: white; }
        table { box-shadow: none; }
        th { position: static; }
    }
    </style>
    """

    total = len(results) if results else 0
    passed = sum(1 for r in results if r.get("result") == "PASS") if results else 0
    failed = sum(1 for r in results if r.get("result") == "FAIL") if results else 0
    pass_rate = (passed / total * 100) if total > 0 else 0
    fail_rate = (failed / total * 100) if total > 0 else 0
    
    exec_time_str = f"{execution_time:.2f}s" if execution_time else "N/A"
    
    summary_html = f"""
    <div class="summary-box">
        <h2>Test Results Summary</h2>
        <div class="summary-stats">
            <div class="stat-card stat-total">
                <h3>{total}</h3>
                <p>Total Tests</p>
            </div>
            <div class="stat-card stat-pass">
                <h3>{passed}</h3>
                <p>Passed (<span class="pass-rate">{pass_rate:.1f}%</span>)</p>
            </div>
            <div class="stat-card stat-fail">
                <h3>{failed}</h3>
                <p>Failed (<span class="fail-rate">{fail_rate:.1f}%</span>)</p>
            </div>
            <div class="stat-card stat-time">
                <h3>{exec_time_str}</h3>
                <p>Execution Time</p>
            </div>
        </div>
    </div>
    """

    # Build controls/filters section
    controls_html = """
    <div class="controls">
        <input type="text" id="searchBox" placeholder="🔍 Search tests..." onkeyup="searchTests()">
        <button class="btn btn-filter" onclick="filterResults('all')" id="btnAll">Show All</button>
        <button class="btn btn-filter" onclick="filterResults('pass')" id="btnPass">Show Only Passes</button>
        <button class="btn btn-filter" onclick="filterResults('fail')" id="btnFail">Show Only Failures</button>
        <button class="btn btn-toggle" onclick="toggleTechnicalColumns()">Toggle Technical Columns</button>
    </div>
    """
    
    # Build pattern monitoring section
    pattern_html = ""
    if pattern_matches:
        total_patterns = len(pattern_matches)
        pattern_html = f"""
        <div class="pattern-section">
            <h2>📊 Pattern Monitoring Results <span class="pattern-count">{total_patterns} pattern(s) tracked</span></h2>
        """
        
        for pm in pattern_matches:
            pattern_name = html.escape(pm.get("pattern_name", ""))
            pattern = html.escape(pm.get("pattern", ""))
            message = html.escape(pm.get("message", ""))
            total_count = pm.get("total_count", 0)
            matches = pm.get("matches", [])
            
            pattern_html += f"""
            <div class="pattern-box">
                <details>
                    <summary style="cursor: pointer; font-weight: bold; font-size: 16px; padding: 5px 0;">
                        ▶ {pattern_name} - {total_count} occurrence(s)
                    </summary>
                    <div style="margin-top: 10px;">
                        <p><strong>Pattern:</strong> "{pattern}"</p>
                        {f'<p><strong>Description:</strong> {message}</p>' if message else ''}
                        
                        <details style="margin-top: 10px;">
                            <summary style="cursor: pointer; padding: 5px 0;">
                                ▶ View All {total_count} Match(es)
                            </summary>
                            <table class="pattern-table" style="margin-top: 10px;">
                                <tr>
                                    <th style="width: 120px;">Timestamp</th>
                                    <th>Found (extracted text)</th>
                                </tr>
            """
            
            for match in matches:
                timestamp = html.escape(match.get("timestamp", ""))
                snippet = html.escape(match.get("snippet", ""))
                pattern_html += f"""
                                <tr>
                                    <td>{timestamp}</td>
                                    <td><pre style="margin: 0; background: transparent; padding: 0;">{snippet}</pre></td>
                                </tr>
                """
            
            pattern_html += """
                            </table>
                        </details>
                    </div>
                </details>
            </div>
            """
        
        pattern_html += "</div>"
    
    # Group results by iteration
    iterations = {}
    if results:
        for r in results:
            it = r.get("iteration", 1)
            if it not in iterations:
                iterations[it] = []
            iterations[it].append(r)
    
    rows = ""
    for iteration_num in sorted(iterations.keys()):
        # Add iteration header if multiple iterations
        if len(iterations) > 1:
            iter_results = iterations[iteration_num]
            iter_pass = sum(1 for r in iter_results if r.get("result") == "PASS")
            iter_fail = sum(1 for r in iter_results if r.get("result") == "FAIL")
            rows += f"""
            <tr class="iteration-group">
                <td colspan="11" style="font-weight: bold; padding: 12px;">
                    📊 Iteration {iteration_num} - Pass: {iter_pass} | Fail: {iter_fail}
                </td>
            </tr>
            """
        
        for r in iterations[iteration_num]:
            res = r.get("result", "")
            cls = res.lower()
            icon = {"PASS": "✅", "FAIL": "❌", "RUNNING": "⏳", "PENDING": "➖"}.get(res, "")

            found_text = r.get("found", "") or ""
            after = (r.get("print_after") or "").strip()
            found_snippet = ""

            try:
                n = int(str(r.get("n_chars","50") or "50"))
                if after and after in found_text:
                    idx = found_text.find(after) + len(after)
                    found_snippet = found_text[idx: idx + n]
                else:
                    found_snippet = found_text[:n]
                found_snippet = html.escape(found_snippet)
            except Exception:
                found_snippet = "(N/A)"

            values = {k: html.escape(str(v)) for k,v in r.items()}

            rows += f"""
            <tr class="test-row {cls}" data-result="{res}" data-name="{values.get("command_name","").lower()}" data-message="{values.get("message","").lower()}">
                <td>{values.get("iteration","")}</td>
                <td>{values.get("command_name","")}</td>
                <td><pre>{values.get("command","")}</pre></td>
                <td>{values.get("expected","")}</td>
                <td>{values.get("negative","")}</td>
                <td class="technical-col">{values.get("wait_till","")}</td>
                <td class="technical-col">{values.get("print_after","")}</td>
                <td>{values.get("message","")}</td>
                <td class="technical-col">{values.get("retries","")}</td>
                <td><pre>{found_snippet}</pre></td>
                <td class="icon">{icon} {res}</td>
            </tr>
            <tr class="test-row {cls}" data-result="{res}"><td colspan="11">
                <details><summary>View Full Logs</summary>
                <pre>{html.escape(found_text)}</pre>
                </details>
            </td></tr>
            """

    # JavaScript for interactivity
    javascript = """
    <script>
    let currentFilter = 'all';
    let technicalColsVisible = true;
    
    function filterResults(filter) {
        currentFilter = filter;
        const rows = document.querySelectorAll('.test-row');
        
        // Update button states
        document.querySelectorAll('.btn-filter').forEach(btn => btn.classList.remove('active'));
        document.getElementById('btn' + filter.charAt(0).toUpperCase() + filter.slice(1)).classList.add('active');
        
        rows.forEach(row => {
            const result = row.dataset.result;
            if (filter === 'all') {
                row.classList.remove('hidden');
            } else if (filter === 'pass' && result === 'PASS') {
                row.classList.remove('hidden');
            } else if (filter === 'fail' && result === 'FAIL') {
                row.classList.remove('hidden');
            } else {
                row.classList.add('hidden');
            }
        });
        
        updateIterationHeaders();
    }
    
    function searchTests() {
        const searchTerm = document.getElementById('searchBox').value.toLowerCase();
        const rows = document.querySelectorAll('.test-row');
        
        rows.forEach(row => {
            const name = row.dataset.name || '';
            const message = row.dataset.message || '';
            const matches = name.includes(searchTerm) || message.includes(searchTerm);
            
            if (searchTerm === '' || matches) {
                // Check if it should be visible based on current filter
                const result = row.dataset.result;
                if (currentFilter === 'all' || 
                    (currentFilter === 'pass' && result === 'PASS') ||
                    (currentFilter === 'fail' && result === 'FAIL')) {
                    row.classList.remove('hidden');
                }
            } else {
                row.classList.add('hidden');
            }
        });
        
        updateIterationHeaders();
    }
    
    function toggleTechnicalColumns() {
        technicalColsVisible = !technicalColsVisible;
        const techCols = document.querySelectorAll('.technical-col');
        techCols.forEach(col => {
            if (technicalColsVisible) {
                col.style.display = '';
            } else {
                col.style.display = 'none';
            }
        });
    }
    
    function updateIterationHeaders() {
        const headers = document.querySelectorAll('.iteration-group');
        headers.forEach(header => {
            const nextRows = [];
            let sibling = header.nextElementSibling;
            while (sibling && !sibling.classList.contains('iteration-group')) {
                if (sibling.classList.contains('test-row')) {
                    nextRows.push(sibling);
                }
                sibling = sibling.nextElementSibling;
            }
            
            const anyVisible = nextRows.some(row => !row.classList.contains('hidden'));
            if (anyVisible) {
                header.classList.remove('hidden');
            } else {
                header.classList.add('hidden');
            }
        });
    }
    
    // Initialize
    document.addEventListener('DOMContentLoaded', function() {
        document.getElementById('btnAll').classList.add('active');
    });
    </script>
    """
    
    # Build normal test table section
    test_table_html = ""
    if results:
        test_table_html = f"""
        <h2>📋 Normal Test Results</h2>
        <table>
          <tr>
            <th>Iteration</th><th>Command Name</th><th>Command</th><th>Expected</th><th>Negative</th>
            <th class="technical-col">Wait Till</th><th class="technical-col">Print After</th><th>Message</th><th class="technical-col">Retries</th>
            <th>Found (n_chars after print_after)</th><th>Result</th>
          </tr>
          {rows}
        </table>
        """
    
    html_content = f"""
    <html>
    <head><meta charset="utf-8"><title>Test Results</title>{css}</head>
    <body>
    <h1>Test Results</h1>
    <p style="color: #666;">Generated: {now}</p>
    {summary_html}
    {controls_html}
    {pattern_html}
    {test_table_html}
    {javascript}
    </body></html>
    """

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    abs_path = os.path.abspath(filename)
    messagebox.showinfo("Export Complete", f"Results exported to {abs_path}")

    if messagebox.askyesno("Open Report", "Do you want to open the HTML report now?"):
        webbrowser.open(f"file://{abs_path}")

    return filename
