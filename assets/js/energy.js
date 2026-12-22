/**
 * Energy Calculation Engine
 * Implements standard equations specified in the midterm brief:
 * Eq 1: E = (N * P * T) / 1000
 * Eq 2: Cost = E * R
 * Eq 3: CO2 = E * EF
 * Eq 4: Saving (%) = ((Before - After) / Before) * 100
 */

const EnergyEngine = {
    // Default system constants
    defaults: {
        electricityRate: 12.00, // BDT per kWh
        emissionFactor: 0.55,  // kg CO2 per kWh
        powerRatings: {
            active: 180,  // Watts
            idle: 95,     // Watts
            sleep: 10,    // Watts
            shutdown: 0   // Watts
        }
    },

    /**
     * Calculate Energy consumption E (kWh)
     * @param {number} n - Number of devices
     * @param {number} p - Power per device in Watts
     * @param {number} t - Time in hours
     * @returns {number} Energy in kWh
     */
    calculateEnergy(n, p, t) {
        if (!n || !p || !t) return 0;
        return (n * p * t) / 1000;
    },

    /**
     * Calculate Electricity Cost in BDT
     * @param {number} e - Energy in kWh
     * @param {number} rate - Electricity rate per kWh
     * @returns {number} Cost in BDT
     */
    calculateCost(e, rate = this.defaults.electricityRate) {
        return e * rate;
    },

    /**
     * Calculate Carbon Emission in kg CO2
     * @param {number} e - Energy in kWh
     * @param {number} ef - Emission factor in kg CO2/kWh
     * @returns {number} CO2 in kg
     */
    calculateCO2(e, ef = this.defaults.emissionFactor) {
        return e * ef;
    },

    /**
     * Calculate Saving Percentage (%)
     * @param {number} before - Metric value before policy
     * @param {number} after - Metric value after policy
     * @returns {number} Percentage saving
     */
    calculateSavingPercent(before, after) {
        if (!before || before === 0) return 0;
        return ((before - after) / before) * 100;
    },

    /**
     * Compute full telemetry summary for a list of computer states
     * @param {Array} computers - List of objects with status
     * @param {number} hours - Duration in hours (default 1 hour)
     * @param {number} rate - Electricity rate
     * @param {number} ef - Carbon emission factor
     */
    computeTelemetry(computers, hours = 1, rate = this.defaults.electricityRate, ef = this.defaults.emissionFactor) {
        let totalWatts = 0;
        const counts = { active: 0, idle: 0, sleep: 0, shutdown: 0 };

        computers.forEach(pc => {
            const status = pc.status || 'shutdown';
            counts[status] = (counts[status] || 0) + 1;
            let watt = 0;
            if (status === 'active') watt = pc.power_rating || this.defaults.powerRatings.active;
            else if (status === 'idle') watt = this.defaults.powerRatings.idle;
            else if (status === 'sleep') watt = this.defaults.powerRatings.sleep;
            totalWatts += watt;
        });

        const totalKWh = (totalWatts * hours) / 1000;
        const totalCost = totalKWh * rate;
        const totalCO2 = totalKWh * ef;

        // Baseline "Before Policy" assuming all PCs stayed active
        const baselineWatts = computers.length * 180;
        const baselineKWh = (baselineWatts * hours) / 1000;
        const baselineCost = baselineKWh * rate;
        const baselineCO2 = baselineKWh * ef;

        const savingPercent = this.calculateSavingPercent(baselineKWh, totalKWh);
        const costSavings = baselineCost - totalCost;

        return {
            totalWatts,
            totalKWh,
            totalCost,
            totalCO2,
            baselineKWh,
            baselineCost,
            baselineCO2,
            savingPercent,
            costSavings,
            counts
        };
    }
};

window.EnergyEngine = EnergyEngine;
