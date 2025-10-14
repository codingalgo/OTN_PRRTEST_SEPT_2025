# Architecture Guide - Test Tool v4.3

## Overview

The Test Tool is a Python-based GUI application designed for automated serial device testing. It provides a complete workflow for connecting to serial devices, creating test sequences, executing them, and generating detailed HTML reports.

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Application (main.py)                │
│                    Tkinter GUI Framework                     │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                │             │             │
        ┌───────▼──────┐ ┌───▼────┐ ┌─────▼──────┐
        │ Connection   │ │ Editor │ │ Run &      │
        │ Tab          │ │ Tab    │ │ Export Tab │
        └──────────────┘ └────────┘ └────────────┘
                │                          │
        ┌───────▼───────┐          ┌──────▼──────┐
        │ Serial Reader │          │ Test Runner │
        │ Thread        │          │ Thread      │
        └───────┬───────┘          └──────┬──────┘
                │                          │
        ┌───────▼───────┐          ┌──────▼──────┐
        │ shared_queue  │          │  ui_queue   │
        └───────────────┘          └─────────────┘
                                          │
                                  ┌───────▼────────┐
                                  │ Export Utils   │
                                  │ (HTML Reports) │
                                  └────────────────┘
```

### Core Components

#### 1. Main Application (`main.py`)
- **Purpose**: Application entry point and GUI initialization
- **Responsibilities**:
  - Creates the main Tkinter window (1200x800)
  - Initializes the tabbed interface (Notebook)
  - Instantiates and wires together the three main tabs
  - Manages the application lifecycle

#### 2. Connection Tab (`connection_tab.py`)
- **Purpose**: Manages serial port connections
- **Key Features**:
  - Port discovery and selection
  - Configurable baud rates (9600-921600)
  - Background serial reader thread
  - Real-time data capture and sanitization
  
- **Architecture**:
  ```
  ConnectionTab
  ├── Serial Connection (pyserial)
  ├── Reader Thread (daemon)
  │   └── _reader_loop()
  ├── shared_queue (data buffer)
  └── history[] (message history with lock)
  ```

- **Threading Model**:
  - **Main Thread**: UI operations and user interactions
  - **Reader Thread**: Continuous serial port reading
  - **Synchronization**: Thread-safe queue and mutex lock for history

- **Data Flow**:
  ```
  Serial Device → readline() → decode() → sanitize_line() 
      → shared_queue → RunTab display → session.log
  ```

#### 3. Editor Tab (`editor_tab.py`)
- **Purpose**: Test sequence creation and management
- **Key Features**:
  - JSON-based test configuration
  - Interactive table editor
  - Drag-and-drop reordering
  - Real-time validation
  
- **Data Structure**:
  ```json
  {
    "command_name": "string",
    "command": "string",
    "expected": "string",
    "negative": "string",
    "wait_till": "number (seconds)",
    "print_after": "string",
    "message": "string",
    "retries": "number",
    "n_chars": "number"
  }
  ```

#### 4. Run & Export Tab (`run_tab.py`)
- **Purpose**: Test execution and reporting
- **Key Features**:
  - Multi-iteration test execution
  - Real-time log display
  - Debug mode support
  - HTML report generation
  - Pattern monitoring across test session
  
- **Architecture**:
  ```
  RunTab
  ├── ui_queue (log messages)
  ├── _poll_queues() [every 100ms]
  ├── _run_loop() [worker thread]
  ├── Pattern monitoring
  └── Export functionality
  ```

- **Execution Flow**:
  ```
  User clicks "Run All"
    → Validate connection
    → Separate PATTERN commands from normal commands
    → Create test matrix (iterations × commands)
    → Launch _run_loop() thread
    → For each normal test:
        1. Send command via serial
        2. Wait for response (with timeout)
        3. Check expected/negative strings
        4. Apply retry logic
        5. Update UI and logs
        6. Store results
    → For each PATTERN test:
        1. Scan complete history for pattern
        2. Extract all matches with timestamps
        3. Store pattern results
    → Enable export when complete
  ```

#### 5. Export Utils (`export_utils.py`)
- **Purpose**: HTML report generation
- **Key Features**:
  - Responsive HTML with CSS styling
  - Interactive filtering (pass/fail/all)
  - Search functionality
  - Print-friendly layout
  - Full log expansion
  - Pattern monitoring results display
  
- **Output Structure**:
  ```
  HTML Report
  ├── Summary Statistics
  │   ├── Total Tests
  │   ├── Pass/Fail Count & Percentage
  │   └── Execution Time
  ├── Interactive Controls
  │   ├── Search Box
  │   ├── Filter Buttons
  │   └── Toggle Technical Columns
  ├── Pattern Monitoring Section (Collapsible)
  │   ├── Pattern name and occurrence count (summary)
  │   ├── Expandable details: pattern text and description
  │   └── Nested expandable table of all matches with timestamps
  ├── Normal Test Results Table
  │   └── Per-iteration grouping
  └── JavaScript Interactivity
  ```

## Data Flow Architecture

### Test Execution Data Flow

```
┌──────────────┐
│  User Input  │
│  (GUI/JSON)  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Editor Tab   │ ← Load/Save JSON
│ data[]       │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Run Tab     │
│  Execute     │
└──────┬───────┘
       │
       ├─────────────────────┐
       │                     │
       ▼                     ▼
