<?php
// environmental.php
require_once __DIR__ . '/includes/header.php';
?>

<!-- Hero Banner with Unsplash Environment Image -->
<div class="glass-card mb-4 p-0 overflow-hidden">
    <div class="row g-0 align-items-center">
        <div class="col-lg-5">
            <img src="https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80"
                 alt="Forest canopy — sustainability and environmental impact"
                 style="width:100%; height:240px; object-fit:cover; display:block; filter:grayscale(30%);">
        </div>
        <div class="col-lg-7 p-4">
            <h2 class="section-title" style="letter-spacing:-0.02em;">
                <i class="fa-solid fa-leaf me-2" style="opacity:0.7;"></i>Environmental Impact Evaluation
            </h2>
            <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0;">
                Comprehensive Before vs After policy carbon footprint reduction assessment.
                Quantifying real-world energy savings, CO&#8322; offset, and monetary impact through
                data-driven environmental analytics.
            </p>
        </div>
    </div>
</div>

<!-- Key Benchmark Highlights -->
<div class="row g-3 mb-4">
    <div class="col-md-6 col-lg-3">
        <div class="glass-card text-center py-4">
            <div class="metric-icon-box mx-auto mb-3">
                <i class="fa-solid fa-bolt"></i>
            </div>
            <div class="h2 font-monospace fw-bold mb-1" style="letter-spacing:-0.02em;">19.91%</div>
            <div style="font-size:0.85rem; color:var(--text-muted); font-weight:500;">Energy Reduction</div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:4px;">From 63.3 kWh to 50.7 kWh</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card text-center py-4">
            <div class="metric-icon-box mx-auto mb-3">
                <i class="fa-solid fa-cloud"></i>
            </div>
            <div class="h2 font-monospace fw-bold mb-1" style="letter-spacing:-0.02em;">2.53 Tons</div>
            <div style="font-size:0.85rem; color:var(--text-muted); font-weight:500;">Annual CO&#8322; Prevented</div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:4px;">6.92 kg CO&#8322;/day saved</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card text-center py-4">
            <div class="metric-icon-box mx-auto mb-3">
                <i class="fa-solid fa-bangladeshi-taka-sign"></i>
            </div>
            <div class="h2 font-monospace fw-bold mb-1" style="letter-spacing:-0.02em;">55,480 BDT</div>
            <div style="font-size:0.85rem; color:var(--text-muted); font-weight:500;">Annual Monetary Savings</div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:4px;">152 BDT/day saved</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card text-center py-4">
            <div class="metric-icon-box mx-auto mb-3">
                <i class="fa-solid fa-tree"></i>
            </div>
            <div class="h2 font-monospace fw-bold mb-1" style="letter-spacing:-0.02em;">126 Trees</div>
            <div style="font-size:0.85rem; color:var(--text-muted); font-weight:500;">Equivalent Trees Planted</div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:4px;">Carbon offset equivalence</div>
        </div>
    </div>
</div>

<!-- Carbon Footprint Equation -->
<div class="glass-card mb-4">
    <h5 class="section-title" style="letter-spacing:-0.02em;">
        <i class="fa-solid fa-square-root-variable me-2" style="opacity:0.6;"></i>Carbon Footprint Methodology
    </h5>
    <div class="equation-box" style="font-size:0.85rem;">
        <strong>Eq. 1 &mdash; Daily Carbon Footprint:</strong><br>
        <code class="font-monospace">CF_daily = E_daily &times; EF_grid</code><br>
        <span style="font-size:0.78rem; color:var(--text-muted);">
            Where EF<sub>grid</sub> = 0.55 kg CO&#8322;/kWh (Bangladesh grid emission factor)
        </span>
    </div>
    <div class="equation-box mt-3" style="font-size:0.85rem;">
        <strong>Eq. 2 &mdash; Annual CO&#8322; Savings:</strong><br>
        <code class="font-monospace">CO2_saved = (CF_before &minus; CF_after) &times; 365</code><br>
        <span style="font-size:0.78rem; color:var(--text-muted);">
            = (34.815 &minus; 27.885) &times; 365 = <strong>2,529.45 kg</strong> &asymp; <strong>2.53 Tons/year</strong>
        </span>
    </div>
    <div class="equation-box mt-3" style="font-size:0.85rem;">
        <strong>Eq. 3 &mdash; Tree Offset Equivalence:</strong><br>
        <code class="font-monospace">Trees_eq = CO2_saved / 20 kg per tree per year</code><br>
        <span style="font-size:0.78rem; color:var(--text-muted);">
            = 2,529.45 / 20 &asymp; <strong>126 trees</strong>
        </span>
    </div>
    <div class="equation-box mt-3" style="font-size:0.85rem;">
        <strong>Eq. 4 &mdash; Saving Percentage:</strong><br>
        <code class="font-monospace">Saving% = ((Before &minus; After) / Before) &times; 100</code><br>
        <span style="font-size:0.78rem; color:var(--text-muted);">
            = ((63.30 &minus; 50.70) / 63.30) &times; 100 = <strong>19.91%</strong>
        </span>
    </div>
</div>

