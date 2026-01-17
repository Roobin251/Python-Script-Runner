document.addEventListener('DOMContentLoaded', () => {
    // Runner elements removed
    const logsContainer = document.getElementById('logs-container');
    const clearLogsBtn = document.getElementById('clear-logs-btn');
    const dataList = document.getElementById('data-list');
    const refreshDataBtn = document.getElementById('refresh-data-btn');

    const navItems = document.querySelectorAll('.nav-item');
    const views = document.querySelectorAll('.view');

    let isRunning = false;
    let logInterval;

    // Initial load
    fetchLogs();
    fetchDataFiles();

    // Start polling logs
    startLogPolling();

    // Tab Switching Logic
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const targetId = item.getAttribute('data-target');

            // Active Nav
            navItems.forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            // Show View
            views.forEach(v => {
                if (v.id === targetId) {
                    v.classList.remove('hidden');
                } else {
                    v.classList.add('hidden');
                }
            });
        });
    });

    if (refreshDataBtn) {
        refreshDataBtn.addEventListener('click', fetchDataFiles);
    }





    // Clear Logs
    clearLogsBtn.addEventListener('click', async () => {
        try {
            await fetch('/clear_logs', { method: 'POST' });
            logsContainer.innerHTML = '';
        } catch (error) {
            console.error('Error clearing logs:', error);
        }
    });

    // Fetch Logs
    async function fetchLogs() {
        try {
            const response = await fetch('/logs');
            const data = await response.json();

            if (data.logs) {
                // Formatting logs with colors if possible
                const formattedLogs = formatLogs(data.logs);
                // Only update if content changed to prevent jitter (simple check)
                if (logsContainer.innerHTML !== formattedLogs) {
                    const wasAtBottom = isScrolledToBottom(logsContainer);
                    logsContainer.innerHTML = formattedLogs;

                    if (wasAtBottom || isRunning) {
                        scrollToBottom();
                    }
                }
            }
        } catch (error) {
            console.error('Error fetching logs:', error);
        }
    }

    // Format logs for display
    function formatLogs(rawLogs) {
        // Safe escape
        let safe = rawLogs.replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");

        // Simple heuristic highlighting
        return safe.split('\n').map(line => {
            if (line.includes('ERROR') || line.includes('Error:') || line.includes('Exception')) return `<span class="error">${line}</span>`;
            if (line.includes('WARNING')) return `<span class="warning">${line}</span>`;
            if (line.includes('INFO')) return `<span class="info">${line}</span>`;
            return line;
        }).join('\n');
    }

    // Fetch Data Files
    async function fetchDataFiles() {
        try {
            const response = await fetch('/data');
            const data = await response.json();

            renderFileList(data.files);
        } catch (error) {
            console.error('Error fetching data files:', error);
        }
    }

    function renderFileList(files) {
        if (!files || files.length === 0) {
            dataList.innerHTML = '<li style="padding: 1.5rem; text-align: center; color: var(--text-secondary);">No output files yet.</li>';
            return;
        }

        dataList.innerHTML = files.map(file => `
            <li class="data-item">
                <div class="file-info">
                    <span class="file-icon">📄</span>
                    <span class="file-name">${file.name}</span>
                </div>
                <a href="/download/${file.name}" class="file-download" download>Download</a>
            </li>
        `).join('');
    }

    // Helper: Polling
    function startLogPolling() {
        // Poll every 1 second
        logInterval = setInterval(fetchLogs, 1000);
    }



    // --- Task Manager Logic ---
    const scheduleBtn = document.getElementById('schedule-btn');
    const taskTitleInput = document.getElementById('task-title');
    const taskTimeInput = document.getElementById('task-time');
    const tasksListBody = document.getElementById('tasks-list-body');
    const historyListBody = document.getElementById('history-list-body');
    const refreshTasksBtn = document.getElementById('refresh-tasks-btn');

    if (scheduleBtn) {
        scheduleBtn.addEventListener('click', async () => {
            const title = taskTitleInput.value;
            const time = taskTimeInput.value;
            const script = codeEditor.value;

            if (!title || !time || !script.trim()) {
                alert("Please fill in Title, Time and ensure there is a script.");
                return;
            }

            try {
                const response = await fetch('/api/tasks', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ title, script, time })
                });

                if (response.ok) {
                    alert("Task Scheduled!");
                    taskTitleInput.value = '';
                    taskTimeInput.value = '';
                    fetchTasks();
                } else {
                    alert("Failed to schedule task.");
                }
            } catch (e) {
                console.error("Schedule Error:", e);
            }
        });
    }

    if (refreshTasksBtn) {
        refreshTasksBtn.addEventListener('click', () => {
            fetchTasks();
            fetchHistory();
        });
    }

    async function fetchTasks() {
        if (!tasksListBody) return;
        try {
            const response = await fetch('/api/tasks');
            const data = await response.json();

            tasksListBody.innerHTML = data.tasks.map(t => `
                <tr>
                    <td>${t.title}</td>
                    <td>${t.time}</td>
                    <td><span class="status status-${t.status.toLowerCase()}">${t.status}</span></td>
                </tr>
            `).join('');
        } catch (e) {
            console.error("Fetch Tasks Error:", e);
        }
    }

    async function fetchHistory() {
        if (!historyListBody) return;
        try {
            const response = await fetch('/api/history');
            const data = await response.json();

            historyListBody.innerHTML = data.history.map(h => `
                <tr>
                    <td>${h.title}</td>
                    <td>${h.start}</td>
                    <td><span class="status status-${h.status.toLowerCase()}">${h.status}</span></td>
                    <td style="font-family: monospace; font-size: 0.8rem;">${h.output ? 'Has Output' : h.error ? 'Error' : '-'}</td>
                </tr>
            `).join('');
        } catch (e) {
            console.error("Fetch History Error:", e);
        }
    }

    // Initial Poll for Tasks
    fetchTasks();
    fetchHistory();
    // Poll Tasks every 5 seconds
    setInterval(() => {
        fetchTasks();
        fetchHistory();
    }, 5000);

    // Helper: Scroll
    function scrollToBottom() {
        logsContainer.scrollTop = logsContainer.scrollHeight;
    }

    function isScrolledToBottom(el) {
        return Math.abs(el.scrollHeight - el.scrollTop - el.clientHeight) < 50;
    }
});