┌─────────────┐      ┌──────────────┐
│ Serial Conn │      │  Validation  │
│ Send Command│      │  Engine      │
└─────┬───────┘      └──────┬───────┘
       │                     │
       ▼                     ▼
┌─────────────┐      ┌──────────────┐
│ Device      │      │  Results[]   │
│ Response    │      │  Storage     │
└─────┬───────┘      └──────┬───────┘
       │                     │
       └─────────┬───────────┘
                 │
                 ▼
         ┌──────────────┐
         │ Export Utils │
         │ HTML Report  │
         └──────────────┘
```

### Logging Architecture

```
┌─────────────────────────────────────┐
│      Message Sources                │
├─────────────────────────────────────┤
│ 1. Serial Device (shared_queue)     │
│ 2. Test Execution (ui_queue)        │
│ 3. Debug Messages (conditional)     │
└─────────────┬───────────────────────┘
              │
              ▼
      ┌───────────────┐
      │ _poll_queues  │ ← Called every 100ms
      │   (Run Tab)   │
      └───────┬───────┘
              │
              ▼
      ┌───────────────────┐
      │_append_log_to_text│
      └───────┬───────────┘
              │
              ├─────────────┬──────────────┐
              ▼             ▼              ▼
      ┌──────────┐  ┌──────────┐  ┌──────────────┐
      │ GUI Text │  │session.log│  │ Timestamp    │
      │ Widget   │  │ (flushed) │  │ [HH:MM:SS]   │
      └──────────┘  └──────────┘  └──────────────┘
```

## Threading Model

### Thread Safety Considerations

1. **Serial Reader Thread**
   - Runs continuously in background (daemon)
   - Thread-safe queue operations
   - Mutex-protected history access
   
2. **Test Execution Thread**
   - One-per-execution model
   - Communicates via queues
   - UI updates via thread-safe callbacks
   
3. **Main GUI Thread**
   - Handles all Tkinter operations
   - Polls queues periodically (100ms)
   - Never blocks on I/O

### Synchronization Mechanisms

```python
# Queue-based communication (thread-safe)
shared_queue = queue.Queue()  # Serial data
ui_queue = queue.Queue()      # Log messages

# Mutex-protected shared data
history_lock = threading.Lock()
with history_lock:
    history.append(data)
```

## File I/O Architecture

### Session Logging
```python
# Line-buffered, flushed writes for reliability
with open("session.log", "a", encoding="utf-8", buffering=1) as f:
    f.write(line)
    f.flush()  # Prevents data loss on device reboot
```

### JSON Configuration
- **Format**: Array of test command objects
- **Validation**: Schema enforcement with defaults
- **Persistence**: User-managed save/load

## Test Validation Logic

### Normal Test Success Criteria

```
┌─────────────────────────────────────┐
│         Wait for Response           │
│         (wait_till timeout)         │
└─────────────┬───────────────────────┘
              │
              ▼
      ┌───────────────┐
      │  Has Response?│──No──► FAIL
      └───────┬───────┘
              │ Yes
              ▼
      ┌──────────────────┐
      │ Expected Defined?│
      └───────┬──────────┘
              │
      ┌───────┴───────┐
      │ Yes           │ No
      ▼               ▼
┌──────────────┐  ┌─────────────┐
│Expected in   │  │Any response?│──No──► FAIL
│response?     │  └─────────────┘
└──────┬───────┘        │ Yes
       │                └────────► PASS*
       │ Yes
       └────────► PASS*
                    │
                    ▼
            ┌───────────────┐
            │ Negative      │
            │ Defined?      │
            └───────┬───────┘
                    │
            ┌───────┴───────┐
            │ Yes           │ No
            ▼               ▼
      ┌──────────┐      ┌──────┐
      │Negative  │──Yes─► FAIL │
      │found?    │      └──────┘
      └──────────┘
            │ No
            ▼
        ┌──────┐
        │ PASS │
        └──────┘
