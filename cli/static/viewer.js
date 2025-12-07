// ivai Workspace Viewer JavaScript
class WorkspaceViewer {
    constructor() {
        this.currentTab = 'cvs';
        this.currentCV = null;
        this.currentReport = null;
        this.currentTask = null;
        this.activeTaskElement = null;
        this.taskCache = [];
        this.stylingConfig = {};

        this.cacheElements();
        this.setupEventListeners();
        this.loadInitialData();
    }

    cacheElements() {
        this.tabButtons = document.querySelectorAll('.tab-button');
        this.panels = document.querySelectorAll('.panel');

        this.cvSelector = document.getElementById('cv-selector');
        this.cvRefresh = document.getElementById('cv-refresh');
        this.cvExport = document.getElementById('cv-export');
        this.cvPreview = document.getElementById('cv-preview');

        this.reportSelector = document.getElementById('report-selector');
        this.reportRefresh = document.getElementById('report-refresh');
        this.reportPreview = document.getElementById('report-preview');

        this.taskRefresh = document.getElementById('task-refresh');
        this.taskList = document.getElementById('task-list');
        this.taskDetail = document.getElementById('task-detail');
        this.instructionPreview = document.getElementById('instruction-preview');
        this.instructionRefresh = document.getElementById('instruction-refresh');
        this.jobDescription = document.getElementById('job-description');

        this.stylingControls = document.getElementById('styling-controls');
    }

    setupEventListeners() {
        this.tabButtons.forEach(button => {
            button.addEventListener('click', () => this.switchTab(button.dataset.tab));
        });

        this.cvSelector.addEventListener('change', (event) => {
            this.loadCV(event.target.value);
        });

        this.cvRefresh.addEventListener('click', () => this.loadCVs());

        this.cvExport.addEventListener('click', () => this.exportPDF());

        document.getElementById('styling-btn').addEventListener('click', () => {
            this.toggleStylingControls();
        });

        document.getElementById('apply-styling').addEventListener('click', () => {
            this.applyStyling();
        });

        document.getElementById('reset-styling').addEventListener('click', () => {
            this.resetStyling();
        });

        document.getElementById('font-size').addEventListener('input', (event) => {
            document.getElementById('font-size-value').textContent = event.target.value + 'pt';
        });

        document.getElementById('line-height').addEventListener('input', (event) => {
            document.getElementById('line-height-value').textContent = event.target.value;
        });

        document.getElementById('margin').addEventListener('input', (event) => {
            document.getElementById('margin-value').textContent = event.target.value + 'in';
        });

        this.reportSelector.addEventListener('change', (event) => {
            this.loadReport(event.target.value);
        });

        this.reportRefresh.addEventListener('click', () => this.loadReports());

        this.taskRefresh.addEventListener('click', () => this.loadTasks(true));

        this.instructionRefresh.addEventListener('click', () => {
            if (this.currentTask) {
                this.loadTaskInstructions(this.currentTask, true);
            }
        });
    }

    async loadInitialData() {
        await Promise.allSettled([
            this.loadCVs(),
            this.loadReports(),
            this.loadTasks()
        ]);

        await this.loadStylingConfig();
    }

    switchTab(tab) {
        if (!tab || tab === this.currentTab) {
            return;
        }

        this.currentTab = tab;
        this.tabButtons.forEach(button => {
            button.classList.toggle('active', button.dataset.tab === tab);
        });

        this.panels.forEach(panel => {
            panel.classList.toggle('active', panel.id === `panel-${tab}`);
        });

        if (tab === 'tasks' && this.taskCache.length === 0) {
            this.loadTasks();
        }
    }

