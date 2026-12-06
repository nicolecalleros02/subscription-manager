// Submit buttons
const name = document.getElementById("name");
const price = document.getElementById("price");
const cycle= document.getElementById("cycle");
const category = document.getElementById("category");
const billDate = document.getElementById("billDate");
const urlLink = document.getElementById("urlLink");
const remind = document.getElementById("remind");


// Success modal
const toggleModal = (person, motionEnabled) => {
    let modal = document.getElementById("success-modal");
    let modalContent = document.getElementById("modal-text");
    
    // TODO: Update modal display to flex
    modal.style.display = "flex";

    // TODO: Update modal text to personalized message
    modalContent.textContent = "Eye's up " + person.clas + "!";

    // Set modal timeout to 5 seconds
    setTimeout(() => {
      modal.style.display = "none";
      clearInterval(intervalId);
    }, 5000);
    
    //Close button
    let modalButton = document.getElementById("modal-button");

    modalButton.addEventListener("click", () => {
    modal.style.display = "none";
    clearInterval(intervalId);
})
}

// === Add Subscription Form Enhancements ===
(function enhanceAddSubscription() {
    function run() {
        if (!window.location.pathname.toLowerCase().includes("addsubscription")) return;

        function convertToDropdown(inputEl, options, defaultValue) {
            if (!inputEl || inputEl.tagName === "SELECT") return inputEl;
            const select = document.createElement("select");
            select.id = inputEl.id;
            select.name = inputEl.name;
            select.className = inputEl.className;
            select.style.width = "100%";

            options.forEach((optText) => {
                const opt = document.createElement("option");
                opt.value = optText;
                opt.textContent = optText;
                if (optText === defaultValue) opt.selected = true;
                select.appendChild(opt);
            });

            inputEl.replaceWith(select);
            return select;
        }

        // 1. Name -> text
        const nameEl = document.getElementById("name");
        if (nameEl) {
            nameEl.type = "text";
            nameEl.placeholder = "e.g., Netflix, Spotify";
        }

        // 2. Price -> currency dropdown + number amount
        const priceEl = document.getElementById("price");
        if (priceEl && !document.getElementById("currency")) {
            priceEl.type = "number";
            priceEl.step = "0.01";
            priceEl.min = "0";
            priceEl.placeholder = "0.00";

            const wrapper = document.createElement("div");
            wrapper.style.display = "flex";
            wrapper.style.gap = "6px";
            wrapper.style.width = "100%";

            const currencySelect = document.createElement("select");
            currencySelect.id = "currency";
            currencySelect.name = "currency";
            [
                { value: "USD", label: "USD ($)" },
                { value: "EUR", label: "EUR (€)" },
                { value: "GBP", label: "GBP (£)" },
                { value: "CAD", label: "CAD ($)" },
                { value: "MXN", label: "MXN ($)" }
            ].forEach(({ value, label }) => {
                const opt = document.createElement("option");
                opt.value = value;
                opt.textContent = label;
                currencySelect.appendChild(opt);
            });

            priceEl.parentNode.insertBefore(wrapper, priceEl);
            wrapper.appendChild(currencySelect);
            wrapper.appendChild(priceEl);
            priceEl.style.flex = "1";
            priceEl.style.minWidth = "0";
        }

        // 3. Billing Cycle -> dropdown
        const billingCycleEl = convertToDropdown(
            document.getElementById("cycle"),
            ["Weekly", "Monthly", "Quarterly", "Yearly"],
            "Monthly"
        );

        // 4. Category -> dropdown
        convertToDropdown(
            document.getElementById("category"),
            ["Entertainment", "Music", "Productivity", "Cloud Storage", "Utilities", "Fitness", "Gaming", "Other"],
            "Entertainment"
        );

        // 5. Next Billing Date -> calendar picker + typeable date
        const nextBillingDateEl = document.getElementById("billDate");
        if (nextBillingDateEl) {
            nextBillingDateEl.type = "date";
        }

        // 6. Cancellation URL -> text + fix label typo
        const cancelUrlEl = document.getElementById("urlLink");
        if (cancelUrlEl) {
            cancelUrlEl.type = "text";
            cancelUrlEl.placeholder = "https://example.com/cancel";
        }
        const cancelLabel = document.querySelector('label[for="urlLink"]');
        if (cancelLabel) cancelLabel.textContent = "Cancellation URL:";

        // 7. Remind Renewal -> auto-populated from Billing Cycle + Next Billing Date
        const remindRenewalEl = document.getElementById("remind");
        if (remindRenewalEl) {
            remindRenewalEl.type = "date";
        }

        function addMonthsSafely(year, monthIndex, day, monthsToAdd) {
            const target = new Date(year, monthIndex + monthsToAdd, 1);
            const lastDayOfTargetMonth = new Date(
                target.getFullYear(),
                target.getMonth() + 1,
                0
            ).getDate();
            target.setDate(Math.min(day, lastDayOfTargetMonth));
            return target;
        }

        function updateRemindRenewal() {
            if (!nextBillingDateEl || !billingCycleEl || !remindRenewalEl) return;
            const dateVal = nextBillingDateEl.value;
            if (!dateVal) {
                remindRenewalEl.value = "";
                return;
            }

            const [year, month, day] = dateVal.split("-").map(Number);
            let renewalDate;

            switch (billingCycleEl.value) {
                case "Weekly":
                    renewalDate = new Date(year, month - 1, day + 7);
                    break;
                case "Monthly":
                    renewalDate = addMonthsSafely(year, month - 1, day, 1);
                    break;
                case "Quarterly":
                    renewalDate = addMonthsSafely(year, month - 1, day, 3);
                    break;
                case "Yearly":
                    renewalDate = addMonthsSafely(year, month - 1, day, 12);
                    break;
                default:
                    renewalDate = addMonthsSafely(year, month - 1, day, 1);
            }

            const yyyy = renewalDate.getFullYear();
            const mm = String(renewalDate.getMonth() + 1).padStart(2, "0");
            const dd = String(renewalDate.getDate()).padStart(2, "0");

            remindRenewalEl.value = `${yyyy}-${mm}-${dd}`;
        }

        if (billingCycleEl) billingCycleEl.addEventListener("change", updateRemindRenewal);
        if (nextBillingDateEl) {
            nextBillingDateEl.addEventListener("change", updateRemindRenewal);
            nextBillingDateEl.addEventListener("input", updateRemindRenewal);
        }

        // Make the "Add Subscription" heading visible on the dark background
        const title = document.querySelector(".subscription-title-card");
        if (title) title.style.color = "#FFFFFF";

        // Wire up Add Subscription / Save button to POST to Flask
        const submitBtn = document.getElementById("submit-button");
        if (submitBtn && !submitBtn.dataset.wired) {
            submitBtn.dataset.wired = "true";

            const errorMsg = document.createElement("p");
            errorMsg.id = "add-sub-error";
            errorMsg.style.color = "#FF7070"; // Soft Red from Style Guide
            errorMsg.style.fontSize = "13px";
            errorMsg.style.margin = "8px 0 0 0";
            errorMsg.style.display = "none";
            (submitBtn.closest(".add-sub-actions") || submitBtn).after(errorMsg);

            submitBtn.addEventListener("click", async (e) => {
                e.preventDefault();
                errorMsg.style.display = "none";

                const formData = new FormData();
                formData.append("name", document.getElementById("name")?.value || "");
                formData.append("price", document.getElementById("price")?.value || "");
                formData.append("currency", document.getElementById("currency")?.value || "USD");
                formData.append("cycle", document.getElementById("cycle")?.value || "Monthly");
                formData.append("category", document.getElementById("category")?.value || "Other");
                formData.append("billDate", document.getElementById("billDate")?.value || "");
                formData.append("urlLink", document.getElementById("urlLink")?.value || "");
                formData.append("remind", document.getElementById("remind")?.value || "");

                try {
                    const res = await fetch("/addSubscription", {
                        method: "POST",
                        body: formData
                    });
                    const data = await res.json();

                    if (!res.ok) {
                        errorMsg.textContent = data.error || "Could not save subscription.";
                        errorMsg.style.display = "block";
                        return;
                    }

                    window.location.href = data.redirect || "/dashboard";
                } catch (err) {
                    errorMsg.textContent = "Network error while saving subscription.";
                    errorMsg.style.display = "block";
                }
            });
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", run);
    } else {
        run();
    }
})();