```

### Pattern Monitoring Logic

```
┌──────────────────────────────────────┐
│   Command name starts with "PATTERN" │
└─────────────┬────────────────────────┘
              │
              ▼
      ┌───────────────────┐
      │  Store for later  │
      │  processing       │
      └─────────┬─────────┘
              │
              ▼
┌──────────────────────────────────────┐
│  After all normal tests complete    │
└─────────────┬────────────────────────┘
              │
              ▼
      ┌────────────────────┐
      │  Scan complete      │
      │  session history    │
      └─────────┬──────────┘
              │
              ▼
      ┌────────────────────┐
      │  Find all pattern  │
      │  occurrences       │
      └─────────┬──────────┘
              │
              ▼
      ┌────────────────────┐
      │  Extract snippets  │
      │  with timestamps   │
      └─────────┬──────────┘
              │
              ▼
      ┌────────────────────┐
      │  Store pattern     │
      │  results           │
      └────────────────────┘
```

### Retry Logic
- Configurable per command (1-N retries)
- Only retries on FAIL
- Stops on first PASS
- Each retry waits full timeout period
- Not applicable to PATTERN monitoring tests

## Data Sanitization

### Serial Data Cleaning
```python
def sanitize_line(s: str) -> str:
    # 1. Remove ANSI escape codes
    s = _ansi_re.sub('', s)
    
    # 2. Normalize line endings
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    
    # 3. Filter printable characters
    # Keeps: printable ASCII, tabs, newlines, UTF-8
    s = ''.join(ch for ch in s 
                if ch in '\n\t' 
                or (0x20 <= ord(ch) <= 0x7E) 
                or ord(ch) > 0x7F)
    
    return s.strip('\n')
```

## HTML Report Architecture

### Snippet Extraction Logic
```python
# Matches display between GUI and HTML
def extract_snippet(found_text, print_after, n_chars):
    if print_after and print_after in found_text:
        # Find text after marker
        idx = found_text.find(print_after) + len(print_after)
        return found_text[idx : idx + n_chars]
    else:
        # Show first n_chars
        return found_text[:n_chars]
```

### JavaScript Features
- **Filtering**: Show all/pass/fail tests
- **Search**: Real-time text search
- **Toggle**: Show/hide technical columns
- **Iteration Grouping**: Automatic header management

## Performance Considerations

### Polling Intervals
- **Queue Polling**: 100ms (10 Hz)
  - Fast enough for real-time feel
  - Low CPU overhead
  
- **Serial Reading**: Blocking readline()
  - Timeout: 1 second
  - Handled in separate thread
  
### Memory Management
- **History Buffer**: Unbounded (grows with session)
- **Queues**: Cleared as processed
- **Results**: Stored until export

## Security Considerations

1. **Serial Communication**
   - No authentication/encryption
   - Suitable for trusted environments only
   
2. **File Operations**
   - No sandbox restrictions
   - User has full filesystem access
   
3. **HTML Export**
   - Properly escaped output (prevents XSS)
   - Local file opening only

## Extensibility Points

### Adding New Test Types
1. Extend `DEFAULT_ROW` in `editor_tab.py`
2. Update validation logic in `run_tab.py`
3. Modify HTML template in `export_utils.py`

### Custom Report Formats
- Modify `export_to_html()` function
- Add new export functions (CSV, PDF, etc.)

### Additional Serial Protocols
- Extend `connection_tab.py`
- Add protocol-specific readers
- Maintain queue-based architecture

## Dependencies

```
pyserial (serial port communication)
tkinter (GUI framework, built-in Python)
```

## Pattern Monitoring Feature

### Overview
Pattern monitoring allows tracking specific text patterns throughout an entire test session without sending commands to the device.

### Implementation Details

**Identification:**
- Tests with `command_name` starting with "PATTERN" (case-insensitive)
- Example: "PATTERN Error Monitor", "PATTERN Temperature Alert"

**Execution:**
1. During test setup, PATTERN tests are separated from normal tests
2. PATTERN tests show "MONITORING" status during execution
3. After all normal tests complete, pattern analysis runs
4. Complete session history is scanned for pattern matches

**Data Collection:**
```python
# Pattern match structure
{
    "timestamp": "HH:MM:SS",
    "line": "full matching line",
    "snippet": "extracted text after print_after"
}
```

**Result Storage:**
```python
pattern_result = {
    "pattern_name": str,
    "pattern": str,
    "print_after": str,
    "message": str,
    "n_chars": int,
    "matches": [match1, match2, ...],
    "total_count": int
}
```

### Use Cases
- Error/warning detection across test run
- Status change monitoring
- Event counting and timing
- Non-intrusive observation

## Version History

**v4.3** (Current)
- Fixed log flushing for device reboots
- Synchronized Found field between GUI and HTML
- Improved snippet extraction logic
- Pattern monitoring feature for session-wide text tracking
