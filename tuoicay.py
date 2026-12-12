html_content = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Hệ Thống Tưới Cây Tự Động 4 Chậu</title>
  <script src="https://unpkg.com/mqtt/dist/mqtt.min.js"></script>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --card-border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --primary: #10b981;
      --primary-hover: #059669;
      --danger: #ef4444;
      --warning: #f59e0b;
      --info: #3b82f6;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { background: var(--bg); color: var(--text); padding: 16px; max-width: 520px; margin: 0 auto; padding-bottom: 40px; }
    header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
    h1 { font-size: 1.2rem; font-weight: 700; }
    .status-badge {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 6px 12px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
      background: rgba(239, 68, 68, 0.15); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.3);
    }
    .status-badge.connected {
      background: rgba(16, 185, 129, 0.15); color: #6ee7b7; border-color: rgba(16, 185, 129, 0.3);
    }
    .dot { width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
    .card {
      background: var(--card); border: 1px solid var(--card-border);
      border-radius: 14px; padding: 16px; margin-bottom: 14px;
    }
    .card-title { font-size: 0.9rem; color: var(--muted); margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .pot-box {
      background: rgba(15, 23, 42, 0.6); border: 1px solid var(--card-border);
      border-radius: 12px; padding: 12px;
    }
    .pot-name { font-size: 0.85rem; font-weight: 600; margin-bottom: 2px; }
    .pot-note { font-size: 0.72rem; color: var(--muted); margin-bottom: 8px; }
    .pot-val { font-size: 1.5rem; font-weight: 700; color: var(--info); }
    .bar-bg { height: 6px; background: #334155; border-radius: 999px; overflow: hidden; margin-top: 6px; }
    .bar-fill { height: 100%; background: var(--info); width: 0%; transition: width 0.4s ease; }
    .controls { display: flex; flex-direction: column; gap: 10px; }
    .row { display: flex; gap: 8px; }
    button {
      flex: 1; padding: 12px; border: none; border-radius: 10px;
      font-size: 0.95rem; font-weight: 600; cursor: pointer; transition: opacity 0.2s;
    }
    button:active { opacity: 0.8; }
    .btn-on { background: var(--primary); color: #06281e; }
    .btn-off { background: var(--danger); color: #fff; }
    .btn-sec { background: #334155; color: var(--text); font-size: 0.85rem; padding: 10px; }
    .btn-sec.active { background: var(--info); color: #fff; }
    select, input {
      width: 100%; padding: 10px 12px; border-radius: 8px;
      border: 1px solid var(--card-border); background: #0f172a; color: var(--text);
      font-size: 0.9rem; margin-top: 4px; margin-bottom: 10px;
    }
    label { font-size: 0.8rem; color: var(--muted); }
    .pump-state {
      display: flex; justify-content: space-between; align-items: center;
      padding: 10px 12px; border-radius: 10px; background: rgba(15, 23, 42, 0.6);
      margin-bottom: 10px; font-size: 0.9rem;
    }
    .log { font-size: 0.75rem; color: var(--muted); max-height: 90px; overflow-y: auto; line-height: 1.4; }
    .hidden { display: none; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Tưới Cây Ban Công</h1>
      <div style="font-size: 0.75rem; color: var(--muted);">Mạch vòng kín 4 chậu • R385</div>
    </div>
    <div id="connBadge" class="status-badge">
      <span class="dot"></span>
      <span id="connText">Chưa kết nối</span>
    </div>
  </header>

  <!-- Trạng thái độ ẩm 4 chậu -->
  <div class="card">
    <div class="card-title">
      <span>Độ ẩm đất theo thời gian thực</span>
      <span id="lastUpdate" style="font-size: 0.75rem;">--:--:--</span>
    </div>
    <div class="grid-2">
      <div class="pot-box">
        <div class="pot-name">Chậu 1: Hoa giấy</div>
        <div class="pot-note">Nhu cầu: Vừa</div>
        <div class="pot-val" id="m1">--%</div>
        <div class="bar-bg"><div class="bar-fill" id="b1"></div></div>
      </div>
      <div class="pot-box">
        <div class="pot-name">Chậu 2: Cây ưa ẩm</div>
        <div class="pot-note">Nhu cầu: Nhiều nhất</div>
        <div class="pot-val" id="m2">--%</div>
        <div class="bar-bg"><div class="bar-fill" id="b2"></div></div>
      </div>
      <div class="pot-box">
        <div class="pot-name">Chậu 3: Mộc hương</div>
        <div class="pot-note">Nhu cầu: Ít nhất</div>
        <div class="pot-val" id="m3">--%</div>
        <div class="bar-bg"><div class="bar-fill" id="b3"></div></div>
      </div>
      <div class="pot-box">
        <div class="pot-name">Chậu 4: Hoa giấy</div>
        <div class="pot-note">Nhu cầu: Vừa</div>
        <div class="pot-val" id="m4">--%</div>
        <div class="bar-bg"><div class="bar-fill" id="b4"></div></div>
      </div>
    </div>
  </div>

  <!-- Điều khiển bơm -->
  <div class="card">
    <div class="card-title">
      <span>Điều khiển máy bơm R385</span>
      <button class="btn-sec" style="flex:0 0 auto; padding: 4px 10px; font-size:0.75rem;" onclick="toggleSettings()">Cài đặt EMQX</button>
    </div>

    <div class="pump-state">
      <span>Trạng thái bơm: <strong id="pumpStatus" style="color: var(--muted);">ĐANG TẮT</strong></span>
      <span>Chế độ: <strong id="modeStatus" style="color: var(--info);">TỰ ĐỘNG</strong></span>
    </div>

    <div class="controls">
      <div>
        <label for="duration">Thời gian tưới thủ công (giây):</label>
        <select id="duration">
          <option value="5">5 giây (Nhấp thử ống)</option>
          <option value="10" selected>10 giây (Tưới nhẹ)</option>
          <option value="20">20 giây (Tưới vừa)</option>
          <option value="30">30 giây (Tưới đẫm)</option>
        </select>
      </div>
      <div class="row">
        <button class="btn-on" onclick="sendPump(1)">BẬT BƠM NGAY</button>
        <button class="btn-off" onclick="sendPump(0)">TẮT BƠM</button>
      </div>
      <div class="row">
        <button id="btnAuto" class="btn-sec active" onclick="sendMode('auto')">Chế độ Tự động</button>
        <button id="btnManual" class="btn-sec" onclick="sendMode('manual')">Chế độ Thủ công</button>
      </div>
    </div>
  </div>

  <!-- Cấu hình EMQX Cloud (Lưu trên trình duyệt điện thoại, không lộ mật khẩu lên GitHub) -->
  <div id="settingsCard" class="card">
    <div class="card-title">
      <span>Cấu hình kết nối EMQX Cloud (WSS)</span>
    </div>
    <label>Broker Host (ví dụ: xxxxxxxx.ala.asia-southeast1.emqxsl.com):</label>
    <input type="text" id="cfgHost" placeholder="xxxxxxxx.ala.asia-southeast1.emqxsl.com" />

    <div class="row">
      <div style="flex:1">
        <label>Port WSS:</label>
        <input type="number" id="cfgPort" value="8084" />
      </div>
      <div style="flex:1">
        <label>Client ID:</label>
        <input type="text" id="cfgClient" />
      </div>
    </div>

    <label>MQTT Username:</label>
    <input type="text" id="cfgUser" placeholder="Tên đăng nhập EMQX" />

    <label>MQTT Password:</label>
    <input type="password" id="cfgPass" placeholder="Mật khẩu EMQX" />

    <div class="row">
      <div style="flex:1">
        <label>Topic nhận dữ liệu:</label>
        <input type="text" id="cfgSub" value="tuoicay/status" />
      </div>
      <div style="flex:1">
        <label>Topic gửi lệnh:</label>
        <input type="text" id="cfgPub" value="tuoicay/control" />
      </div>
    </div>

    <button class="btn-on" style="width:100%;" onclick="saveAndConnect()">Lưu & Kết nối EMQX</button>
  </div>

  <!-- Nhật ký hoạt động -->
  <div class="card">
    <div class="card-title"><span>Nhật ký tín hiệu</span></div>
    <div id="logBox" class="log">Sẵn sàng. Nhập thông tin EMQX Cloud để kết nối...</div>
  </div>

  <script>
    // Giá trị mặc định (có thể điền sẵn hoặc nhập trực tiếp trên giao diện điện thoại)
    const DEFAULTS = {
      host: "",
      port: 8084,
      user: "",
      pass: "",
      subTopic: "tuoicay/status",
      pubTopic: "tuoicay/control"
    };

    let client = null;

    function addLog(msg) {
      const box = document.getElementById("logBox");
      const time = new Date().toLocaleTimeString("vi-VN");
      box.innerHTML = `[${time}] ${msg}<br>` + box.innerHTML;
    }

    function toggleSettings() {
      document.getElementById("settingsCard").classList.toggle("hidden");
    }

    function loadConfig() {
      const saved = JSON.parse(localStorage.getItem("emqx_irrigation_cfg") || "{}");
      document.getElementById("cfgHost").value = saved.host || DEFAULTS.host;
      document.getElementById("cfgPort").value = saved.port || DEFAULTS.port;
      document.getElementById("cfgUser").value = saved.user || DEFAULTS.user;
      document.getElementById("cfgPass").value = saved.pass || DEFAULTS.pass;
      document.getElementById("cfgSub").value = saved.subTopic || DEFAULTS.subTopic;
      document.getElementById("cfgPub").value = saved.pubTopic || DEFAULTS.pubTopic;
      document.getElementById("cfgClient").value = "web_" + Math.random().toString(16).slice(2, 8);
      return saved;
    }

    function saveAndConnect() {
      const cfg = {
        host: document.getElementById("cfgHost").value.trim(),
        port: parseInt(document.getElementById("cfgPort").value, 10) || 8084,
        user: document.getElementById("cfgUser").value.trim(),
        pass: document.getElementById("cfgPass").value,
        subTopic: document.getElementById("cfgSub").value.trim() || "tuoicay/status",
        pubTopic: document.getElementById("cfgPub").value.trim() || "tuoicay/control"
      };
      if (!cfg.host) {
        alert("Vui lòng nhập Broker Host từ trang EMQX Cloud!");
        return;
      }
      localStorage.setItem("emqx_irrigation_cfg", JSON.stringify(cfg));
      connectMQTT(cfg);
    }

    function setConnUI(connected, label) {
      const badge = document.getElementById("connBadge");
      const text = document.getElementById("connText");
      text.textContent = label;
      if (connected) {
        badge.classList.add("connected");
      } else {
        badge.classList.remove("connected");
      }
    }

    function updatePot(idx, val) {
      if (val === undefined || val === null || isNaN(val)) return;
      const pct = Math.max(0, Math.min(100, Math.round(val)));
      document.getElementById("m" + idx).textContent = pct + "%";
      const bar = document.getElementById("b" + idx);
      bar.style.width = pct + "%";
      bar.style.background = pct < 30 ? "#ef4444" : (pct < 60 ? "#f59e0b" : "#10b981");
    }

    function connectMQTT(cfg) {
      if (client) {
        try { client.end(true); } catch (e) {}
      }
      const url = `wss://${cfg.host}:${cfg.port}/mqtt`;
      setConnUI(false, "Đang kết nối...");
      addLog(`Đang kết nối tới ${cfg.host}...`);

      client = mqtt.connect(url, {
        clientId: document.getElementById("cfgClient").value,
        username: cfg.user,
        password: cfg.pass,
        clean: true,
        connectTimeout: 8000,
        reconnectPeriod: 4000
      });

      client.on("connect", () => {
        setConnUI(true, "Đã kết nối EMQX");
        addLog("Kết nối EMQX Cloud thành công!");
        document.getElementById("settingsCard").classList.add("hidden");
        client.subscribe(cfg.subTopic, (err) => {
          if (!err) addLog(`Đã lắng nghe topic: ${cfg.subTopic}`);
        });
      });

      client.on("message", (topic, payload) => {
        try {
          const data = JSON.parse(payload.toString());
          if (Array.isArray(data.moisture)) {
            data.moisture.forEach((v, i) => updatePot(i + 1, v));
          } else {
            updatePot(1, data.m1);
            updatePot(2, data.m2);
            updatePot(3, data.m3);
            updatePot(4, data.m4);
          }

          if (data.pump !== undefined) {
            const isOn = data.pump === 1 || data.pump === true || data.pump === "ON";
            const pEl = document.getElementById("pumpStatus");
            pEl.textContent = isOn ? "ĐANG CHẠY" : "ĐANG TẮT";
            pEl.style.color = isOn ? "#10b981" : "#94a3b8";
          }

          if (data.mode !== undefined) {
            const isAuto = data.mode === "auto" || data.mode === 1 || data.mode === true;
            document.getElementById("modeStatus").textContent = isAuto ? "TỰ ĐỘNG" : "THỦ CÔNG";
            document.getElementById("btnAuto").classList.toggle("active", isAuto);
            document.getElementById("btnManual").classList.toggle("active", !isAuto);
          }

          document.getElementById("lastUpdate").textContent = new Date().toLocaleTimeString("vi-VN");
        } catch (e) {
          addLog("Nhận dữ liệu: " + payload.toString());
        }
      });

      client.on("error", (err) => {
        setConnUI(false, "Lỗi kết nối");
        addLog("Lỗi MQTT: " + err.message);
      });

      client.on("close", () => {
        setConnUI(false, "Mất kết nối");
      });
    }

    function sendCommand(obj) {
      if (!client || !client.connected) {
        alert("Chưa kết nối tới EMQX Cloud!");
        return;
      }
      const cfg = JSON.parse(localStorage.getItem("emqx_irrigation_cfg") || "{}");
      const topic = cfg.pubTopic || DEFAULTS.pubTopic;
      const msg = JSON.stringify(obj);
      client.publish(topic, msg);
      addLog(`Đã gửi lệnh: ${msg}`);
    }

    function sendPump(state) {
      const dur = parseInt(document.getElementById("duration").value, 10) || 10;
      if (state === 1) {
        sendCommand({ pump: 1, duration: dur });
      } else {
        sendCommand({ pump: 0 });
      }
    }

    function sendMode(mode) {
      sendCommand({ mode: mode });
    }

    window.addEventListener("DOMContentLoaded", () => {
      const cfg = loadConfig();
      if (cfg.host) {
        connectMQTT(cfg);
      }
    });
  </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Saved index.html successfully")