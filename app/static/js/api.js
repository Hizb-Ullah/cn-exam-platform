async function api(method, url, body) {
  const options = { method: method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  try {
    const response = await fetch(url, options);
    let data = {};
    try { data = await response.json(); } catch (e) { data = {}; }
    if (data.served_by) {
      const badge = document.getElementById("server-badge");
      if (badge) { badge.textContent = "Served by: " + data.served_by; }
    }
    return { ok: response.ok, status: response.status, data: data };
  } catch (error) {
    return { ok: false, status: 0, data: { error: "Network error. Please try again." } };
  }
}

function showMessage(id, text, type) {
  const box = document.getElementById(id);
  box.className = "alert alert-" + type;
  box.textContent = text;
}
