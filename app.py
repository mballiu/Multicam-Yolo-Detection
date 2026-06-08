<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>YOLOv8 Multi-Camera</title>
    <style>
      * {
        box-sizing: border-box;
        margin: 0;
        padding: 0;
      }

      body {
        background: #0d1117;
        color: #e6edf3;
        font-family: "Segoe UI", Arial, sans-serif;
        min-height: 100vh;
      }

      header {
        background: #161b22;
        border-bottom: 1px solid #30363d;
        padding: 14px 24px;
        display: flex;
        align-items: center;
        justify-content: space-between;
      }

      header h1 {
        font-size: 1.2rem;
        color: #58a6ff;
        letter-spacing: 1px;
      }

      header span {
        font-size: 0.85rem;
        color: #8b949e;
      }

      .toolbar {
        padding: 14px 24px;
        background: #161b22;
        border-bottom: 1px solid #30363d;
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        align-items: center;
      }

      .toolbar select,
      .toolbar input {
        background: #0d1117;
        border: 1px solid #30363d;
        color: #e6edf3;
        padding: 7px 10px;
        border-radius: 6px;
        font-size: 0.9rem;
        outline: none;
      }

      .toolbar input {
        width: 220px;
      }

      .toolbar input:focus {
        border-color: #58a6ff;
      }

      .btn {
        padding: 7px 16px;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        font-size: 0.9rem;
        font-weight: 600;
        transition: opacity 0.2s;
      }

      .btn:hover {
        opacity: 0.85;
      }

      .btn-add {
        background: #238636;
        color: #fff;
      }

      .btn-remove {
        background: #da3633;
        color: #fff;
        font-size: 0.75rem;
        padding: 4px 10px;
      }

      #status {
        padding: 6px 24px;
        font-size: 0.82rem;
        min-height: 28px;
      }

      .status-ok {
        color: #3fb950;
      }
      .status-err {
        color: #f85149;
      }

      .grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 12px;
        padding: 16px 24px;
      }

      @media (max-width: 600px) {
        .grid {
          grid-template-columns: 1fr;
        }
      }

      .camera-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        overflow: hidden;
      }

      .camera-card img {
        width: 100%;
        display: block;
      }

      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 12px;
        background: #0d1117;
        font-size: 0.85rem;
        color: #8b949e;
      }

      .card-header strong {
        color: #e6edf3;
      }

      .empty-state {
        grid-column: 1 / -1;
        text-align: center;
        padding: 60px 20px;
        color: #8b949e;
      }

      .empty-state .icon {
        font-size: 3rem;
        margin-bottom: 12px;
      }

      #source-hint {
        font-size: 0.78rem;
        color: #8b949e;
        align-self: center;
      }
    </style>
  </head>
  <body>
    <header>
      <h1>🎯 YOLOv8 Multi-Camera</h1>
      <span id="cam-count">0 / 4 cameras</span>
    </header>

    <div class="toolbar">
      <select id="cam-type" onchange="updateHint()">
        <option value="ip">IP Camera (URL)</option>
        <option value="mobile">Mobile (IP Webcam)</option>
        <option value="webcam">PC Webcam (index)</option>
      </select>
      <input
        id="cam-source"
        type="text"
        placeholder="http://192.168.1.x:8080/video"
      />
      <input
        id="cam-name"
        type="text"
        placeholder="Camera name (optional)"
        style="width: 170px"
      />
      <button class="btn btn-add" onclick="addCamera()">+ Add Camera</button>
      <span id="source-hint">Enter the stream URL</span>
    </div>

    <div id="status"></div>

    <div class="grid" id="grid">
      <div class="empty-state">
        <div class="icon">📷</div>
        <p>No cameras added yet. Use the toolbar above to add one.</p>
      </div>
    </div>

    <script>
      let cameras = {};

      // Update the placeholder and hint based on the selected camera type
      function updateHint() {
        const type = document.getElementById("cam-type").value;
        const src = document.getElementById("cam-source");
        const hint = document.getElementById("source-hint");
        if (type === "webcam") {
          src.placeholder = "0  (or 1, 2 ...)";
          hint.textContent = "Index of the PC webcam";
        } else if (type === "mobile") {
          src.placeholder = "http://10.0.9.200:8080/video";
          hint.textContent = "IP Webcam app stream URL";
        } else {
          src.placeholder = "http://192.168.1.x:554/stream";
          hint.textContent = "RTSP or HTTP stream URL";
        }
      }

      function setStatus(msg, ok = true) {
        const el = document.getElementById("status");
        el.textContent = msg;
        el.className = ok ? "status-ok" : "status-err";
      }

      function updateCount() {
        const n = Object.keys(cameras).length;
        document.getElementById("cam-count").textContent = `${n} / 4 cameras`;
      }

      async function addCamera() {
        const type = document.getElementById("cam-type").value;
        const source = document.getElementById("cam-source").value.trim();
        const name =
          document.getElementById("cam-name").value.trim() ||
          `Camera ${Object.keys(cameras).length + 1}`;

        if (!source) {
          setStatus("Please enter a source.", false);
          return;
        }
        if (Object.keys(cameras).length >= 4) {
          setStatus("Maximum 4 cameras reached.", false);
          return;
        }

        setStatus("Connecting…");

        try {
          const res = await fetch("/add_camera", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ type, source, name }),
          });
          const data = await res.json();

          if (!res.ok) {
            setStatus(data.error || "Error", false);
            return;
          }

          cameras[data.id] = { name: data.name };
          renderCamera(data.id, data.name);
          updateCount();
          setStatus(`✔ ${data.name} connected`);
          document.getElementById("cam-source").value = "";
          document.getElementById("cam-name").value = "";
        } catch (e) {
          setStatus("Connection failed: " + e.message, false);
        }
      }

      function renderCamera(id, name) {
        const empty = document.querySelector(".empty-state");
        if (empty) empty.remove();

        const card = document.createElement("div");
        card.className = "camera-card";
        card.id = `card-${id}`;
        card.innerHTML = `
          <div class="card-header">
            <strong>${name}</strong>
            <button class="btn btn-remove" onclick="removeCamera(${id})">✕ Remove</button>
          </div>
          <img src="/video_feed/${id}" alt="${name}"/>
        `;
        document.getElementById("grid").appendChild(card);
      }

      async function removeCamera(id) {
        await fetch(`/remove_camera/${id}`, { method: "DELETE" });
        const card = document.getElementById(`card-${id}`);
        if (card) card.remove();
        delete cameras[id];
        updateCount();
        setStatus("Camera removed.");

        if (Object.keys(cameras).length === 0) {
          document.getElementById("grid").innerHTML = `
            <div class="empty-state">
              <div class="icon">📷</div>
              <p>No cameras added yet. Use the toolbar above to add one.</p>
            </div>`;
        }
      }

      updateHint();
    </script>
  </body>
</html>
