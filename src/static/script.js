// --- UTILS ---
function showToast(msg) {
    const t = document.getElementById("toast");
    if (!t) return;
    t.innerText = msg;
    t.classList.add("show");
    setTimeout(() => t.classList.remove("show"), 3000);
}

function resetZoom(chartId) {
    const chart = Chart.getChart(chartId);
    if (chart) chart.resetZoom();
}

// --- EXPORT FUNCTIONS ---
function downloadChart(chartId) {
    const canvas = document.getElementById(chartId);
    if (!canvas) return;
    const link = document.createElement('a');
    link.download = 'chart.png';
    link.href = canvas.toDataURL();
    link.click();
    showToast("Chart Downloaded!");
}

function downloadCSV(tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;
    let csv = [];
    const rows = table.querySelectorAll('tr');
    for (let i = 0; i < rows.length; i++) {
        let row = [], cols = rows[i].querySelectorAll("td, th");
        for (let j = 0; j < cols.length; j++)
            row.push(cols[j].innerText.replace(/,/g, '').replace('KES ', ''));
        csv.push(row.join(","));
    }
    const link = document.createElement("a");
    link.href = window.URL.createObjectURL(new Blob([csv.join("\n")], { type: "text/csv" }));
    link.download = 'data.csv';
    link.click();
    showToast("CSV Downloaded!");
}

// --- ADVANCED CHART LOGIC ---

// 1. Create Gradient for Profit/Loss (Red below 0, Green above 0)
function getProfitLossGradient(ctx, chartArea) {
    if (!chartArea) return null;
    const chartHeight = chartArea.bottom - chartArea.top;
    // We need to find where "0" is on the Y axis relative to the canvas
    const scale = ctx.chart.scales.y;
    const zeroPixel = scale.getPixelForValue(0);
    
    // Create gradient
    const gradient = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
    
    // Calculate stop position (0 to 1) for where "0" is
    let stop = (zeroPixel - chartArea.top) / chartHeight;
    
    // Clamp stop to 0-1 range to prevent errors if graph is all positive or all negative
    stop = Math.max(0, Math.min(1, stop));

    gradient.addColorStop(0, 'rgba(16, 185, 129, 0.4)'); // Green (Top)
    gradient.addColorStop(stop, 'rgba(16, 185, 129, 0.1)'); // Green (Fade to 0)
    gradient.addColorStop(stop, 'rgba(239, 68, 68, 0.1)'); // Red (Fade from 0)
    gradient.addColorStop(1, 'rgba(239, 68, 68, 0.4)'); // Red (Bottom)
    
    return gradient;
}

// 2. Find Break-Even Point for Annotation
function getBreakEvenPoint(data) {
    // Find first month where profit > 0
    const index = data.findIndex(val => val >= 0);
    if (index > 0) {
        // Create a dataset that is null everywhere except the break-even point
        const pointData = new Array(data.length).fill(null);
        pointData[index] = data[index];
        return pointData;
    }
    return null;
}

const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
        mode: 'index',
        intersect: false,
    },
    plugins: {
        zoom: {
            zoom: { wheel: { enabled: true }, pinch: { enabled: true }, mode: 'x' },
            pan: { enabled: true, mode: 'x' }
        },
        tooltip: {
            backgroundColor: 'rgba(255, 255, 255, 0.9)',
            titleColor: '#111827',
            bodyColor: '#4b5563',
            borderColor: '#e5e7eb',
            borderWidth: 1,
            callbacks: {
                label: function (context) {
                    let label = context.dataset.label || '';
                    if (label) label += ': ';
                    if (context.parsed.y !== null) {
                        label += 'KES ' + context.parsed.y.toLocaleString();
                    }
                    return label;
                }
            }
        },
        legend: {
            labels: { usePointStyle: true, boxWidth: 8 }
        }
    },
    scales: {
        x: { grid: { display: false } },
        y: {
            grid: { color: (ctx) => ctx.tick.value === 0 ? '#374151' : '#e5e7eb', lineWidth: (ctx) => ctx.tick.value === 0 ? 2 : 1 }, // Bold zero line
            ticks: { callback: function(value) { return 'KES ' + value.toLocaleString(); } }
        }
    }
};

