# User Guide - Test Tool v4.3

## Table of Contents
1. [Introduction](#introduction)
2. [What You Can Do - Key Features](#what-you-can-do---key-features)
3. [Getting Started](#getting-started)
4. [Connection Tab](#connection-tab)
5. [Editor Tab](#editor-tab)
6. [Run & Export Tab](#run--export-tab)
7. [Test Configuration Reference](#test-configuration-reference)
8. [HTML Reports](#html-reports)
9. [Tips & Best Practices](#tips--best-practices)
10. [Troubleshooting](#troubleshooting)

## Introduction

The Test Tool is a desktop application for automated testing of serial-connected devices. It provides a complete workflow for connecting to devices, creating test sequences, running automated validations, and generating professional reports.

**Perfect For:**
- IoT device testing and validation
- Embedded system development
- Serial protocol debugging
- Quality assurance and regression testing
- Production line testing

## What You Can Do - Key Features

### 🔌 Device Connectivity
**Connect to any serial device easily:**
- Automatic detection of available serial ports (USB, COM ports)
- Support for multiple baud rates (9600 to 921600)
- Real-time monitoring of device communication
- Background data capture while you work
- Clean display with automatic removal of control characters

**What This Means:**
Plug in your device, select the port, and start testing immediately. The tool handles all the technical details of serial communication for you.

---

### ✏️ Test Creation & Management
**Build test suites without programming:**
- Visual editor with drag-and-drop test reordering
- Save and load test configurations as JSON files
- Duplicate tests to save time
- Edit tests on-the-fly without stopping
- Organize tests in the order you need

**What This Means:**
Create comprehensive test suites by filling in simple forms. No coding required - just describe what to send and what to expect.

---

### ✅ Smart Test Validation
**Verify device responses automatically:**
- **Expected Match**: Check if specific text appears in response
- **Negative Match**: Fail test if unwanted text appears (errors, warnings)
- **Text Extraction**: Pull out specific data from responses (temperatures, IDs, status codes)
- **Retry Logic**: Automatically retry flaky tests up to N times
- **Timeout Control**: Set how long to wait for each response
- **Sleep Commands**: Add delays between tests when needed

**What This Means:**
The tool validates responses for you. Define what "success" looks like, and it checks automatically - perfect for catching errors and ensuring consistency.

---

### 📊 Pattern Monitoring
**Track events across your entire test session:**
- Monitor for specific patterns without sending commands
- See all occurrences with timestamps
- Track errors, warnings, or status changes
- Non-intrusive - doesn't interfere with normal tests
- Results shown in dedicated report section

**What This Means:**
Want to know every time "ERROR" appears? Or count how many times the device reports "Ready"? Pattern monitoring tracks these automatically while your tests run.

---

### 🔄 Test Execution
**Run tests automatically and see results in real-time:**
- Execute tests one-by-one or all at once
- Run multiple iterations for stress testing (1x, 10x, 100x)
- Live log display shows exactly what's happening
- Color-coded status (green=pass, red=fail, yellow=running)
- Stop tests anytime if needed
- Debug mode for detailed troubleshooting

**What This Means:**
Press "Run All" and watch your tests execute automatically. No manual checking needed - the tool validates everything and shows results as it goes.

---

### 📈 Professional Reporting
**Generate detailed HTML reports automatically:**
- Summary statistics (total tests, pass rate, fail rate, execution time)
- Color-coded results table (easy to spot failures)
- Interactive filtering (show all, passes only, failures only)
- Search functionality to find specific tests
- Expandable full logs for each test
- Collapsible pattern monitoring results
- Print-friendly format

**What This Means:**
Export professional reports to share with your team. Perfect for documentation, quality records, and proving your device works correctly.

---

### 🎯 Advanced Capabilities
**Power features for complex testing:**
- **Multiple Iterations**: Run the same test suite 100 times to check reliability
- **Snippet Extraction**: Pull specific data from responses using markers
- **Session Logging**: Complete audit trail saved to file
- **Live Search**: Find specific log entries instantly
- **Immediate Export**: Export reports even while tests are running

**What This Means:**
Whether you're doing quick checks or extensive validation, the tool adapts to your needs with powerful features that are easy to use.

---

### 💡 Why Use This Tool?

**Save Time:**
- Automated testing is 10x faster than manual testing
- Reuse test suites across multiple devices
- No need to watch tests run - check results later

**Increase Accuracy:**
- No human error in checking responses
- Consistent validation every time
- Catch intermittent issues with multiple iterations

**Better Documentation:**
- Professional HTML reports
- Complete session logs
- Timestamp everything for traceability

**Easy to Use:**
- No programming required
- Visual interface for everything
- Clear documentation and examples

## Getting Started

### Installation

1. Ensure Python 3.x is installed
2. Install required dependency:
   ```bash
   pip install pyserial
   ```
3. Run the application:
   ```bash
   python main.py
   ```

### Quick Start Workflow

```
1. Connect Tab     → Connect to your device
2. Editor Tab      → Load or create test commands
3. Run & Export Tab → Execute tests and view results
4. Export          → Generate HTML report
```

## Connection Tab

### Connecting to a Device

1. **Select Port**
   - Click the dropdown to see available ports
   - Common formats: `/dev/ttyUSB0` (Linux), `COM3` (Windows)
   - If your device isn't listed, check USB connection

2. **Set Baud Rate**
   - Choose the speed matching your device
   - Common values: `115200`, `9600`, `57600`
   - Default: `115200`

3. **Click "Connect"**
   - Status will show green when connected
   - Serial data will begin flowing automatically

4. **Disconnect When Done**
   - Always disconnect before unplugging device
   - Prevents port locking issues

### Connection Status Indicators
- 🔴 **Red "Not connected"**: No active connection
- 🟢 **Green "Connected to..."**: Active serial connection

## Editor Tab

### Creating Test Sequences

#### Loading a Test File
1. Click **"Load JSON"**
2. Select your test configuration file
3. Tests appear in the table

#### Creating Tests Manually
1. Click **"Add Row"** to create a new test
2. Select the row to edit
3. Fill in the fields in the "Edit Row" section
4. Click **"Apply"** to save changes

#### Managing Test Order
- **Drag and Drop**: Click and drag rows to reorder
- **Duplicate**: Select a row, click "Duplicate Row"
- **Delete**: Select a row, click "Delete Row"

#### Saving Your Work
1. Click **"Save JSON"**
2. Choose a filename
3. File is saved in JSON format for future use

### Test Field Reference

| Field | Description | Example |
|-------|-------------|---------|
| **command_name** | Descriptive test name | "Check System Status" |
| **command** | Command to send to device | `status` or `echo hello` |
| **expected** | Text that must appear in response | `OK` or `Ready` |
| **negative** | Text that must NOT appear | `ERROR` or `FAIL` |
| **wait_till** | Timeout in seconds | `2` (wait 2 seconds) |
| **print_after** | Extract text after this marker | `Status:` |
| **message** | Description for reports | "Verify system is online" |
| **retries** | Number of attempts | `3` (try up to 3 times) |
| **n_chars** | Characters to display | `50` (show 50 chars) |

## Run & Export Tab

### Running Tests

#### Basic Execution
1. Ensure device is connected (green status)
2. Set **Iterations** (how many times to run all tests)
3. Click **"Run All"**
4. Watch tests execute in real-time

#### Live Logs
- Shows all serial communication
- Includes timestamps `[HH:MM:SS]`
- `[LIVE]` prefix = device data
- `[SEND]` prefix = commands sent
- `[PASS]`/`[FAIL]` = test results

#### Test Status Colors
- 🟦 **Blue (Pending)**: Not yet started
- 🟨 **Yellow (Running)**: Currently executing
- 🟩 **Green (Pass)**: Test succeeded
- 🟥 **Red (Fail)**: Test failed

#### Options
- **Debug Mode**: Shows detailed execution logs
  - Enable for troubleshooting
  - Disable for cleaner output
  
- **Enable Export Immediately**: 
  - Allows export before all tests complete
  - Useful for long test runs

#### Stopping Tests
- Click **"Stop"** to halt execution
- Current test completes, remaining tests cancelled

### Exporting Reports

1. Wait for tests to complete (or enable immediate export)
2. Click **"Export HTML"**
3. Report is saved as `results.html`
4. Choose whether to open it automatically

### Search Logs
- Enter search term in the box
- Click **"Find"**
- Matching text is highlighted in yellow

## Test Configuration Reference

### Example Test File (JSON)

```json
[
  {
    "command_name": "System Boot Check",
    "command": "reboot",
    "expected": "Ready",
    "negative": "ERROR",
    "wait_till": "5",
    "print_after": "",
    "message": "Verify device boots successfully",
    "retries": "1",
    "n_chars": "50"
  },
  {
    "command_name": "Echo Test",
    "command": "echo Hello World",
    "expected": "Hello",
    "negative": "",
    "wait_till": "2",
    "print_after": "",
    "message": "Basic echo functionality",
    "retries": "1",
    "n_chars": "50"
  },
  {
    "command_name": "Wait Pause",
    "command": "sleep 3",
    "expected": "",
    "negative": "",
    "wait_till": "3",
    "print_after": "",
    "message": "3 second delay",
    "retries": "1",
    "n_chars": "50"
  }
]
```

### Field Details

#### command_name
- **Purpose**: Human-readable test identifier
- **Usage**: Appears in reports and logs
- **Example**: `"Temperature Sensor Check"`

#### command
- **Purpose**: Text sent to the device
- **Special**: `sleep N` - pauses for N seconds (no device communication)
- **Examples**: 
  - `status`
  - `get temp`
  - `sleep 2`

#### expected
- **Purpose**: String that MUST appear in device response
- **Behavior**: 
  - If found → test passes (unless negative also found)
  - If not found → test fails
  - If empty → any response passes
- **Case Sensitive**: Yes
- **Examples**:
  - `OK`
  - `Temperature: 25`
  - `` (empty = accept any response)

#### negative
- **Purpose**: String that must NOT appear in response
- **Behavior**: If found → test fails immediately (overrides expected)
- **Use Cases**: 
  - Error detection: `negative: "ERROR"`
  - Fault checking: `negative: "TIMEOUT"`
  - Invalid states: `negative: "OFFLINE"`
- **Examples**:
  - `ERROR`
  - `FAIL`
  - `WARNING`
  - `` (empty = no negative check)

#### wait_till
- **Purpose**: Maximum time to wait for response
- **Units**: Seconds (can be decimal)
- **Examples**:
  - `2` = 2 seconds
  - `0.5` = 500 milliseconds
  - `10` = 10 seconds

#### print_after
- **Purpose**: Extract text appearing after a specific marker
- **Example**: 
  - Response: `Device Status: Ready, Temp: 25C`
  - `print_after: "Status: "`
  - Result: Shows `Ready, Temp: 25C...` (up to n_chars)

#### message
- **Purpose**: Additional documentation
- **Usage**: Appears in HTML reports
- **Example**: `"Verifies device responds within 2 seconds"`

#### retries
- **Purpose**: Number of attempts before marking FAIL
- **Behavior**: 
  - Stops on first PASS
  - Each retry waits full timeout
- **Examples**:
  - `1` = one attempt (no retries)
  - `3` = try up to 3 times
  - `5` = try up to 5 times

#### n_chars
- **Purpose**: Limit displayed response length
- **Behavior**: Shows first N characters (after print_after if used)
- **Full Response**: Always available in "View Full Logs"
- **Default**: `50`

## HTML Reports

### Report Sections

#### Summary Statistics
- **Total Tests**: Count of all tests run
- **Passed**: Number and percentage of successful tests
- **Failed**: Number and percentage of failed tests
- **Execution Time**: Total runtime in seconds

#### Interactive Controls
- **Search Box**: Find tests by name or message
- **Show All**: Display all test results
- **Show Only Passes**: Filter to successful tests
- **Show Only Failures**: Filter to failed tests
- **Toggle Technical Columns**: Hide/show wait_till, print_after, retries

#### Results Table
- **Color Coded**: Green (pass), Red (fail)
- **Iteration Groups**: When running multiple iterations
- **Found Column**: Shows snippet of device response
- **View Full Logs**: Expandable section with complete response

#### Pattern Monitoring Section
- **Initially Collapsed**: All pattern results start collapsed to keep report clean
- **Two-Level Expansion**: 
  - Click pattern name to see details and description
  - Click "View All Matches" to see full table of occurrences
- **Timestamp Tracking**: Each match shows when it was detected

### Using the Report

1. **Quick Overview**: Check summary statistics at top
2. **Pattern Results**: Expand pattern boxes to see monitoring results (initially collapsed)
3. **Find Failures**: Click "Show Only Failures"
4. **Investigate**: Click "View Full Logs" to see complete response
5. **Search**: Use search box to find specific tests
6. **Print**: Use browser print (technical columns auto-hide)

## Tips & Best Practices

### Test Design
1. **Start Simple**: Test basic connectivity before complex scenarios
2. **Use Descriptive Names**: Makes reports easier to read
3. **Set Reasonable Timeouts**: Too short → false failures, too long → slow tests
4. **Use Negative Checks**: Catch unexpected errors early
5. **Group Related Tests**: Keep test files organized by feature

### Reliability
1. **Always Connect First**: Don't run tests without connection
2. **Check Baud Rate**: Wrong speed = garbled data
3. **Use Retries**: Handle intermittent issues (network, timing)
4. **Save Often**: Save test configurations regularly

### Debugging
1. **Enable Debug Mode**: See exactly what's happening
2. **Check Live Logs**: Verify device is responding
3. **Use `sleep` Commands**: Add delays between tests
4. **Reduce Iterations**: Test with 1 iteration first
5. **Check Found Field**: Compare with expected string

### Performance
1. **Minimize Timeouts**: Use shortest practical wait_till
2. **Reduce Retries**: Only retry when truly needed
3. **Batch Tests**: Run related tests in one session

## Troubleshooting

### Connection Issues

**Problem**: Port not listed
- **Solution**: Check USB cable, try different port, check device drivers

**Problem**: "Connection Failed" error
- **Solution**: Ensure device is powered on, check baud rate, close other programs using the port

**Problem**: Connection succeeds but no data
- **Solution**: Verify baud rate matches device, check cable quality

### Test Execution Issues

**Problem**: All tests fail
- **Solution**: Check connection is active, verify expected strings are correct, enable Debug Mode

**Problem**: Tests timeout
- **Solution**: Increase wait_till, check device is responding, verify command syntax

**Problem**: Unexpected PASS/FAIL
- **Solution**: Check expected/negative strings (case sensitive), review Found field, check full logs

### Log Issues

**Problem**: Logs missing after device reboot
- **Solution**: This has been fixed in v4.3 (immediate log flushing)

**Problem**: Can't find specific log entry
- **Solution**: Use Search function, check session.log file directly

### Report Issues

**Problem**: Found field doesn't match HTML
- **Solution**: This has been fixed in v4.3 (synchronized display)

**Problem**: Can't open HTML report
- **Solution**: Check file location, ensure browser is installed, try different browser

## Advanced Features

### Multiple Iterations
- **Use Case**: Stress testing, reliability validation
- **Example**: Set iterations to 100 for endurance test
- **Reports**: Shows results grouped by iteration

### Pattern Monitoring
Monitor for specific patterns across the entire test session without sending commands.

**How to Use:**
1. Create a test with command name starting with "PATTERN" (e.g., "PATTERN Error Monitor")
2. Put the text pattern to search for in the **expected** field
3. The tool will scan all serial output for this pattern
4. Results show in a separate section of the HTML report

**Example:**
```json
{
  "command_name": "PATTERN Error Monitor",
  "command": "",
  "expected": "ERROR",
  "negative": "",
  "wait_till": "0",
  "print_after": "ERROR:",
  "message": "Monitor for any errors during test run",
  "retries": "1",
  "n_chars": "50"
}
```

**Benefits:**
- Track specific events throughout test execution
- No need to send commands
- See all occurrences with timestamps
- Useful for monitoring warnings, errors, or status changes

### Complex Validation
```json
{
  "command_name": "Temperature Range Check",
  "command": "get temp",
  "expected": "Temperature:",
  "negative": "ERROR",
  "wait_till": "3",
  "print_after": "Temperature:",
  "retries": "2",
  "n_chars": "20"
}
```
This test:
- Sends `get temp`
- Expects "Temperature:" in response
- Fails if "ERROR" appears
- Shows 20 chars after "Temperature:"
- Retries up to 2 times

### Session Logs
- **Location**: `session.log` in application directory
- **Format**: Timestamped plain text
- **Contents**: Complete record of all serial communication and test execution
- **Usage**: Long-term audit trail, detailed debugging

## Support & Feedback

For issues or questions:
1. Check this guide's Troubleshooting section
2. Review session.log for detailed error messages
3. Enable Debug Mode for execution details
4. Check that device connection is stable

---

**Version**: 4.3  
**Last Updated**: Current session
