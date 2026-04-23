document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const browseBtn = document.getElementById('browseBtn');
    const fileInfo = document.getElementById('fileInfo');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const loadingState = document.getElementById('loadingState');
    const resultsPanel = document.getElementById('resultsPanel');
    
    let selectedFile = null;
    let analysisResult = null;
    let doughnutChartInstance = null;
    let barChartInstance = null;

    // About Panel Toggle
    const aboutHeader = document.getElementById('aboutHeader');
    const aboutContent = document.getElementById('aboutContent');
    const aboutIcon = document.getElementById('aboutIcon');
    
    aboutHeader.addEventListener('click', () => {
        aboutContent.classList.toggle('open');
        aboutIcon.textContent = aboutContent.classList.contains('open') ? '▲' : '▼';
    });

    // File Upload Logic
    browseBtn.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    function handleFileSelect(file) {
        const validExtensions = ['.docx', '.pdf', '.txt'];
        const ext = '.' + file.name.split('.').pop().toLowerCase();
        
        if (!validExtensions.includes(ext)) {
            alert('Invalid file type. Please upload a .docx, .pdf, or .txt file.');
            return;
        }
        
        if (file.size > 10 * 1024 * 1024) {
            alert('File size exceeds 10MB limit.');
            return;
        }

        selectedFile = file;
        const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
        fileInfo.textContent = `Selected: ${file.name} (${sizeMB} MB)`;
        analyzeBtn.style.display = 'inline-block';
        
        // Hide previous results
        resultsPanel.style.display = 'none';
    }

    // Analysis Logic
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        const formData = new FormData();
        formData.append('contract', selectedFile);

        uploadArea.style.display = 'none';
        loadingState.style.display = 'block';
        resultsPanel.style.display = 'none';

        try {
            const response = await fetch('http://localhost:8000/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Analysis failed');
            }

            analysisResult = await response.json();
            renderResults(analysisResult);
            
            loadingState.style.display = 'none';
            resultsPanel.style.display = 'block';
            uploadArea.style.display = 'block';
            
            // Reset upload area
            fileInfo.textContent = '';
            analyzeBtn.style.display = 'none';
            selectedFile = null;
            fileInput.value = '';

        } catch (error) {
            alert('Error analysing contract: ' + error.message);
            loadingState.style.display = 'none';
            uploadArea.style.display = 'block';
        }
    });

    // Render Results
    function renderResults(data) {
        // Document Score & Overall Risk
        document.getElementById('docScore').textContent = data.document_risk_score;
        document.getElementById('docScore').className = `score-number text-${data.overall_risk_level}`;
        
        const badge = document.getElementById('overallRiskBadge');
        badge.textContent = `${data.overall_risk_level.charAt(0).toUpperCase() + data.overall_risk_level.slice(1)} Risk`;
        badge.className = `risk-badge bg-${data.overall_risk_level}`;

        // Counters
        document.getElementById('countCritical').textContent = data.risk_summary.critical;
        document.getElementById('countHigh').textContent = data.risk_summary.high;
        document.getElementById('countMedium').textContent = data.risk_summary.medium;
        document.getElementById('countLow').textContent = data.risk_summary.low;

        // Render Clauses
        const clauseList = document.getElementById('clauseList');
        clauseList.innerHTML = '';

        data.clauses.forEach(clause => {
            const card = document.createElement('div');
            card.className = `clause-card ${clause.risk_level}`;
            
            // Generate score bars
            const risks = ['critical', 'high', 'medium', 'low'];
            let barsHtml = '';
            risks.forEach(r => {
                const height = clause.scores[r] || 0;
                barsHtml += `
                    <div style="display:flex; flex-direction:column; align-items:center;">
                        <div class="score-bar-wrapper">
                            <div class="score-bar ${r}" style="height: ${height}%"></div>
                        </div>
                        <div class="score-bar-label">${r.charAt(0).toUpperCase()}</div>
                    </div>
                `;
            });

            const truncatedText = clause.text.length > 200 ? clause.text.substring(0, 200) + '...' : clause.text;

            card.innerHTML = `
                <div class="clause-header">
                    <div class="clause-title">${clause.id}: ${clause.heading}</div>
                    <div class="risk-badge bg-${clause.risk_level}">${clause.risk_level.toUpperCase()}</div>
                </div>
                <div class="clause-text">"${truncatedText}"</div>
                <div class="clause-footer">
                    <div class="confidence-score">Confidence: ${clause.confidence.toFixed(1)}%</div>
                    <div class="score-bars">
                        ${barsHtml}
                    </div>
                </div>
            `;
            clauseList.appendChild(card);
        });

        renderCharts(data);
    }

    // Charts
    function renderCharts(data) {
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.font.family = "'Inter', sans-serif";

        const riskColors = {
            critical: '#ef4444',
            high: '#f97316',
            medium: '#eab308',
            low: '#22c55e'
        };

        // Doughnut Chart
        const ctxDoughnut = document.getElementById('doughnutChart').getContext('2d');
        if (doughnutChartInstance) doughnutChartInstance.destroy();

        doughnutChartInstance = new Chart(ctxDoughnut, {
            type: 'doughnut',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    data: [
                        data.risk_summary.critical,
                        data.risk_summary.high,
                        data.risk_summary.medium,
                        data.risk_summary.low
                    ],
                    backgroundColor: [
                        riskColors.critical,
                        riskColors.high,
                        riskColors.medium,
                        riskColors.low
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'right' },
                    title: { display: true, text: 'Risk Distribution' }
                }
            }
        });

        // Bar Chart (Confidence of top 10 clauses)
        const topClauses = data.clauses.slice(0, 10);
        const ctxBar = document.getElementById('barChart').getContext('2d');
        if (barChartInstance) barChartInstance.destroy();

        barChartInstance = new Chart(ctxBar, {
            type: 'bar',
            data: {
                labels: topClauses.map(c => c.id),
                datasets: [{
                    label: 'Confidence (%)',
                    data: topClauses.map(c => c.confidence),
                    backgroundColor: topClauses.map(c => riskColors[c.risk_level]),
                    borderWidth: 0
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    title: { display: true, text: 'Top 10 Clauses Confidence' }
                },
                scales: {
                    x: { beginAtZero: true, max: 100 }
                }
            }
        });
    }

    // Export Functions
    document.getElementById('exportCsvBtn').addEventListener('click', () => {
        if (!analysisResult) return;
        
        let csv = 'ID,Heading,Risk Level,Confidence,Critical Score,High Score,Medium Score,Low Score,Text\n';
        
        analysisResult.clauses.forEach(c => {
            const textEscaped = '"' + c.text.replace(/"/g, '""') + '"';
            const headingEscaped = '"' + c.heading.replace(/"/g, '""') + '"';
            csv += `${c.id},${headingEscaped},${c.risk_level},${c.confidence},${c.scores.critical},${c.scores.high},${c.scores.medium},${c.scores.low},${textEscaped}\n`;
        });

        const blob = new Blob([csv], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `lexguard_report_${analysisResult.filename}.csv`;
        a.click();
        window.URL.revokeObjectURL(url);
    });

    document.getElementById('exportJsonBtn').addEventListener('click', () => {
        if (!analysisResult) return;
        
        const dataStr = JSON.stringify(analysisResult, null, 2);
        const blob = new Blob([dataStr], { type: 'application/json' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `lexguard_report_${analysisResult.filename}.json`;
        a.click();
        window.URL.revokeObjectURL(url);
    });
});