// --- INITIALIZATION ---
document.addEventListener("DOMContentLoaded", function () {
    
    // PWA & Inputs
    if ('serviceWorker' in navigator) navigator.serviceWorker.register("/static/service-worker.js");

    document.querySelectorAll('.currency-input').forEach(input => {
        const fmt = (v) => v ? 'KES ' + Number(v.replace(/[^0-9.-]/g, '')).toLocaleString() : '';
        if (input.value && !input.value.includes('KES')) input.value = fmt(input.value);
        input.addEventListener('focus', function () { this.value = this.value.replace(/[^0-9.-]/g, ''); });
        input.addEventListener('blur', function () { this.value = fmt(this.value); });
    });

    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', () => {
            form.querySelectorAll('input').forEach(i => i.value = i.value.replace(/[^0-9.-]/g, ''));
        });
    });

    // --- CHART RENDERING ---
    function getData(id) { const el = document.getElementById(id); return el ? JSON.parse(el.textContent) : null; }
    const res = getData('data-results');
    const resA = getData('data-a');
    const resB = getData('data-b');

    // 1. SIMULATOR CHART (With Profit/Loss Zones & Break-Even Star)
    const ctxSim = document.getElementById('chartSim');
    if (ctxSim && res) {
        const labels = res.map(r => 'Month ' + r.month);
        const profitData = res.map(r => r.cumulative_profit);
        const bePoint = getBreakEvenPoint(profitData);

        const datasets = [
            {
                label: 'Cumulative Profit',
                data: profitData,
                borderColor: '#2563eb',
                borderWidth: 2,
                // Scriptable background color for Gradient fill
                backgroundColor: function(context) {
                    const chart = context.chart;
                    const {ctx, chartArea} = chart;
                    if (!chartArea) return null;
                    return getProfitLossGradient(ctx, chartArea);
                },
                fill: true,
                tension: 0.4,
                pointRadius: 0, // Hide normal points for clean look
                pointHitRadius: 10
            }
        ];

        // If we found a break even point, add a star marker
        if (bePoint) {
            datasets.push({
                label: 'Break-Even Point',
                data: bePoint,
                borderColor: '#fbbf24', // Gold
                backgroundColor: '#fbbf24',
                pointStyle: 'star',
                pointRadius: 10, // Big star
                pointHoverRadius: 12
            });
        }

        new Chart(ctxSim, {
            type: 'line',
            data: { labels: labels, datasets: datasets },
            options: commonOptions
        });
    }

    // 2. SENSITIVITY CHART (Bar)
    const ctxSen = document.getElementById('chartSen');
    if (ctxSen && res) {
        new Chart(ctxSen, {
            type: 'bar',
            data: {
                labels: res.map(r => (r.change_percent > 0 ? '+' : '') + r.change_percent + '%'),
                datasets: [{
                    label: 'Final Profit',
                    data: res.map(r => r.final_cumulative_profit),
                    backgroundColor: res.map(r => r.final_cumulative_profit >= 0 ? '#10b981' : '#ef4444'),
                    borderRadius: 4
                }]
            },
            options: commonOptions
        });
    }

    // 3. COHORT CHART
    const ctxCoh = document.getElementById('chartCoh');
    if (ctxCoh && res) {
        new Chart(ctxCoh, {
            type: 'line',
            data: {
                labels: res.map(r => 'Month ' + r.month),
                datasets: [{
                    label: 'Active Users',
                    data: res.map(r => r.customers),
                    borderColor: '#8b5cf6', // Purple
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    fill: true
                }]
            },
            options: commonOptions
        });
    }

    // 4. COMPARE CHART (Dual Lines)
    const ctxComp = document.getElementById('chartComp');
    if (ctxComp && resA) {
        const nameEl = document.getElementById('scenario-names');
        const nameA = nameEl ? nameEl.dataset.a : 'Scenario A';
        const nameB = nameEl ? nameEl.dataset.b : 'Scenario B';

        new Chart(ctxComp, {
            type: 'line',
            data: {
                labels: resA.map(r => 'Month ' + r.month),
                datasets: [
                    {
                        label: nameA,
                        data: resA.map(r => r.cumulative_profit),
                        borderColor: '#2563eb', // Blue
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        tension: 0.3
                    },
                    {
                        label: nameB,
                        data: resB.map(r => r.cumulative_profit),
                        borderColor: '#ef4444', // Red
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        borderDash: [5, 5], // Dashed line for contrast
                        tension: 0.3
                    }
                ]
            },
            options: commonOptions
        });
    }

    // ============================================
    // CEOAI CHAT INTERFACE
    // ============================================
    
    const ceoaiToggle = document.getElementById('ceoai-toggle');
    const ceoaiWindow = document.getElementById('ceoai-window');
    const ceoaiClose = document.getElementById('ceoai-close');
    const ceoaiInput = document.getElementById('ceoai-input');
    const ceoaiSend = document.getElementById('ceoai-send');
    const ceoaiMessages = document.getElementById('ceoai-messages');

    // Toggle chat window
    if (ceoaiToggle) {
        ceoaiToggle.addEventListener('click', function() {
            ceoaiWindow.classList.toggle('show');
            if (ceoaiWindow.classList.contains('show')) {
                ceoaiInput.focus();
            }
        });
    }

    // Close chat window
    if (ceoaiClose) {
        ceoaiClose.addEventListener('click', function() {
            ceoaiWindow.classList.remove('show');
        });
    }

    // Send message function
    function sendCeoaiMessage() {
        const question = ceoaiInput.value.trim();

        if (!question) {
            addCeoaiMessage('Please type a question first.', 'ai');
            return;
        }

        // Add user message to chat
        addCeoaiMessage(question, 'user');

        // Clear input
        ceoaiInput.value = '';
        ceoaiInput.style.height = 'auto';

        // Disable send button while loading
        ceoaiSend.disabled = true;

        // Show typing indicator
        addCeoaiTyping();

        const simContext = {
            fixed_costs: Number(document.querySelector('[name="fixed_costs"]').value.replace(/[^0-9.-]/g, '')),
            price: Number(document.querySelector('[name="price"]').value.replace(/[^0-9.-]/g, '')),
            variable_cost: Number(document.querySelector('[name="variable_cost"]').value.replace(/[^0-9.-]/g, '')),
            initial_sales: Number(document.querySelector('[name="initial_sales"]').value.replace(/[^0-9.-]/g, '')),
            monthly_growth: Number(document.querySelector('[name="monthly_growth"]').value.replace(/[^0-9.-]/g, '')),
            months: Number(document.querySelector('[name="months"]').value.replace(/[^0-9.-]/g, '')),
            results: getData('data-results')
        };

        // Send request to backend with simulator context
        console.log('[CeoAI] Sending question:', question, 'with context:', simContext);
        fetch('/api/ask-agent', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question: question, context: simContext })
        })
        .then(response => {
            console.log('[CeoAI] Response status:', response.status);
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(
                        data.answer || `HTTP error! status: ${response.status}`
                    );
                });
            }
            return response.json();
        })
        .then(data => {
            console.log('[CeoAI] Response data:', data);
            // Remove typing indicator
            removeCeoaiTyping();

            // Add AI response
            if (data.status === 'success') {
                addCeoaiMessage(data.answer, 'ai');
            } else {
                addCeoaiMessage(
                    data.answer || 'Unknown error occurred.',
                    'ai'
                );
            }

            // Re-enable send button
            ceoaiSend.disabled = false;
        })
        .catch(error => {
            console.error('[CeoAI] Error:', error);
            removeCeoaiTyping();
            addCeoaiMessage(
                'Error: ' + error.message,
                'ai'
            );
            ceoaiSend.disabled = false;
        });
    }

    // Add message to chat
    function addCeoaiMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'ceoai-message';
        
        const avatar = document.createElement('div');
        avatar.className = 'ceoai-avatar ' + sender;
        avatar.textContent = sender === 'user' ? 'U' : 'CEO';
        
        const content = document.createElement('div');
        content.className = 'ceoai-text ' + sender;
        
        // Convert markdown-like formatting
        let processedText = text
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')  // Bold
            .replace(/_(.*?)_/g, '<em>$1</em>')  // Italics
            .replace(/\n/g, '<br>');  // Line breaks
        
        content.innerHTML = processedText;
        
        msgDiv.appendChild(avatar);
        msgDiv.appendChild(content);
        ceoaiMessages.appendChild(msgDiv);
        
        // Auto-scroll to bottom
        ceoaiMessages.scrollTop = ceoaiMessages.scrollHeight;
    }

    // Add typing indicator
    function addCeoaiTyping() {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'ceoai-message';
        msgDiv.id = 'ceoai-typing';
        
        const avatar = document.createElement('div');
        avatar.className = 'ceoai-avatar ai';
        avatar.textContent = 'CEO';
        
        const content = document.createElement('div');
        content.className = 'ceoai-text ai';
        content.innerHTML = '<div class="ceoai-typing"><div class="ceoai-dot"></div><div class="ceoai-dot"></div><div class="ceoai-dot"></div></div>';
        
        msgDiv.appendChild(avatar);
        msgDiv.appendChild(content);
        ceoaiMessages.appendChild(msgDiv);
        
        ceoaiMessages.scrollTop = ceoaiMessages.scrollHeight;
    }

    // Remove typing indicator
    function removeCeoaiTyping() {
        const indicator = document.getElementById('ceoai-typing');
        if (indicator) indicator.remove();
    }

    // Send on button click
    if (ceoaiSend) {
        ceoaiSend.addEventListener('click', sendCeoaiMessage);
    }

    // Send on Enter key (Shift+Enter for new line)
    if (ceoaiInput) {
        ceoaiInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendCeoaiMessage();
            }
        });
        
        // Auto-resize textarea
        ceoaiInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 100) + 'px';
        });
    }
});