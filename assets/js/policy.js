/**
 * Intelligent Policy & Idle Detection Engine
 * Answers Project Question (c) & (d)
 */

const PolicyEngine = {
    policies: {
        'NONE': { name: 'Never Sleep', sleepTimeout: Infinity, shutdownTimeout: Infinity },
        'BALANCED': { name: 'Sleep After 20 Minutes', sleepTimeout: 20, shutdownTimeout: 90 },
        'AGGRESSIVE': { name: 'Hibernate After 15 Minutes', sleepTimeout: 15, shutdownTimeout: 45 },
        'NIGHT': { name: 'Night / Weekend Mode', sleepTimeout: 5, shutdownTimeout: 15 }
    },

    currentPolicy: 'BALANCED',

    /**
     * Idle Detection Algorithm:
     * Evaluates CPU usage, Mouse, Keyboard, and Network bytes
     * @param {Object} metrics - { mouseEvents, keyEvents, cpuPercent, netKbps, idleMinutes }
     * @returns {string} Detected status: 'active', 'idle', 'sleep', 'shutdown'
     */
    detectState(metrics, policyKey = this.currentPolicy) {
        const policy = this.policies[policyKey] || this.policies['BALANCED'];

        // Condition 1: Active user input or high CPU/Network means computer is ACTIVE
        const hasUserInput = metrics.mouseEvents > 0 || metrics.keyEvents > 0;
        const isHighWorkload = metrics.cpuPercent >= 10 || metrics.netKbps >= 50;

        if (hasUserInput || isHighWorkload) {
            return 'active';
        }

        // Computer is idle from input perspective
        const idleMins = metrics.idleMinutes || 0;

        if (idleMins >= policy.shutdownTimeout) {
            return 'shutdown';
        } else if (idleMins >= policy.sleepTimeout) {
            return 'sleep';
        } else if (idleMins >= 5) {
            return 'idle';
        }

        return 'active';
    },

    /**
     * Generate AI policy recommendation based on current lab metrics
     * @param {Array} pcList 
     */
    generateRecommendations(pcList) {
        const idleCount = pcList.filter(pc => pc.status === 'idle').length;
        const total = pcList.length;
        const idleRatio = idleCount / total;

        const recs = [];
        if (idleRatio > 0.3) {
            recs.push({
                title: 'High Idle Waste Detected',
                detail: `${(idleRatio * 100).toFixed(0)}% of PCs are currently idling. Enable "Sleep After 20 Minutes" policy immediately.`,
                impact: 'High',
                expectedSavingsBDT: (idleCount * 95 * 8 * 30 * 12 / 1000).toFixed(0)
            });
        }
        
        recs.push({
            title: 'Automated Night Mode Schedule',
            detail: 'Schedule auto-shutdown at 09:00 PM every weekday for Lab A, B, and C.',
            impact: 'Medium',
            expectedSavingsBDT: (total * 0.4 * 180 * 10 * 30 * 12 / 1000).toFixed(0)
        });

        return recs;
    }
};

window.PolicyEngine = PolicyEngine;
