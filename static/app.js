// API Configuration
const API_BASE = window.location.origin + '/api';

// Global state
let domains = [];
let keywords = [];
let currentDomainId = null;

// Charts
let positionChart = null;
let visibilityChart = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    await loadDomains();
    await updateOverview();
    await loadKeywords();
}

function setupEventListeners() {
    // Add Domain Form
    document.getElementById('addDomainForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        await addDomain();
    });

    // Add Keywords Form
    document.getElementById('addKeywordForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        await addKeywords();
    });
}

// Navigation
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });

    // Remove active from all nav buttons
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected section
    document.getElementById(sectionId).classList.add('active');

    // Activate nav button
    event.target.classList.add('active');

    // Load section-specific data
    if (sectionId === 'overview') {
        updateOverview();
    } else if (sectionId === 'domains') {
        loadDomains();
    } else if (sectionId === 'keywords') {
        loadKeywords();
    }
}

// API Functions
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        return { success: false, error: error.message };
    }
}

// Domain Functions
async function loadDomains() {
    const result = await apiCall('/domains');
    
    if (result.success) {
        domains = result.domains;
        renderDomains();
        populateDomainSelects();
    }
}

function renderDomains() {
    const container = document.getElementById('domains-list');
    
    if (domains.length === 0) {
        container.innerHTML = '<p class="info">No domains added yet. Click "Add Domain" to get started!</p>';
        return;
    }

    container.innerHTML = domains.map(domain => `
        <div class="domain-item">
            <div class="domain-info">
                <h3>🌐 ${domain.domain_name}</h3>
                <p>Added: ${new Date(domain.created_at).toLocaleDateString()}</p>
                <p>Last Updated: ${new Date(domain.last_updated).toLocaleDateString()}</p>
            </div>
            <div class="domain-actions">
                <button class="btn-small btn-view" onclick="viewDomain(${domain.id})">📊 View Dashboard</button>
                <button class="btn-small btn-delete" onclick="deleteDomain(${domain.id})">🗑️ Delete</button>
            </div>
        </div>
    `).join('');
}

async function addDomain() {
    const domainName = document.getElementById('domain-name').value.trim();
    
    if (!domainName) return;

    const result = await apiCall('/domains', {
        method: 'POST',
        body: JSON.stringify({ domain_name: domainName })
    });

    if (result.success) {
        alert(`Domain "${domainName}" added successfully!`);
        closeModal('addDomainModal');
        document.getElementById('addDomainForm').reset();
        await loadDomains();
        await updateOverview();
    } else {
        alert(`Error: ${result.error}`);
    }
}

async function deleteDomain(domainId) {
    if (!confirm('Are you sure you want to delete this domain? All keywords and rankings will be removed.')) {
        return;
    }

    const result = await apiCall(`/domains/${domainId}`, {
        method: 'DELETE'
    });

    if (result.success) {
        alert('Domain deleted successfully!');
        await loadDomains();
        await updateOverview();
    } else {
        alert(`Error: ${result.error}`);
    }
}

async function viewDomain(domainId) {
    currentDomainId = domainId;
    document.getElementById('rankings-domain-filter').value = domainId;
    showSection('rankings');
    await filterRankings();
}

// Keyword Functions
async function loadKeywords() {
    keywords = [];
    
    for (const domain of domains) {
        const result = await apiCall(`/domains/${domain.id}/keywords`);
        if (result.success) {
            keywords.push(...result.keywords.map(kw => ({
                ...kw,
                domain_name: domain.domain_name
            })));
        }
    }
    
    renderKeywords();
}

function renderKeywords() {
    const container = document.getElementById('keywords-list');
    
    if (keywords.length === 0) {
        container.innerHTML = '<p class="info">No keywords added yet. Click "Add Keywords" to start tracking!</p>';
        return;
    }

    container.innerHTML = keywords.map(keyword => `
        <div class="keyword-item">
            <div class="keyword-info">
                <h3>🔑 ${keyword.keyword}</h3>
                <p>Domain: ${keyword.domain_name} | Language: ${keyword.language_code} | Device: ${keyword.device}</p>
            </div>
        </div>
    `).join('');
}

async function addKeywords() {
    const domainId = parseInt(document.getElementById('keyword-domain').value);
    const keywordsText = document.getElementById('keywords-input').value;
    const languageCode = document.getElementById('language-code').value;
    const locationCode = parseInt(document.getElementById('location-code').value);
    
    const keywordsList = keywordsText.split('\n')
        .map(k => k.trim())
        .filter(k => k.length > 0);

    if (keywordsList.length === 0) {
        alert('Please enter at least one keyword');
        return;
    }

    const result = await apiCall('/keywords/bulk', {
        method: 'POST',
        body: JSON.stringify({
            domain_id: domainId,
            keywords: keywordsList,
            language_code: languageCode,
            location_code: locationCode
        })
    });

    if (result.success) {
        alert(`Added ${result.added} keywords! (Skipped ${result.skipped} duplicates)`);
        closeModal('addKeywordModal');
        document.getElementById('addKeywordForm').reset();
        await loadKeywords();
        await updateOverview();
    } else {
        alert(`Error: ${result.error}`);
    }
}

function filterKeywords() {
    const domainFilter = document.getElementById('domain-filter').value;
    // Implement filtering logic if needed
    renderKeywords();
}

