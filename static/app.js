// static/app.js

document.addEventListener('DOMContentLoaded', () => {

    // --- State Variables ---
    let currentResults = [];
    let barChartInstance = null;
    let pieChartInstance = null;

    // --- DOM Elements ---
    const jdText = document.getElementById('jd-text');
    const resumeUpload = document.getElementById('resume-upload');
    const fileList = document.getElementById('file-list');
    const analyzeBtn = document.getElementById('analyze-btn');
    const loadingSpinner = document.getElementById('loading-spinner');
    
    const emptyState = document.getElementById('empty-state');
    const resultsDash = document.getElementById('results-dash');
    const leaderboardBody = document.getElementById('leaderboard-body');
    const candidateSelect = document.getElementById('candidate-select');
    
    const detailScore = document.getElementById('detail-score');
    const detailSkillsFound = document.getElementById('detail-skills-found');
    const detailSkillsMissing = document.getElementById('detail-skills-missing');

    const askAiBtn = document.getElementById('ask-ai-btn');
    const aiSpinner = document.getElementById('ai-spinner');
    const aiFeedbackContainer = document.getElementById('ai-feedback-container');

    // --- Theme Toggle ---
    const themeToggleBtn = document.getElementById('theme-toggle');
    const darkIcon = document.getElementById('theme-toggle-dark-icon');
    const lightIcon = document.getElementById('theme-toggle-light-icon');

    // Check System Preference or local storage
    if (localStorage.getItem('theme') === 'dark' || (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.documentElement.classList.add('dark');
        lightIcon.classList.remove('hidden');
    } else {
        document.documentElement.classList.remove('dark');
        darkIcon.classList.remove('hidden');
    }

    const updateChartColors = () => {
        const isDark = document.documentElement.classList.contains('dark');
        const textColor = isDark ? '#ffffff' : '#1e293b';
        Chart.defaults.color = textColor;
        if(barChartInstance) barChartInstance.update();
        if(pieChartInstance) pieChartInstance.update();
    }

    themeToggleBtn.addEventListener('click', () => {
        darkIcon.classList.toggle('hidden');
        lightIcon.classList.toggle('hidden');

        if (document.documentElement.classList.contains('dark')) {
            document.documentElement.classList.remove('dark');
            localStorage.setItem('theme', 'light');
        } else {
            document.documentElement.classList.add('dark');
            localStorage.setItem('theme', 'dark');
        }
        updateChartColors();
    });

    // Initialize Chart.js defaults
    updateChartColors();


    // --- File Input Formatting ---
    resumeUpload.addEventListener('change', (e) => {
        const files = Array.from(e.target.files);
        fileList.innerHTML = '';
        if(files.length > 0) {
            files.forEach(file => {
                const el = document.createElement('div');
                el.className = 'flex items-center justify-between p-2 bg-white/5 dark:bg-black/20 rounded border border-gray-200 dark:border-gray-800';
                el.innerHTML = `<span class="truncate">${file.name}</span> <span class="opacity-50 text-xs">${(file.size / 1024).toFixed(1)} KB</span>`;
                fileList.appendChild(el);
            });
        }
    });

    // --- API Interactions ---
    analyzeBtn.addEventListener('click', async () => {
        const text = jdText.value.trim();
        const files = resumeUpload.files;

        if(!text) return alert("Please paste a Job Description.");
        if(files.length === 0) return alert("Please upload at least one resume.");

        // UI Loading State
        analyzeBtn.disabled = true;
        loadingSpinner.classList.remove('hidden');
        emptyState.classList.add('hidden');
        resultsDash.classList.add('hidden');

        const formData = new FormData();
        formData.append("jd_text", text);
        for(let i=0; i<files.length; i++){
            formData.append("files", files[i]);
        }

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            if(!response.ok) throw new Error("API Request Failed");

            const data = await response.json();
            currentResults = data.results.sort((a,b) => b.Score - a.Score); // Rank highest first
            
            renderDashboard();

        } catch (err) {
            console.error(err);
            alert("Error analyzing resumes. Check console.");
            emptyState.classList.remove('hidden');
        } finally {
            analyzeBtn.disabled = false;
            loadingSpinner.classList.add('hidden');
        }
    });

    // --- Render Functions ---
    const renderDashboard = () => {
        resultsDash.classList.remove('hidden');
        
        // Populate Leaderboard
        leaderboardBody.innerHTML = '';
        currentResults.forEach((res, index) => {
            const tr = document.createElement('tr');
            tr.className = 'border-b border-gray-100 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-white/5 transition-colors cursor-pointer';
            tr.onclick = () => selectCandidate(res.Name);
            
            // Format score badge based on score range
            let scoreColor = res.Score > 75 ? 'text-green-500' : res.Score > 50 ? 'text-yellow-500' : 'text-red-500';

            tr.innerHTML = `
                <td class="py-3 text-sm flex items-center gap-2">
                    ${index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : '👤'} 
                    ${index + 1}
                </td>
                <td class="py-3 text-sm font-medium">${res.Name}</td>
                <td class="py-3 text-sm text-right font-bold ${scoreColor}">${res.Score.toFixed(1)}%</td>
            `;
            leaderboardBody.appendChild(tr);
        });

        // Initialize Bar Chart
        const isDark = document.documentElement.classList.contains('dark');
        const barGradientStart = '#007aff'; // iOS Blue
        const barGradientEnd = '#5ac8fa'; // iOS Light Blue

        const ctxBar = document.getElementById('bar-chart').getContext('2d');
        const gradient = ctxBar.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, barGradientStart);
        gradient.addColorStop(1, barGradientEnd);

        if(barChartInstance) barChartInstance.destroy();
        barChartInstance = new Chart(ctxBar, {
            type: 'bar',
            data: {
                labels: currentResults.map(r => r.Name.length > 15 ? r.Name.substring(0, 15) + "..." : r.Name),
                datasets: [{
                    label: 'Match Score %',
                    data: currentResults.map(r => r.Score),
                    backgroundColor: gradient,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, max: 100 }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });

        // Populate Select Dropdown
        candidateSelect.innerHTML = '';
        currentResults.forEach(res => {
            const opt = document.createElement('option');
            opt.value = res.Name;
            opt.textContent = res.Name;
            candidateSelect.appendChild(opt);
        });

        // Trigger change to populate Detail View initially
        selectCandidate(currentResults[0].Name);

        // Reset AI Advice panel
        aiFeedbackContainer.innerHTML = '<p class="italic text-gray-500">Click "Ask AI" to generate feedback based on the overall candidate pool.</p>';
        askAiBtn.disabled = false;
    };

    candidateSelect.addEventListener('change', (e) => selectCandidate(e.target.value));

    const selectCandidate = (name) => {
        candidateSelect.value = name;
        const data = currentResults.find(r => r.Name === name);
        if(!data) return;

        detailScore.textContent = `${data.Score.toFixed(1)}%`;
        
        detailSkillsFound.innerHTML = data["Skills Found List"].length ? 
            data["Skills Found List"].map(s => `<span class="badge-found">${s}</span>`).join('') : '<span class="text-xs text-gray-500">None found.</span>';
        
        detailSkillsMissing.innerHTML = data["Skills Missing List"].length ? 
            data["Skills Missing List"].map(s => `<span class="badge-missing">${s}</span>`).join('') : '<span class="text-xs text-gray-500">None missing!</span>';

        // Update Pie Chart
        const ctxPie = document.getElementById('pie-chart').getContext('2d');
        if(pieChartInstance) pieChartInstance.destroy();

        pieChartInstance = new Chart(ctxPie, {
            type: 'doughnut',
            data: {
                labels: ['Matches', 'Missing'],
                datasets: [{
                    data: [data["Skills Found List"].length, data["Skills Missing List"].length],
                    backgroundColor: ['#34c759', '#ff3b30'], // iOS Green & iOS Red
                    borderWidth: 0,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '70%',
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { padding: 20, usePointStyle: true }
                    }
                }
            }
        });
    };

    // --- AI Feedback Interaction ---
    askAiBtn.addEventListener('click', async () => {
        askAiBtn.disabled = true;
        aiSpinner.classList.remove('hidden');

        try {
            const allSkillsFound = currentResults.map(r => r["Skills Found"]).join(" ");
            
            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    jd_text: jdText.value,
                    all_skills_found: allSkillsFound
                })
            });

            if(!response.ok) throw new Error("AI call failed");
            
            const data = await response.json();
            
            aiFeedbackContainer.innerHTML = `
                <div class="p-4 bg-[rgba(0,201,255,0.05)] rounded-lg">
                    <p class="whitespace-pre-wrap">${data.feedback}</p>
                </div>
            `;
            
        } catch(err) {
            console.error(err);
            aiFeedbackContainer.innerHTML = `<p class="text-red-500">Failed to connect to AI logic.</p>`;
        } finally {
            askAiBtn.disabled = false;
            aiSpinner.classList.add('hidden');
        }
    });

});
