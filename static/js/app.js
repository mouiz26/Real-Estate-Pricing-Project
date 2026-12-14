document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("predictForm");
  const submitBtn = document.getElementById("submitBtn");
  const btnText = document.getElementById("btnText");
  const btnSpinner = document.getElementById("btnSpinner");

  const resultPlaceholder = document.getElementById("resultPlaceholder");
  const resultBox = document.getElementById("resultBox");
  const errorBox = document.getElementById("errorBox");

  const priceDzdEl = document.getElementById("priceDzd");
  const priceCentimesEl = document.getElementById("priceCentimes");
  const pricePerM2El = document.getElementById("pricePerM2");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    errorBox.classList.add("d-none");
    submitBtn.disabled = true;
    btnText.textContent = "Predicting...";
    btnSpinner.classList.remove("d-none");

    const payload = {
      wilaya_code: Number(document.getElementById("wilaya_code").value),
      property_type: Number(document.getElementById("property_type").value),
      location_tier: Number(document.getElementById("location_tier").value),
      surface_m2: Number(document.getElementById("surface_m2").value),
      rooms: Number(document.getElementById("rooms").value),
      bathrooms: Number(document.getElementById("bathrooms").value),
      floor: Number(document.getElementById("floor").value),
      building_age_years: Number(document.getElementById("building_age_years").value),
      condition_score: Number(document.getElementById("condition_score").value),
      distance_to_center_km: Number(document.getElementById("distance_to_center_km").value),
      has_elevator: document.getElementById("has_elevator").checked ? 1 : 0,
      has_parking: document.getElementById("has_parking").checked ? 1 : 0,
      has_garden_or_terrace: document.getElementById("has_garden_or_terrace").checked ? 1 : 0,
      has_legal_deed: document.getElementById("has_legal_deed").checked ? 1 : 0,
    };

    try {
      const response = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Unable to compute prediction.");
      }

      priceDzdEl.textContent = data.formatted_dzd;
      priceCentimesEl.textContent = data.formatted_centimes;
      pricePerM2El.textContent = data.price_per_m2;

      resultPlaceholder.classList.add("d-none");
      resultBox.classList.remove("d-none");
    } catch (err) {
      errorBox.textContent = err.message;
      errorBox.classList.remove("d-none");
    } finally {
      submitBtn.disabled = false;
      btnText.textContent = "Predict House Price";
      btnSpinner.classList.add("d-none");
    }
  });
});