// Rankings Functions
async function filterRankings() {
    const domainId = document.getElementById('rankings-domain-filter').value;
    
    if (!domainId) {
        document.getElementById('rankings-list').innerHTML = '<p class="info">Select a domain to view rankings</p>';
        return;
    }

    const result = await apiCall(`/domains/${domainId}/rankings`);
    
    if (result.success) {
        renderRankings(result.rankings);
    }
}

function renderRankings(rankings) {
    const container = document.getElementById('rankings-list');
    
    if (rankings.length === 0) {
        container.innerHTML = '<p class="info">No rankings data yet. Click "Fetch Live Data" to get rankings from DataForSEO.</p>';
        return;
    }

    container.innerHTML = rankings.map(ranking => {
        const positionClass = getPositionClass(ranking.position);
        const positionText = ranking.position || 'Not Ranked';
        
        return `
            <div class="ranking-item">
                <div class="ranking-info">
                    <h3>🔑 ${ranking.keyword}</h3>
                    <p>URL: ${ranking.url || 'N/A'}</p>
                    <p>ETV: $${(ranking.etv || 0).toFixed(2)} | Date: ${ranking.check_date || 'Never'}</p>
                </div>
                <div class="ranking-actions">
                    <span class="position-badge ${positionClass}">Position: ${positionText}</span>
                </div>
            </div>
        `;
    }).join('');
}

async function fetchLiveRankings() {
    const domainId = document.getElementById('rankings-domain-filter').value;
    
    if (!domainId) {
        alert('Please select a domain first');
        return;
    }

    if (!confirm('Fetch live rankings from DataForSEO? This will use API credits.')) {
        return;
    }

    const btn = event.target;
    btn.disabled = true;
    btn.textContent = '⏳ Fetching...';

    const result = await apiCall(`/domains/${domainId}/rankings/fetch`, {
        method: 'POST'
    });

    btn.disabled = false;
    btn.textContent = '🔄 Fetch Live Data';

    if (result.success) {
        alert(`Successfully fetched ${result.rankings_saved} rankings!`);
        await filterRankings();
        await updateOverview();
    } else {
        alert(`Error: ${result.error}`);
    }
}

function getPositionClass(position) {
    if (!position) return 'position-none';
    if (position === 1) return 'position-1';
    if (position <= 3) return 'position-2-3';
    if (position <= 10) return 'position-4-10';
    if (position <= 20) return 'position-11-20';
    if (position <= 50) return 'position-21-50';
    return 'position-51-100';
}

// Overview Functions
async function updateOverview() {
    // Update basic stats
    document.getElementById('total-domains').textContent = domains.length;
    document.getElementById('total-keywords').textContent = keywords.length;

    // Get detailed stats from first domain if available
    if (domains.length > 0) {
        const domainId = domains[0].id;
        const dashboard = await apiCall(`/domains/${domainId}/dashboard`);
        
        if (dashboard.success) {
            document.getElementById('ranked-keywords').textContent = dashboard.metrics.ranked_keywords;
            document.getElementById('total-etv').textContent = `$${dashboard.metrics.total_etv.toFixed(2)}`;
            
            // Update charts
            updatePositionChart(dashboard.metrics.position_distribution);
            await updateVisibilityChart(domainId);
        }
    } else {
        document.getElementById('ranked-keywords').textContent = '0';
        document.getElementById('total-etv').textContent = '$0';
    }
}

function updatePositionChart(distribution) {
    const ctx = document.getElementById('positionChart').getContext('2d');
    
    if (positionChart) {
        positionChart.destroy();
    }

    positionChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Position 1', 'Position 2-3', 'Position 4-10', 'Position 11-20', 'Position 21-50', 'Position 51-100'],
            datasets: [{
                data: [
                    distribution.pos_1,
                    distribution.pos_2_3,
                    distribution.pos_4_10,
                    distribution.pos_11_20,
                    distribution.pos_21_50,
                    distribution.pos_51_100
                ],
                backgroundColor: [
                    '#28a745',
                    '#20c997',
                    '#ffc107',
                    '#fd7e14',
                    '#dc3545',
                    '#6c757d'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

async function updateVisibilityChart(domainId) {
    const result = await apiCall(`/domains/${domainId}/visibility?days=30`);
    
    if (!result.success) return;

    const ctx = document.getElementById('visibilityChart').getContext('2d');
    
    if (visibilityChart) {
        visibilityChart.destroy();
    }

    const data = result.visibility_trend.reverse();

    visibilityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => d.check_date),
            datasets: [{
                label: 'Total ETV',
                data: data.map(d => d.total_etv),
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'ETV ($)'
                    }
                }
            }
        }
    });
}

// Modal Functions
function showAddDomainModal() {
    document.getElementById('addDomainModal').style.display = 'block';
}

function showAddKeywordModal() {
    if (domains.length === 0) {
        alert('Please add a domain first!');
        return;
    }
    document.getElementById('addKeywordModal').style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

function populateDomainSelects() {
    const selects = [
        document.getElementById('domain-filter'),
        document.getElementById('keyword-domain'),
        document.getElementById('rankings-domain-filter')
    ];

    selects.forEach(select => {
        const currentValue = select.value;
        select.innerHTML = select.id === 'domain-filter' 
            ? '<option value="">All Domains</option>'
            : '<option value="">Select Domain</option>';
        
        domains.forEach(domain => {
            const option = document.createElement('option');
            option.value = domain.id;
            option.textContent = domain.domain_name;
            select.appendChild(option);
        });

        if (currentValue) {
            select.value = currentValue;
        }
    });
}

// Close modals when clicking outside
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}
