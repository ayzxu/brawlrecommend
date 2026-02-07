const qs = (id) => document.getElementById(id);

const parseIds = (value) => {
  if (!value) return [];
  return value
    .split(",")
    .map((v) => v.trim())
    .filter(Boolean)
    .map((v) => Number.parseInt(v, 10))
    .filter((v) => Number.isFinite(v));
};

const buildRequest = () => {
  const mapId = Number.parseInt(qs("mapId").value, 10);
  const pickOrder = Number.parseInt(qs("pickOrder").value, 10);
  const rosterRaw = qs("rosterJson").value.trim();
  let roster = null;
  if (rosterRaw) {
    roster = JSON.parse(rosterRaw);
  }

  return {
    map_id: mapId,
    draft: {
      ally_picks: parseIds(qs("allyPicks").value),
      enemy_picks: parseIds(qs("enemyPicks").value),
      bans: parseIds(qs("bans").value),
      pick_order: pickOrder,
    },
    roster,
  };
};

const fetchJson = async (url, options) => {
  const response = await fetch(url, options);
  const text = await response.text();
  try {
    return { ok: response.ok, status: response.status, data: JSON.parse(text) };
  } catch {
    return { ok: response.ok, status: response.status, data: text };
  }
};

const setOutput = (id, payload) => {
  qs(id).textContent = typeof payload === "string" ? payload : JSON.stringify(payload, null, 2);
};

qs("healthBtn").addEventListener("click", async () => {
  const base = qs("apiBase").value.trim();
  const result = await fetchJson(`${base}/health`);
  setOutput("healthOutput", result);
});

qs("mapsBtn").addEventListener("click", async () => {
  const base = qs("apiBase").value.trim();
  const result = await fetchJson(`${base}/maps`);
  setOutput("healthOutput", result);
});

qs("brawlersBtn").addEventListener("click", async () => {
  const base = qs("apiBase").value.trim();
  const result = await fetchJson(`${base}/brawlers`);
  setOutput("healthOutput", result);
});

qs("brawlersApiBtn").addEventListener("click", async () => {
  const base = qs("apiBase").value.trim();
  const result = await fetchJson(`${base}/external/brawlers`);
  setOutput("healthOutput", result);
});

qs("recommendBtn").addEventListener("click", async () => {
  const base = qs("apiBase").value.trim();
  try {
    const payload = buildRequest();
    const result = await fetchJson(`${base}/recommend`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    setOutput("recommendOutput", result);
  } catch (err) {
    setOutput("recommendOutput", { ok: false, error: err.message });
  }
});