    /* ====================== CV PANEL ====================== */
    async loadCVs() {
        try {
            const response = await fetch('/api/cvs');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load CVs: ' + data.error, this.cvPreview);
                return;
            }

            this.populateSelector(this.cvSelector, data.cvs, 'Select a CV...');

            if (this.currentCV) {
                const stillPresent = data.cvs.some(cv => cv.filename === this.currentCV);
                if (!stillPresent) {
                    this.currentCV = null;
                    this.cvPreview.innerHTML = '';
                    this.cvExport.disabled = true;
                }
            }
        } catch (error) {
            this.showError('Error loading CVs: ' + error.message, this.cvPreview);
        }
    }

    async loadCV(filename) {
        if (!filename) {
            this.cvPreview.innerHTML = '';
            this.cvExport.disabled = true;
            this.currentCV = null;
            return;
        }

        try {
            const response = await fetch(`/api/cv/${filename}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load CV: ' + data.error, this.cvPreview);
                return;
            }

            this.currentCV = filename;
            this.renderMarkdown(this.cvPreview, data.content);
            this.cvExport.disabled = false;
            this.applyStyling();
        } catch (error) {
            this.showError('Error loading CV: ' + error.message, this.cvPreview);
        }
    }

    async exportPDF() {
        if (!this.currentCV) {
            return;
        }

        try {
            const response = await fetch(`/api/export/${this.currentCV}`);

            if (!response.ok) {
                const error = await response.json();
                this.showError('Failed to export PDF: ' + error.error, this.cvPreview);
                return;
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = this.currentCV.replace('.md', '.pdf');
            document.body.appendChild(link);
            link.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(link);
        } catch (error) {
            this.showError('Error exporting PDF: ' + error.message, this.cvPreview);
        }
    }

    /* ====================== REPORT PANEL ====================== */
    async loadReports() {
        try {
            const response = await fetch('/api/reports');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load reports: ' + data.error, this.reportPreview);
                return;
            }

            this.populateSelector(this.reportSelector, data.reports, 'Select a report...');

            if (this.currentReport) {
                const stillPresent = data.reports.some(report => report.filename === this.currentReport);
                if (!stillPresent) {
                    this.currentReport = null;
                    this.reportPreview.innerHTML = '<div class="placeholder">Select a report to view its content.</div>';
                }
            }
        } catch (error) {
            this.showError('Error loading reports: ' + error.message, this.reportPreview);
        }
    }

    async loadReport(filename) {
        if (!filename) {
            this.reportPreview.innerHTML = '<div class="placeholder">Select a report to view its content.</div>';
            this.currentReport = null;
            return;
        }

        try {
            const response = await fetch(`/api/report/${filename}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load report: ' + data.error, this.reportPreview);
                return;
            }

            this.currentReport = filename;
            this.renderMarkdown(this.reportPreview, data.content);
        } catch (error) {
            this.showError('Error loading report: ' + error.message, this.reportPreview);
        }
    }

    /* ====================== TASK PANEL ====================== */
    async loadTasks(force = false) {
        if (force) {
            this.currentTask = null;
        }

        try {
            const response = await fetch('/api/tasks');
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load tasks: ' + data.error, this.taskDetail);
                return;
            }

            this.taskCache = data.tasks || [];
            this.renderTaskList();
        } catch (error) {
            this.showError('Error loading tasks: ' + error.message, this.taskDetail);
        }
    }

    renderTaskList() {
        this.taskList.innerHTML = '';

        if (!this.taskCache.length) {
            this.taskList.innerHTML = '<div class="placeholder">No tasks available yet.</div>';
            this.clearTaskContext();
            return;
        }

        this.taskCache.forEach(task => {
            const button = document.createElement('button');
            button.className = 'task-item';
            button.dataset.taskId = task.task_id;
            button.innerHTML = this.buildTaskListItem(task);

            button.addEventListener('click', () => {
                this.selectTask(task.task_id, button);
            });

            this.taskList.appendChild(button);

            if (this.currentTask === task.task_id) {
                this.setActiveTaskElement(button);
            }
        });

        if (!this.currentTask) {
            const firstTask = this.taskCache[0];
            if (firstTask) {
                const firstButton = this.taskList.querySelector('.task-item');
                this.selectTask(firstTask.task_id, firstButton);
            }
        }
    }

    buildTaskListItem(task) {
        const statusClass = `status-${task.status}`;
        const priorityClass = `priority-${task.priority}`;

        const badges = [
            `<span class="badge ${statusClass}">${this.formatLabel(task.status)}</span>`,
            `<span class="badge ${priorityClass}">${this.formatLabel(task.priority)}</span>`
        ];

        if (task.company) {
            badges.push(`<span class="badge">${this.escapeHtml(task.company)}</span>`);
        }

        return `
            <div class="title">${this.escapeHtml(task.title)}</div>
            <div class="meta">
                ${badges.join('')}
            </div>
        `;
    }

    async selectTask(taskId, element) {
        if (!taskId || taskId === this.currentTask) {
            if (element) {
                this.setActiveTaskElement(element);
            }
            return;
        }

        this.currentTask = taskId;
        this.setActiveTaskElement(element);
        this.instructionRefresh.disabled = false;
        this.instructionRefresh.dataset.taskId = taskId;

        this.taskDetail.innerHTML = '<div class="placeholder">Loading task details...</div>';
        this.instructionPreview.innerHTML = '<div class="placeholder">Loading instructions...</div>';
        this.jobDescription.innerHTML = '<div class="placeholder">Loading job description...</div>';

        try {
            const response = await fetch(`/api/tasks/${taskId}`);
            const data = await response.json();

            if (!data.success) {
                this.showError('Failed to load task: ' + data.error, this.taskDetail);
                return;
            }

            this.renderTaskDetail(data.task);
            await Promise.allSettled([
                this.loadTaskInstructions(taskId),
                this.loadJobDescription(taskId)
            ]);
        } catch (error) {
            this.showError('Error loading task: ' + error.message, this.taskDetail);
        }
    }

    async loadTaskInstructions(taskId, force = false) {
        if (!taskId) {
            this.instructionPreview.innerHTML = '<div class="placeholder">Select a task to load instructions.</div>';
            return;
        }

        if (force) {
            this.instructionPreview.innerHTML = '<div class="placeholder">Refreshing instructions...</div>';
        }

        try {
            const response = await fetch(`/api/tasks/${taskId}/instructions`);
            const data = await response.json();

            if (!data.success) {
                this.instructionPreview.innerHTML = '<div class="error">Unable to load instructions.</div>';
                return;
            }

            if (data.instructions_markdown) {
                this.renderMarkdown(this.instructionPreview, data.instructions_markdown);
            } else {
                this.instructionPreview.innerHTML = '<div class="placeholder">No instructions available yet.</div>';
            }
        } catch (error) {
            this.instructionPreview.innerHTML = `<div class="error">Error loading instructions: ${this.escapeHtml(error.message)}</div>`;
        }
    }

    async loadJobDescription(taskId) {
        if (!taskId) {
            this.jobDescription.innerHTML = '<div class="placeholder">Select a task to view job description.</div>';
            return;
        }

        try {
            const response = await fetch(`/api/tasks/${taskId}/job-description`);
            const data = await response.json();

            if (!data.success) {
                this.jobDescription.innerHTML = '<div class="placeholder">Job description not available.</div>';
                return;
            }

            this.renderJobDescription(data.job_description);
        } catch (error) {
            this.jobDescription.innerHTML = `<div class="error">Error loading job description: ${this.escapeHtml(error.message)}</div>`;
        }
    }

    renderTaskDetail(task) {
        if (!task) {
            this.taskDetail.innerHTML = '<div class="placeholder">Task details unavailable.</div>';
            return;
        }

        const jobProfile = task.job_profile || {};
        const metrics = jobProfile.metrics || {};

        const metaItems = [
            this.metaItem('Status', this.formatLabel(task.status)),
            this.metaItem('Priority', this.formatLabel(task.priority)),
            this.metaItem('Assignee', task.assignee || 'Unassigned'),
            this.metaItem('Updated', this.formatDate(task.updated_at)),
            this.metaItem('Due Date', this.formatDate(task.due_date)),
            this.metaItem('Estimated Hours', this.formatNumber(task.estimated_hours)),
            this.metaItem('Actual Hours', this.formatNumber(task.actual_hours))
        ];

        if (jobProfile.company || jobProfile.role) {
            metaItems.push(this.metaItem('Company', jobProfile.company || '—'));
            metaItems.push(this.metaItem('Role', jobProfile.role || '—'));
        }

        const tags = (task.tags || []).map(tag => `<span class="tag">${this.escapeHtml(tag)}</span>`).join('');

        let metricsHtml = '';
        if (Object.keys(metrics).length) {
            const items = [];
            if (metrics.match_score !== undefined && metrics.match_score !== null) {
                items.push(`<li><strong>Match Score:</strong> ${this.formatNumber(metrics.match_score)}%</li>`);
            }
            if (Array.isArray(metrics.skills_alignment) && metrics.skills_alignment.length) {
                items.push(`<li><strong>Aligned:</strong> ${metrics.skills_alignment.map(item => this.escapeHtml(item)).join(', ')}</li>`);
            }
            if (Array.isArray(metrics.skills_gaps) && metrics.skills_gaps.length) {
                items.push(`<li><strong>Gaps:</strong> ${metrics.skills_gaps.map(item => this.escapeHtml(item)).join(', ')}</li>`);
            }
            if (metrics.notes) {
                items.push(`<li><strong>Notes:</strong> ${this.escapeHtml(metrics.notes)}</li>`);
            }

            if (items.length) {
                metricsHtml = `
                    <div class="task-section">
                        <h3>Completion Metrics</h3>
                        <ul>${items.join('')}</ul>
                    </div>
                `;
            }
        }

        const descriptionHtml = task.description ? `
            <div class="task-section">
                <h3>Task Description</h3>
                <p>${this.escapeHtml(task.description)}</p>
            </div>
        ` : '';

        const jobProfileSummary = jobProfile.company || jobProfile.role || jobProfile.status ? `
            <div class="task-section">
                <h3>Job Profile</h3>
                <p>
                    ${jobProfile.role ? `<strong>Role:</strong> ${this.escapeHtml(jobProfile.role)}<br>` : ''}
                    ${jobProfile.company ? `<strong>Company:</strong> ${this.escapeHtml(jobProfile.company)}<br>` : ''}
                    ${jobProfile.status ? `<strong>Status:</strong> ${this.formatLabel(jobProfile.status)}<br>` : ''}
                    ${jobProfile.profile_id ? `<strong>Profile ID:</strong> ${this.escapeHtml(jobProfile.profile_id)}` : ''}
                </p>
            </div>
        ` : '';

        this.taskDetail.innerHTML = `
            <h2>${this.escapeHtml(task.title)}</h2>
            <div class="task-meta-grid">
                ${metaItems.join('')}
            </div>
            ${tags ? `<div class="tag-list">${tags}</div>` : ''}
            ${descriptionHtml}
            ${jobProfileSummary}
            ${metricsHtml}
        `;
    }

    renderJobDescription(jobDescription) {
        if (!jobDescription) {
            this.jobDescription.innerHTML = '<div class="placeholder">Job description not available.</div>';
            return;
        }

        const segments = [];
        if (jobDescription.title) {
            segments.push(`<h4>${this.escapeHtml(jobDescription.title)}</h4>`);
        }
        if (jobDescription.summary) {
            segments.push(`<p class="summary">${this.escapeHtml(jobDescription.summary)}</p>`);
        }

        if (jobDescription.content) {
            segments.push(`<pre>${this.escapeHtml(jobDescription.content)}</pre>`);
        } else {
            segments.push('<div class="placeholder">No job description text saved yet.</div>');
        }

        const paths = [];
        if (jobDescription.stored_path) {
            paths.push(`<li><strong>Stored:</strong> ${this.escapeHtml(jobDescription.stored_path)}</li>`);
        }
        if (jobDescription.text_path) {
            paths.push(`<li><strong>Text:</strong> ${this.escapeHtml(jobDescription.text_path)}</li>`);
        }
        if (jobDescription.source_path) {
            paths.push(`<li><strong>Source:</strong> ${this.escapeHtml(jobDescription.source_path)}</li>`);
        }

        if (paths.length) {
            segments.push(`<ul>${paths.join('')}</ul>`);
        }

        this.jobDescription.innerHTML = segments.join('');
    }

    clearTaskContext() {
        this.taskDetail.innerHTML = '<div class="placeholder">Select a task to view details.</div>';
        this.instructionPreview.innerHTML = '<div class="placeholder">Instructions will appear here.</div>';
        this.jobDescription.innerHTML = '<div class="placeholder">Job description preview will appear here.</div>';
        this.instructionRefresh.disabled = true;
    }

    setActiveTaskElement(element) {
        if (this.activeTaskElement) {
            this.activeTaskElement.classList.remove('active');
        }
        if (element) {
            element.classList.add('active');
            this.activeTaskElement = element;
        }
    }

    /* ====================== STYLING HELPERS ====================== */
    toggleStylingControls() {
        if (!this.stylingControls) {
            return;
        }
        this.stylingControls.style.display = this.stylingControls.style.display === 'none' ? 'block' : 'none';
    }

    applyStyling() {
        const fontFamily = document.getElementById('font-family').value;
        const fontSize = document.getElementById('font-size').value + 'pt';
        const lineHeight = document.getElementById('line-height').value;
        const margin = document.getElementById('margin').value + 'in';
        const pageBreaks = document.getElementById('page-breaks').checked;

        if (this.cvPreview) {
            this.cvPreview.style.fontFamily = fontFamily;
            this.cvPreview.style.fontSize = fontSize;
            this.cvPreview.style.lineHeight = lineHeight;
            this.cvPreview.style.padding = margin;

            this.cvPreview.querySelectorAll('h2').forEach((heading) => {
                heading.style.pageBreakBefore = pageBreaks ? 'always' : 'auto';
            });
        }

        this.stylingConfig = {
            fontFamily,
            fontSize,
            lineHeight,
            margin,
            pageBreaks
        };

        this.saveStylingConfig();
    }

    resetStyling() {
        document.getElementById('font-family').value = 'Trebuchet MS, Arial, sans-serif';
        document.getElementById('font-size').value = '10';
        document.getElementById('line-height').value = '1.6';
        document.getElementById('margin').value = '0.75';
        document.getElementById('page-breaks').checked = true;

        document.getElementById('font-size-value').textContent = '10pt';
        document.getElementById('line-height-value').textContent = '1.6';
        document.getElementById('margin-value').textContent = '0.75in';

        this.applyStyling();
    }

    async loadStylingConfig() {
        try {
            const response = await fetch('/api/styling');
            const data = await response.json();

            if (data.success) {
                this.stylingConfig = data.styling;
                this.applyStylingConfig();
            }
        } catch (error) {
            console.log('Using default styling config');
        }
    }

    applyStylingConfig() {
        if (this.stylingConfig.fontFamily) {
            document.getElementById('font-family').value = this.stylingConfig.fontFamily;
        }
        if (this.stylingConfig.fontSize) {
            const size = parseFloat(this.stylingConfig.fontSize);
            document.getElementById('font-size').value = size;
            document.getElementById('font-size-value').textContent = size + 'pt';
        }
        if (this.stylingConfig.lineHeight) {
            document.getElementById('line-height').value = this.stylingConfig.lineHeight;
            document.getElementById('line-height-value').textContent = this.stylingConfig.lineHeight;
        }
        if (this.stylingConfig.margin) {
            const margin = parseFloat(this.stylingConfig.margin);
            document.getElementById('margin').value = margin;
            document.getElementById('margin-value').textContent = margin + 'in';
        }
        if (this.stylingConfig.pageBreaks !== undefined) {
            document.getElementById('page-breaks').checked = this.stylingConfig.pageBreaks;
        }

        this.applyStyling();
    }

    async saveStylingConfig() {
        try {
            await fetch('/api/styling', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(this.stylingConfig)
            });
        } catch (error) {
            console.log('Failed to persist styling preferences:', error);
        }
    }

    /* ====================== UTILITIES ====================== */
    populateSelector(selector, items, placeholder) {
        selector.innerHTML = `<option value="">${placeholder}</option>`;

        (items || []).forEach(item => {
            const option = document.createElement('option');
            option.value = item.filename;
            option.textContent = item.name;
            selector.appendChild(option);
        });
    }

    renderMarkdown(target, markdown) {
        if (!target) {
            return;
        }

        if (!markdown) {
            target.innerHTML = '<div class="placeholder">No content available.</div>';
            return;
        }

        target.innerHTML = marked.parse(markdown);
    }

    metaItem(label, value) {
        return `
            <div class="meta-item">
                <span>${this.escapeHtml(label)}</span>
                <strong>${this.escapeHtml(value || '—')}</strong>
            </div>
        `;
    }

    formatLabel(label) {
        if (!label) {
            return '—';
        }
        return label
            .toString()
            .replace(/[_-]/g, ' ')
            .replace(/\b\w/g, (char) => char.toUpperCase());
    }

    formatDate(value) {
        if (!value) {
            return 'Not set';
        }
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) {
            return value;
        }
        return date.toLocaleString();
    }

    formatNumber(value) {
        if (value === undefined || value === null) {
            return '—';
        }
        const number = Number(value);
        if (Number.isNaN(number)) {
            return value;
        }
        return number % 1 === 0 ? number.toString() : number.toFixed(1);
    }

    escapeHtml(text) {
        if (!text && text !== 0) {
            return '';
        }
        return text
            .toString()
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    showError(message, target) {
        const element = target || this.cvPreview;
        if (!element) {
            return;
        }
        element.innerHTML = `<div class="error">${this.escapeHtml(message)}</div>`;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new WorkspaceViewer();
});