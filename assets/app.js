{
  const cfg = window.SITE_CONFIG || {};
  const pad = n => String(n).padStart(2, "0");
  const localISO = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const addDays = n => { const d = new Date(); d.setDate(d.getDate() + n); return localISO(d); };
  const ddmm = iso => iso.slice(8, 10) + iso.slice(5, 7);

  // Affiliate link via Travelpayouts tracking (same format as their "Create link" tool)
  const buildUrl = (from, to, depart, ret, pax) => {
    const target = (cfg.searchBase || "https://www.aviasales.com/search/") +
      from + ddmm(depart) + to + (ret ? ddmm(ret) : "") + pax;
    return "https://tp.media/r?campaign_id=" + (cfg.campaignId || 100) +
      "&marker=" + encodeURIComponent(cfg.marker || "") +
      "&p=" + (cfg.programId || 4114) +
      (cfg.trs ? "&trs=" + encodeURIComponent(cfg.trs) : "") +
      "&u=" + encodeURIComponent(target);
  };

  document.querySelectorAll("form[data-search]").forEach(form => {
    const q = name => form.querySelector(`[name="${name}"]`);
    const err = form.querySelector("[data-err]");
    const go = form.querySelector("[data-go]");
    const retField = form.querySelector("[data-ret]");
    q("depart").value = addDays(14); q("depart").min = addDays(0);
    q("ret").value = addDays(21); q("ret").min = addDays(0);
    const isReturn = () => form.querySelector('input[name="trip"]:checked').value === "return";
    form.querySelectorAll('input[name="trip"]').forEach(r =>
      r.addEventListener("change", () => { retField.style.visibility = isReturn() ? "visible" : "hidden"; }));
    const showErr = m => { err.textContent = m; err.style.display = m ? "block" : "none"; };

    form.addEventListener("submit", ev => {
      ev.preventDefault();
      const from = q("from").value.trim().toUpperCase();
      const to = q("to").value.trim().toUpperCase();
      const depart = q("depart").value;
      const ret = isReturn() ? q("ret").value : "";
      const pax = q("pax").value;
      if (!/^[A-Z]{3}$/.test(from) || !/^[A-Z]{3}$/.test(to)) return showErr("Please use 3-letter airport codes, for example DXB or LHE.");
      if (from === to) return showErr("Departure and destination can't be the same.");
      if (!depart) return showErr("Please choose a departure date.");
      if (isReturn() && (!ret || ret < depart)) return showErr("Return date must be after the departure date.");
      showErr("");
      const url = buildUrl(from, to, depart, ret, pax);
      go.href = url;
      go.textContent = `See ${from} → ${to} fares →`;
      go.style.display = "inline-block";
      try { window.open(url, "_blank", "noopener"); } catch (_) {}
    });
  });

  // Optional Travelpayouts widget
  document.querySelectorAll("[data-widget]").forEach(slot => {
    if (!cfg.widgetSrc) { slot.style.display = "none"; return; }
    slot.textContent = "";
    slot.classList.add("on");
    const s = document.createElement("script");
    s.async = true; s.charset = "utf-8"; s.src = cfg.widgetSrc;
    slot.appendChild(s);
  });
}
