/**
 * 50-PC Real-Time Simulation Engine
 * Manages computer states, tick timers, user actions, and backend syncing
 */

class LabSimulator {
    constructor() {
        this.computers = [];
        this.isRunning = true;
        this.speedMultiplier = 1; // 1x, 5x, 10x
        this.timer = null;
        this.currentLabFilter = 'ALL';
        this.totalTicks = 0;

        this.init();
    }

    init() {
        // Initialize 50 PCs with realistic starting states
        for (let i = 1; i <= 50; i++) {
            let lab = 'Lab A';
            if (i > 20 && i <= 35) lab = 'Lab B';
            if (i > 35) lab = 'Lab C';

            let status = 'active';
            let idleMins = 0;

            if (i % 5 === 0) { status = 'idle'; idleMins = 12; }
            else if (i % 7 === 0) { status = 'sleep'; idleMins = 35; }
            else if (i % 11 === 0) { status = 'shutdown'; idleMins = 120; }

            this.computers.push({
                id: i,
                name: `PC-${i.toString().padStart(2, '0')}`,
                lab: lab,
                power_rating: 180,
                status: status,
                idleMinutes: idleMins,
                cpuUsage: status === 'active' ? Math.floor(Math.random() * 50 + 20) : Math.floor(Math.random() * 5),
                mouseEvents: status === 'active' ? Math.floor(Math.random() * 20 + 5) : 0,
                keyEvents: status === 'active' ? Math.floor(Math.random() * 15 + 2) : 0
            });
        }

        this.renderGrid();
        this.updateTelemetryDOM();
        this.startLoop();
    }

    startLoop() {
        if (this.timer) clearInterval(this.timer);
        this.timer = setInterval(() => {
            if (this.isRunning) {
                this.tick();
            }
        }, 2000 / this.speedMultiplier);
    }

    tick() {
        this.totalTicks++;
        
        // Randomly adjust 2-3 PCs to simulate ongoing lab activity
        this.computers.forEach(pc => {
            if (Math.random() < 0.15) {
                if (pc.status === 'active') {
                    // PC goes idle
                    pc.status = 'idle';
                    pc.idleMinutes = Math.floor(Math.random() * 10 + 5);
                    pc.cpuUsage = Math.floor(Math.random() * 4);
                    pc.mouseEvents = 0;
                    pc.keyEvents = 0;
                } else if (pc.status === 'idle') {
                    // Either student resumes work or policy pushes to sleep
                    if (Math.random() < 0.4) {
                        pc.status = 'active';
                        pc.idleMinutes = 0;
                        pc.cpuUsage = Math.floor(Math.random() * 40 + 15);
                        pc.mouseEvents = Math.floor(Math.random() * 20 + 2);
                    } else if (pc.idleMinutes >= 20) {
                        pc.status = 'sleep';
                        pc.cpuUsage = 0;
                    }
                } else if (pc.status === 'sleep' && Math.random() < 0.1) {
                    // Student wakes PC up
                    pc.status = 'active';
                    pc.idleMinutes = 0;
                    pc.cpuUsage = 30;
                }
            }
        });

        this.renderGrid();
        this.updateTelemetryDOM();

        // Update charts if global charts object exists
        if (window.LabCharts) {
            window.LabCharts.updateLiveTimeline(this.computers);
        }
    }

    renderGrid() {
        const gridEl = document.getElementById('pcGridContainer');
        if (!gridEl) return;

        const filtered = this.computers.filter(pc => {
            if (this.currentLabFilter === 'ALL') return true;
            return pc.lab === this.currentLabFilter;
        });

        gridEl.innerHTML = filtered.map(pc => {
            let watt = 0;
            if (pc.status === 'active') watt = pc.power_rating;
            else if (pc.status === 'idle') watt = 95;
            else if (pc.status === 'sleep') watt = 10;

            return `
                <div class="pc-node" data-state="${pc.status}" onclick="simulator.openPCDetails(${pc.id})">
                    <div class="pc-icon"><i class="fa-solid fa-desktop"></i></div>
                    <div class="pc-name">${pc.name}</div>
                    <div class="pc-watt">${watt}W</div>
                    <span class="badge-state ${pc.status}" style="font-size:0.65rem; margin-top:4px; display:inline-block;">
                        ${pc.status.toUpperCase()}
                    </span>
                </div>
            `;
        }).join('');
    }

    updateTelemetryDOM() {
        if (!window.EnergyEngine) return;

        const telemetry = window.EnergyEngine.computeTelemetry(this.computers, 1);

        const setVal = (id, val) => {
            const el = document.getElementById(id);
            if (el) el.innerText = val;
        };

        setVal('valEnergyKWh', telemetry.totalKWh.toFixed(2) + ' kWh');
        setVal('valCostBDT', telemetry.totalCost.toFixed(2) + ' BDT');
        setVal('valCO2Kg', telemetry.totalCO2.toFixed(2) + ' kg');
        setVal('valSavingsPercent', telemetry.savingPercent.toFixed(1) + '%');
        setVal('valActiveCount', telemetry.counts.active || 0);
        setVal('valIdleCount', telemetry.counts.idle || 0);
        setVal('valSleepCount', telemetry.counts.sleep || 0);
        setVal('valShutdownCount', telemetry.counts.shutdown || 0);
    }

    togglePause() {
        this.isRunning = !this.isRunning;
        const btn = document.getElementById('btnPauseSim');
        if (btn) {
            btn.innerHTML = this.isRunning 
                ? '<i class="fa-solid fa-pause me-1"></i> Pause' 
                : '<i class="fa-solid fa-play me-1"></i> Resume';
        }
    }

    setSpeed(speed) {
        this.speedMultiplier = speed;
        this.startLoop();
    }

    filterLab(labName) {
        this.currentLabFilter = labName;
        this.renderGrid();
    }

    applyPolicyToAll(policyKey) {
        window.PolicyEngine.currentPolicy = policyKey;
        this.computers.forEach(pc => {
            const state = window.PolicyEngine.detectState(pc, policyKey);
            pc.status = state;
        });
        this.renderGrid();
        this.updateTelemetryDOM();
    }

    openPCDetails(pcId) {
        const pc = this.computers.find(p => p.id === pcId);
        if (!pc) return;
        const watt = pc.status === 'active' ? pc.power_rating : (pc.status === 'idle' ? 95 : (pc.status === 'sleep' ? 10 : 0));
        const msg = `${pc.name} (${pc.lab})\nStatus: ${pc.status.toUpperCase()}\nPower Draw: ${watt} Watts\nCPU Usage: ${pc.cpuUsage}%\nIdle Time: ${pc.idleMinutes} minutes`;
        if (window.showGreenLabToast) {
            window.showGreenLabToast(msg);
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.simulator = new LabSimulator();
});