<!-- Before vs After Detailed Comparison Table -->
<div class="glass-card mb-4">
    <h5 class="section-title" style="letter-spacing:-0.02em;">
        <i class="fa-solid fa-scale-balanced me-2" style="opacity:0.6;"></i>Baseline vs Policy Outcome Matrix
    </h5>
    <div class="table-responsive">
        <table class="eco-table">
            <thead>
                <tr>
                    <th><i class="fa-solid fa-tag me-1" style="opacity:0.5;"></i> Metric Parameter</th>
                    <th><i class="fa-solid fa-circle-minus me-1" style="opacity:0.5;"></i> Before Policy (Baseline)</th>
                    <th><i class="fa-solid fa-circle-check me-1" style="opacity:0.5;"></i> After Policy (Optimized)</th>
                    <th><i class="fa-solid fa-arrow-down me-1" style="opacity:0.5;"></i> Net Savings</th>
                    <th><i class="fa-solid fa-percent me-1" style="opacity:0.5;"></i> Saving % (Eq. 4)</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="font-size:0.85rem;"><i class="fa-solid fa-bolt me-1" style="opacity:0.4;"></i> <strong>Daily Energy (kWh)</strong></td>
                    <td class="font-monospace" style="font-size:0.85rem;">63.30 kWh</td>
                    <td class="font-monospace" style="font-size:0.85rem;">50.70 kWh</td>
                    <td class="font-monospace" style="font-size:0.85rem;">12.60 kWh</td>
                    <td><span class="badge-state" style="font-size:0.78rem;">19.91%</span></td>
                </tr>
                <tr>
                    <td style="font-size:0.85rem;"><i class="fa-solid fa-bangladeshi-taka-sign me-1" style="opacity:0.4;"></i> <strong>Daily Electricity Cost (BDT)</strong></td>
                    <td class="font-monospace" style="font-size:0.85rem;">759.60 BDT</td>
                    <td class="font-monospace" style="font-size:0.85rem;">608.40 BDT</td>
                    <td class="font-monospace" style="font-size:0.85rem;">151.20 BDT</td>
                    <td><span class="badge-state" style="font-size:0.78rem;">19.90%</span></td>
                </tr>
                <tr>
                    <td style="font-size:0.85rem;"><i class="fa-solid fa-smog me-1" style="opacity:0.4;"></i> <strong>Daily Carbon Footprint (kg CO&#8322;)</strong></td>
                    <td class="font-monospace" style="font-size:0.85rem;">34.815 kg</td>
                    <td class="font-monospace" style="font-size:0.85rem;">27.885 kg</td>
                    <td class="font-monospace" style="font-size:0.85rem;">6.930 kg</td>
                    <td><span class="badge-state" style="font-size:0.78rem;">19.91%</span></td>
                </tr>
                <tr>
                    <td style="font-size:0.85rem;"><i class="fa-solid fa-calendar-days me-1" style="opacity:0.4;"></i> <strong>Annual Energy (kWh/Year)</strong></td>
                    <td class="font-monospace" style="font-size:0.85rem;">23,104 kWh</td>
                    <td class="font-monospace" style="font-size:0.85rem;">18,505 kWh</td>
                    <td class="font-monospace" style="font-size:0.85rem;">4,599 kWh</td>
                    <td><span class="badge-state" style="font-size:0.78rem;">19.91%</span></td>
                </tr>
                <tr>
                    <td style="font-size:0.85rem;"><i class="fa-solid fa-money-bill-trend-up me-1" style="opacity:0.4;"></i> <strong>Annual Cost (BDT/Year)</strong></td>
                    <td class="font-monospace" style="font-size:0.85rem;">277,254 BDT</td>
                    <td class="font-monospace" style="font-size:0.85rem;">222,066 BDT</td>
                    <td class="font-monospace" style="font-size:0.85rem;">55,188 BDT</td>
                    <td><span class="badge-state" style="font-size:0.78rem;">19.90%</span></td>
                </tr>
            </tbody>
        </table>
    </div>
</div>

<!-- Summary Insight Card -->
<div class="glass-card mb-4">
    <h5 class="section-title" style="letter-spacing:-0.02em;">
        <i class="fa-solid fa-chart-line me-2" style="opacity:0.6;"></i>Impact Summary
    </h5>
    <div class="row g-3">
        <div class="col-md-6">
            <div class="equation-box" style="font-size:0.85rem;">
                <i class="fa-solid fa-circle-info me-1" style="opacity:0.5;"></i>
                <strong>Energy Efficiency Gain</strong>
                <p style="font-size:0.85rem; margin:8px 0 0; color:var(--text-muted);">
                    The optimized policy reduces daily lab energy consumption by
                    <strong class="font-monospace">12.60 kWh</strong>, translating to a
                    <strong class="font-monospace">19.91%</strong> improvement over baseline operations.
                </p>
            </div>
        </div>
        <div class="col-md-6">
            <div class="equation-box" style="font-size:0.85rem;">
                <i class="fa-solid fa-seedling me-1" style="opacity:0.5;"></i>
                <strong>Environmental Offset</strong>
                <p style="font-size:0.85rem; margin:8px 0 0; color:var(--text-muted);">
                    Annual carbon prevention of <strong class="font-monospace">2.53 Tons CO&#8322;</strong>
                    is equivalent to planting <strong class="font-monospace">126 trees</strong>, with a
                    financial saving of <strong class="font-monospace">55,480 BDT/year</strong>.
                </p>
            </div>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
