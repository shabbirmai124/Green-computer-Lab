/**
 * Dashboard Charts Manager — Monochrome Professional Theme
 */

window.LabCharts = {
    chartInstances: {},

    colors: {
        white: '#ffffff',
        light: '#e5e5e5',
        mid: '#737373',
        dark: '#404040',
        bg: '#262626',
        green: '#22c55e',
        amber: '#eab308',
        blue: '#3b82f6',
        slate: '#475569',
        grid: 'rgba(255,255,255,0.06)',
        tick: '#737373'
    },

    initDashboardCharts() {
        Chart.defaults.color = this.colors.tick;
        Chart.defaults.borderColor = this.colors.grid;
        Chart.defaults.font.family = "'Inter', sans-serif";
        Chart.defaults.font.size = 11;

        this.initPCStatePie();
        this.initEnergyLine();
        this.initTopEnergyBar();
        this.initBeforeAfterArea();
        this.initScatterIdleVsEnergy();
    },

    initPCStatePie() {
        const ctx = document.getElementById('chartPCStatePie');
        if (!ctx) return;
        this.chartInstances.pie = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Active', 'Idle', 'Sleep', 'Shutdown'],
                datasets: [{
                    data: [20, 15, 10, 5],
                    backgroundColor: [this.colors.green, this.colors.amber, this.colors.blue, this.colors.slate],
                    borderWidth: 2,
                    borderColor: '#161616'
                }]
            },
            options: {
                responsive: true,
                cutout: '65%',
                plugins: { legend: { position: 'bottom', labels: { color: this.colors.mid, padding: 12, font: { size: 11 } } } }
            }
        });
    },

    initEnergyLine() {
        const ctx = document.getElementById('chartEnergyTimeline');
        if (!ctx) return;
        this.chartInstances.line = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['08:00', '09:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00', '17:00'],
                datasets: [
                    {
                        label: 'Unoptimized (kWh)',
                        data: [4.2, 7.8, 8.9, 9.1, 7.5, 6.2, 8.8, 9.0, 7.1, 4.7],
                        borderColor: this.colors.mid,
                        backgroundColor: 'rgba(115,115,115,0.08)',
                        fill: true, tension: 0.4, borderWidth: 2, pointRadius: 3
                    },
                    {
                        label: 'Optimized with Policy (kWh)',
                        data: [3.8, 6.1, 7.0, 7.2, 5.8, 4.9, 6.9, 7.1, 5.5, 3.4],
                        borderColor: this.colors.white,
                        backgroundColor: 'rgba(255,255,255,0.06)',
                        fill: true, tension: 0.4, borderWidth: 2, pointRadius: 3
                    }
                ]
            },
            options: { responsive: true, plugins: { legend: { labels: { color: this.colors.mid } } } }
        });
    },

    initTopEnergyBar() {
        const ctx = document.getElementById('chartTopEnergyBar');
        if (!ctx) return;
        this.chartInstances.bar = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['PC-05', 'PC-12', 'PC-18', 'PC-24', 'PC-33', 'PC-41', 'PC-48'],
                datasets: [{
                    label: 'kWh/Day',
                    data: [1.8, 1.75, 1.62, 1.58, 1.55, 1.49, 1.42],
                    backgroundColor: this.colors.white,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: { x: { grid: { display: false } } }
            }
        });
    },

    initBeforeAfterArea() {
        const ctx = document.getElementById('chartBeforeAfterArea');
        if (!ctx) return;
        this.chartInstances.area = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [
                    {
                        label: 'Before Policy (kWh)',
                        data: [63.3, 65.1, 61.8, 64.0, 62.5, 30.2, 28.5],
                        borderColor: this.colors.mid,
                        backgroundColor: 'rgba(115,115,115,0.1)',
                        fill: true, tension: 0.3, borderDash: [5, 3]
                    },
                    {
                        label: 'After Policy (kWh)',
                        data: [50.7, 51.2, 48.9, 50.1, 49.5, 12.0, 10.5],
                        borderColor: this.colors.white,
                        backgroundColor: 'rgba(255,255,255,0.08)',
                        fill: true, tension: 0.3
                    }
                ]
            },
            options: { responsive: true, plugins: { legend: { labels: { color: this.colors.mid } } } }
        });
    },

    initScatterIdleVsEnergy() {
        const ctx = document.getElementById('chartScatterIdle');
        if (!ctx) return;
        const scatterData = [];
        for (let i = 1; i <= 30; i++) {
            const idle = Math.floor(Math.random() * 90 + 10);
            scatterData.push({ x: idle, y: parseFloat(((idle * 95) / 60000).toFixed(3)) });
        }
        this.chartInstances.scatter = new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: 'Idle Min vs Waste kWh',
                    data: scatterData,
                    backgroundColor: this.colors.white,
                    pointRadius: 4
                }]
            },
            options: {
                responsive: true,
                scales: {
                    x: { title: { display: true, text: 'Idle Minutes', color: this.colors.mid } },
                    y: { title: { display: true, text: 'Energy Wasted (kWh)', color: this.colors.mid } }
                }
            }
        });
    },

    updateLiveTimeline(pcs) {
        if (!this.chartInstances.pie) return;
        const counts = { active: 0, idle: 0, sleep: 0, shutdown: 0 };
        pcs.forEach(pc => { counts[pc.status] = (counts[pc.status] || 0) + 1; });
        this.chartInstances.pie.data.datasets[0].data = [counts.active, counts.idle, counts.sleep, counts.shutdown];
        this.chartInstances.pie.update('none');
    }
};

document.addEventListener('DOMContentLoaded', () => { window.LabCharts.initDashboardCharts(); });
