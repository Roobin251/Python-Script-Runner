# Universal Script Runner & Task Scheduler

> A robust, web-based automation platform that executes user scripts, schedules background tasks, and provides a polished UI for managing jobs and logs.

---

## Overview

This project has evolved from a simple script runner into a valid **Task Scheduling System**. It allows users to:
1.  **Run Python scripts** on demand via a web interface.
2.  **Schedule tasks** to run at specific times in the background.
3.  **Manage and visualize** execution history and logs.
4.  **Download generated data** files automatically.

## Tech Stack

### Backend
-   **Python 3.x**: Core logic and runtime env.
-   **Flask**: Lightweight web server for the UI and API.
-   **SQLite**: Relational database for storing scheduled tasks and execution history.
-   **Threading**: For background task execution (polling scheduler).
-   **Subprocess**: To execute user scripts safely in separate processes.

### Frontend
-   **HTML5 & CSS3**: Custom, responsive, dark-themed UI (no external frameworks).
-   **JavaScript (Vanilla)**: Dynamic interactions (AJAX polling, tab switching, file uploads).

### Core Libraries
-   `logging`: Comprehensive system logging.
-   `uuid`: Unique file handling for concurrent script execution.

## Project Structure

```
project/
│-- app.py               # Flask Application (Server & Routes)
│-- db.py                # Database Manager (SQLite)
│-- scheduler.py         # Background Task Scheduler
│-- runner.py            # Script Execution Engine
│-- data_manager.py      # File system utilities
│-- logger.py            # Centralized logging configuration
│
│-- templates/
│   └── index.html       # Single-Page Application (SPA) structure
│
│-- static/
│   ├── style.css        # Premium Dark Mode Styles
│   └── script.js        # Client-side logic
│
│-- logs/                # System logs
│-- data/                # User script output files
└── tasks.db             # SQLite Database file
```

## Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install flask
    ```
3.  Run the application:
    ```bash
    python app.py
    ```

## Usage

1.  **Task Manager (Home)**:
    -   Enter a Task Title and Select a Time.
    -   Write your script in the text box OR upload a `.py` file.
    -   Click **Schedule Task**.
    -   View status (Pending -> Running -> Completed) in the table below.

2.  **Logs**:
    -   Click the "Logs" tab to see real-time output from the system and your scripts.

3.  **Files**:
    -   Any file your script saves to the `data/` directory will appear here for download.

## Logic Flow

1.  **User schedules a task** -> Saved to `tasks` table in SQLite.
2.  **Scheduler Loop** (background thread) polls DB every 5 seconds.
3.  If `current_time >= task_time`, the **Runner** executes the script.
4.  Runner creates a **unique temporary file** for the script to avoid collisions.
5.  Output/Error is captured and saved to the `executions` table.
6.  UI updates status automatically via polling.
