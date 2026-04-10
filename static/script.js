document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("shippingForm");
    const btn = document.getElementById("calculateBtn");
    const errorBox = document.getElementById("error");
    const resultsSection = document.getElementById("results");
    const summaryDiv = document.getElementById("shipmentSummary");
    const ratesGrid = document.getElementById("ratesGrid");
    const noResults = document.getElementById("noResults");
    const sortSelect = document.getElementById("sortBy");
    const expandAllBtn = document.getElementById("expandAllBtn");

    const originInput = document.getElementById("originZip");
    const destInput = document.getElementById("destZip");
    const originHint = document.getElementById("originZipHint");
    const destHint = document.getElementById("destZipHint");

    let allRates = [];
    let allExpanded = false;

    const CARRIER_ORDER = ["USPS", "UPS", "FedEx", "DHL"];

    // ZIP code input: digits only
    document.querySelectorAll('input[maxlength="5"]').forEach(input => {
        input.addEventListener("input", (e) => {
            e.target.value = e.target.value.replace(/\D/g, "");
        });
    });

    // Live ZIP code lookup
    let originTimer = null;
    let destTimer = null;

    originInput.addEventListener("input", () => {
        clearTimeout(originTimer);
        const val = originInput.value.trim();
        if (val.length < 5) {
            originHint.textContent = "";
            originHint.className = "zip-hint";
            originInput.classList.remove("input-valid", "input-error");
            return;
        }
        originTimer = setTimeout(() => lookupZip(val, originHint, originInput), 300);
    });

    destInput.addEventListener("input", () => {
        clearTimeout(destTimer);
        const val = destInput.value.trim();
        if (val.length < 5) {
            destHint.textContent = "";
            destHint.className = "zip-hint";
            destInput.classList.remove("input-valid", "input-error");
            return;
        }
        destTimer = setTimeout(() => lookupZip(val, destHint, destInput), 300);
    });

    async function lookupZip(zip, hintEl, inputEl) {
        hintEl.textContent = "";
        hintEl.className = "zip-hint";
        inputEl.classList.remove("input-valid", "input-error");

        try {
            const res = await fetch(`/api/lookup_zip?zip=${zip}`);
            const data = await res.json();
            if (data.valid) {
                hintEl.textContent = `${data.city}, ${data.state}`;
                hintEl.className = "zip-hint zip-valid";
                inputEl.classList.add("input-valid");
                inputEl.classList.remove("input-error");
            } else {
                hintEl.textContent = data.error || "Invalid ZIP code";
                hintEl.className = "zip-hint zip-error";
                inputEl.classList.add("input-error");
                inputEl.classList.remove("input-valid");
            }
        } catch {
            hintEl.textContent = "";
            hintEl.className = "zip-hint";
        }
    }

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        errorBox.style.display = "none";
        resultsSection.style.display = "none";

        const btnText = btn.innerHTML;
        btn.innerHTML = '<div class="spinner"></div> Calculating...';
        btn.classList.add("loading");

        const payload = {
            weight: document.getElementById("weight").value,
            length: document.getElementById("length").value,
            width: document.getElementById("width").value,
            height: document.getElementById("height").value,
            origin_zip: originInput.value,
            dest_zip: destInput.value,
            is_residential: document.getElementById("residential").checked,
        };

        try {
            const res = await fetch("/api/calculate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            const data = await res.json();

            if (!res.ok) {
                const msgs = Array.isArray(data.error) ? data.error : [data.error];
                errorBox.innerHTML = msgs.map(m => `<div>${m}</div>`).join("");
                errorBox.style.display = "block";

                // Mark invalid fields
                msgs.forEach(msg => {
                    if (msg.toLowerCase().includes("origin")) {
                        originInput.classList.add("input-error");
                        originInput.classList.remove("input-valid");
                    }
                    if (msg.toLowerCase().includes("destination")) {
                        destInput.classList.add("input-error");
                        destInput.classList.remove("input-valid");
                    }
                });
                return;
            }

            allRates = data.rates;
            renderSummary(data.shipment_info);
            allExpanded = false;
            expandAllBtn.textContent = "Expand All";
            renderRates();
            resultsSection.style.display = "block";
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        } catch (err) {
            errorBox.textContent = "Failed to connect to the server. Make sure the application is running.";
            errorBox.style.display = "block";
        } finally {
            btn.innerHTML = btnText;
            btn.classList.remove("loading");
        }
    });

    expandAllBtn.addEventListener("click", () => {
        allExpanded = !allExpanded;
        expandAllBtn.textContent = allExpanded ? "Collapse All" : "Expand All";
        document.querySelectorAll(".carrier-group").forEach(group => {
            group.classList.toggle("open", allExpanded);
        });
    });

    sortSelect.addEventListener("change", () => renderRates());

    function renderSummary(info) {
        summaryDiv.innerHTML = `
            <div class="summary-item summary-route">
                <span class="summary-label">Route</span>
                <span class="summary-value">${info.origin_display}</span>
                <span class="summary-arrow">
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5">
                        <line x1="5" y1="12" x2="19" y2="12"/>
                        <polyline points="12 5 19 12 12 19"/>
                    </svg>
                </span>
                <span class="summary-value">${info.dest_display}</span>
            </div>
            <div class="summary-details">
                <div class="summary-item">
                    <span class="summary-label">Zone</span>
                    <span class="summary-value">${info.estimated_zone}</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">Actual Weight</span>
                    <span class="summary-value">${info.weight_lbs} lbs</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">Dim Weight</span>
                    <span class="summary-value">${info.dim_weight} lbs</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">Billable Weight</span>
                    <span class="summary-value">${info.billable_weight} lbs</span>
                </div>
                <div class="summary-item">
                    <span class="summary-label">Dimensions</span>
                    <span class="summary-value">${info.dimensions}</span>
                </div>
            </div>
        `;
    }

    function parseTransitDays(transit) {
        const match = transit.match(/(\d+)/);
        return match ? parseInt(match[1]) : 99;
    }

    function sortRates(rates) {
        const sortBy = sortSelect.value;
        const sorted = [...rates];
        switch (sortBy) {
            case "price":
                sorted.sort((a, b) => a.price - b.price);
                break;
            case "price-desc":
                sorted.sort((a, b) => b.price - a.price);
                break;
            case "speed":
                sorted.sort((a, b) => parseTransitDays(a.transit_days) - parseTransitDays(b.transit_days));
                break;
        }
        return sorted;
    }

    function groupByCarrier(rates) {
        const groups = {};
        for (const rate of rates) {
            if (!groups[rate.carrier]) groups[rate.carrier] = [];
            groups[rate.carrier].push(rate);
        }
        return groups;
    }

    function renderRates() {
        const sorted = sortRates(allRates);

        if (sorted.length === 0) {
            ratesGrid.innerHTML = "";
            noResults.style.display = "block";
            return;
        }
        noResults.style.display = "none";

        const groups = groupByCarrier(sorted);
        const globalCheapest = Math.min(...sorted.map(r => r.price));

        const carriersByPrice = Object.keys(groups).sort((a, b) => {
            const aMin = Math.min(...groups[a].map(r => r.price));
            const bMin = Math.min(...groups[b].map(r => r.price));
            return aMin - bMin;
        });

        ratesGrid.innerHTML = carriersByPrice.map(carrier => {
            const rates = groups[carrier];
            const lowestPrice = Math.min(...rates.map(r => r.price));
            const fastestTransit = rates.reduce((best, r) =>
                parseTransitDays(r.transit_days) < parseTransitDays(best.transit_days) ? r : best
            ).transit_days;
            const isGlobalCheapest = lowestPrice === globalCheapest;
            const openClass = allExpanded ? "open" : "";

            const serviceRows = rates.map(rate => {
                const isCheapest = rate.price === globalCheapest;
                const breakdownParts = [];
                if (rate.base_rate) breakdownParts.push(`Base: $${rate.base_rate.toFixed(2)}`);
                if (rate.fuel_surcharge) breakdownParts.push(`Fuel: +$${rate.fuel_surcharge.toFixed(2)}`);
                if (rate.residential_surcharge) breakdownParts.push(`Residential: +$${rate.residential_surcharge.toFixed(2)}`);
                if (rate.other_surcharges) breakdownParts.push(`Other: +$${rate.other_surcharges.toFixed(2)}`);
                const breakdown = breakdownParts.length > 1 ? breakdownParts.join(" &middot; ") : "";

                return `
                    <div class="rate-row ${isCheapest ? "cheapest" : ""}">
                        <div class="rate-info">
                            <div class="rate-service">${rate.service.replace(rate.carrier + " ", "").replace(rate.carrier, "")}</div>
                            <div class="rate-transit">
                                <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                                    <circle cx="12" cy="12" r="10"/>
                                    <polyline points="12 6 12 12 16 14"/>
                                </svg>
                                ${rate.transit_days}
                            </div>
                            ${breakdown ? `<div class="rate-breakdown">${breakdown}</div>` : ""}
                            ${rate.notes ? `<div class="rate-notes">${rate.notes}</div>` : ""}
                        </div>
                        <div class="rate-price-section">
                            <div class="rate-price">$${rate.price.toFixed(2)}</div>
                            ${isCheapest ? '<div class="cheapest-badge">Best Overall</div>' : ""}
                        </div>
                    </div>
                `;
            }).join("");

            return `
                <div class="carrier-group ${openClass}" data-carrier="${carrier}">
                    <button type="button" class="carrier-group-header" aria-expanded="false">
                        <div class="carrier-badge ${carrier}">${carrier}</div>
                        <div class="carrier-header-info">
                            <div class="carrier-header-name">${carrier}</div>
                            <div class="carrier-header-meta">
                                ${rates.length} service${rates.length > 1 ? "s" : ""} &middot; Fastest: ${fastestTransit}
                            </div>
                        </div>
                        <div class="carrier-header-right">
                            <div class="carrier-header-price">
                                ${isGlobalCheapest ? '<span class="cheapest-badge visible">Best Price</span>' : ""}
                                <span class="from-label">from</span>
                                <span class="from-price">$${lowestPrice.toFixed(2)}</span>
                            </div>
                            <svg class="chevron" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5">
                                <polyline points="6 9 12 15 18 9"/>
                            </svg>
                        </div>
                    </button>
                    <div class="carrier-group-body">
                        ${serviceRows}
                    </div>
                </div>
            `;
        }).join("");

        document.querySelectorAll(".carrier-group-header").forEach(header => {
            header.addEventListener("click", () => {
                const group = header.closest(".carrier-group");
                group.classList.toggle("open");
                header.setAttribute("aria-expanded", group.classList.contains("open"));
            });
        });
    }
});
