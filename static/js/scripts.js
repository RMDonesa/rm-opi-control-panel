
// Back to the login screen, keeping the tab and camera the user was on.
let returningToLogin = false;
function returnToLogin() {
    if (returningToLogin) return;
    returningToLogin = true;
    localStorage.removeItem('loggedIn');
    localStorage.removeItem('userRole');
    const cur = _parseHashAndCam();
    const keepHash = pendingHashTab || cur.tab;
    const keepCam = pendingFocusCam || cur.cam;
    if (keepHash) sessionStorage.setItem('pendingHashTab', keepHash);
    if (keepCam) sessionStorage.setItem('pendingFocusCam', keepCam);
    const qs = keepCam ? ('?cam=' + encodeURIComponent(keepCam)) : '';
    // replace() alone does not reload when only the #tab differs, so set the address, then reload.
    history.replaceState(null, '', '/' + qs + (keepHash ? '#' + keepHash : ''));
    window.location.reload();
}

// The server refuses every data request once a login has expired (access_control.py).
const plainFetch = window.fetch.bind(window);
window.fetch = async (...args) => {
    const res = await plainFetch(...args);
    if (res.status === 401 && res.headers.get('X-Login-Required') && localStorage.getItem('loggedIn') === 'true') {
        returnToLogin();
    }
    return res;
};

function getLocalLANIP() {
    return new Promise((resolve) => {
        try {
            const pc = new RTCPeerConnection({ iceServers: [] });
            pc.createDataChannel('');
            pc.createOffer().then(o => pc.setLocalDescription(o)).catch(() => resolve(null));
            pc.onicecandidate = (e) => {
                if (!e || !e.candidate || !e.candidate.candidate) {
                    pc.close();
                    return;
                }
                const match = /([0-9]{1,3}(\.[0-9]{1,3}){3})/.exec(e.candidate.candidate);
                if (match) {
                    const ip = match[1];
                    if (ip.startsWith('10.') || ip.startsWith('192.168.') || ip.startsWith('172.')) {
                        pc.close();
                        resolve(ip);
                    }
                }
            };
            setTimeout(() => { try { pc.close(); } catch(e){} resolve(null); }, 1500);
        } catch (e) {
            resolve(null);
        }
    });
}
// ==========================================
    // 1. AUTHENTICATION
    // ==========================================
    // List of all tabs in your system
    const ALL_TABS = [
        { id: 'systemResourcesTab', name: 'System Resources' },
        { id: 'tiny-tuya', name: 'Tiny Tuya' },
        { id: 'fan-settings', name: 'Fan Settings' },
        { id: 'relay-control-tab', name: 'Manual Relays' },
        { id: 'info-tab', name: 'Power Info' }, // <--- ADD THIS EXACT LINE
        { id: 'james-watt-tab', name: 'James Watt' },
        { id: 'enroll-devices-tab', name: 'Enroll Devices' },
        { id: 'wifi-codes-tab', name: 'Wi-Fi Codes' }, // <--- ADD THIS LINE
        { id: 'hotlines-tab', name: 'Hotlines' }, // <--- ADDED HOTLINES TAB
        { id: 'nas-tab', name: 'NAS' },
        { id: 'mikrotik-tab', name: 'MikroTik' },
        { id: 'backup-tab', name: 'Backups' },
        { id: 'unraid-tab', name: 'Unraid Scripts' },
        { id: 'speedtest-tab', name: 'Speed Test' },
        { id: 'member-panel-tab', name: 'Member Panel' },
        { id: 'tts-tab', name: 'Text to Speech' },
        { id: 'solar-tab', name: 'GoodWe Solar' },
        { id: 'cctv-tab', name: 'CCTV Console' },
        
    ];

    let currentAppSettings = {};
            const ADMIN_ONLY_TABS = [
    'tiny-tuya', 'fan-settings', 'relay-control-tab', 'nas-tab', 
    'mikrotik-tab', 'backup-tab', 'unraid-tab', 'file-manager-tab', 
    'enroll-devices-tab', 'settings-tab', 'systemResourcesTab'
];

    // Replace your old logout() function block with this:
async function logout() {
    if (!confirm("Are you sure you want to log out?")) return;

    // 1. Wipe local client state
    localStorage.removeItem('loggedIn');
    localStorage.removeItem('userRole');
    localStorage.removeItem('cachedDefaultTag');
    sessionStorage.clear();

    try {
        // 2. Wait for backend to explicitly clear the session cookie
        await fetch('/logout', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
    } catch (err) {
        console.error("Logout request failed:", err);
    } finally {
        // Stop Google from silently re-selecting this account on the login page.
        try { if (window.google && google.accounts && google.accounts.id) google.accounts.id.disableAutoSelect(); } catch (e) {}
        // 3. Redirect only after Flask completes the logout
        window.location.replace('/');
    }
}




    function populateSettingsMenu(settings) {
        const adminSelect = document.getElementById('cfg-admin-default');
        const memberSelect = document.getElementById('cfg-member-default');
        const checkboxes = document.getElementById('cfg-member-tabs');
        
        adminSelect.innerHTML = '';
        memberSelect.innerHTML = '';
        checkboxes.innerHTML = '';

        ALL_TABS.forEach(tab => {
            adminSelect.innerHTML += `<option value="${tab.id}" ${settings.admin_default_tab === tab.id ? 'selected' : ''}>${tab.name}</option>`;
            memberSelect.innerHTML += `<option value="${tab.id}" ${settings.member_default_tab === tab.id ? 'selected' : ''}>${tab.name}</option>`;
            
            const isChecked = settings.member_tabs.includes(tab.id) ? 'checked' : '';
            checkboxes.innerHTML += `
                <label class="flex items-center gap-2 cursor-pointer bg-gray-800 p-2 rounded border border-gray-600 hover:border-teal-500">
                    <input type="checkbox" value="${tab.id}" class="cfg-member-tab-cb w-4 h-4 accent-teal-500" ${isChecked}>
                    <span class="text-sm text-gray-300">${tab.name}</span>
                </label>
            `;
        });

        

        // Auto-load the Tuya checkbox list
        populateTuyaSelector(); 
    }
    

    function saveAppSettings() {
    // 1. Collect all checked element value strings explicitly into a new array
    const selectedTabs = Array.from(document.querySelectorAll('.cfg-member-tab-cb:checked'))
                              .map(cb => cb.value.trim());     
                              
    // 2. Gather selected Tuya Devices & Nicknames
    const tuyaRows = document.querySelectorAll('.tuya-select-row');
    const memberDevices = [];
    
    tuyaRows.forEach(row => {
        const cb = row.querySelector('.tuya-cb');
        if (cb && cb.checked) {
            const nickname = row.querySelector('.tuya-nickname').value.trim() || 'Unnamed Switch';
            memberDevices.push({
                id: row.dataset.id,
                dp: parseInt(row.dataset.dp),
                ip: row.dataset.ip,
                name: nickname
            });
        }
    });

    // 3. Update the Master Settings Object with absolute configuration metrics
    currentAppSettings.admin_default_tab = document.getElementById('cfg-admin-default').value;
    currentAppSettings.member_default_tab = document.getElementById('cfg-member-default').value;
    currentAppSettings.member_tabs = selectedTabs;
    currentAppSettings.member_tuya_devices = memberDevices;

    // 4. Send clean payload to Flask API wrapper
    fetch('/api/app_settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(currentAppSettings)
    })
    .then(r => {
        if (!r.ok) throw new Error("HTTP validation exception on backend server layer.");
        return r.json();
    })
    .then(data => {
        if (data.status === 'success') {
            alert('✅ Settings Saved Successfully! Re-syncing configurations...');
            location.reload();
        } else {
            alert('❌ Error saving settings: ' + data.message);
        }
    })
    .catch(err => {
        console.error("Settings processing failure:", err);
        alert('❌ Network Error: Failed to communicate layout shifts to the server.');
    });
}
    

    function showControlPanel() {
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('control-panel').style.display = 'block';
    }


    // ==========================================
    // 2. TABS LOGIC
    // ==========================================
    function showTab(tabId, updateHash = true) {
    if (updateHash && tabId) {
        history.replaceState(null, null, `#${tabId}`);
    }
        // Hide all tabs
        document.querySelectorAll('.tab').forEach(tab => tab.classList.add('hidden'));
        
        // Reset all buttons
        document.querySelectorAll('.tab-link').forEach(btn => {
            btn.classList.remove('bg-teal-500', 'text-white', 'active');
            btn.classList.add('bg-gray-700', 'text-gray-300');
        });

        // Show selected tab
        const tab = document.getElementById(tabId);
        if (tab) tab.classList.remove('hidden');

// Activate button
        const btn = Array.from(document.querySelectorAll('.tab-link'))
            .find(b => b.getAttribute('onclick')?.includes(tabId));
        if (btn) {
            btn.classList.add('bg-teal-500', 'text-white', 'active');
            btn.classList.remove('bg-gray-700', 'text-gray-300');
        }

        // Execute lazy tab triggers directly on any navigation (click, swipe, key)
        if (window.tabTriggers && typeof window.tabTriggers[tabId] === 'function') {
            window.tabTriggers[tabId]();
        }
        
        if (tabId === 'cam3d-tab' || tabId === 'printers-tab') {
        initCam3dTab();
    } else {
        teardownCam3dTab();
    }
    }


    // ==========================================
    // 3. SYSTEM RESOURCES & VISIBILITY HELPERS
    // ==========================================
    function isPanelActive() {
        if (document.hidden) return false;
        const cp = document.getElementById('control-panel');
        return Boolean(cp && window.getComputedStyle(cp).display !== 'none');
    }

    function isTabVisible(tabId) {
        if (document.hidden) return false;
        const el = document.getElementById(tabId);
        return Boolean(el && !el.classList.contains('hidden'));
    }

    const _lazyScriptCache = {};
    function loadScriptOnce(src) {
        if (_lazyScriptCache[src]) return _lazyScriptCache[src];
        _lazyScriptCache[src] = new Promise((resolve, reject) => {
            const s = document.createElement('script');
            s.src = src;
            s.onload = () => resolve();
            s.onerror = () => { delete _lazyScriptCache[src]; reject(new Error('Failed to load ' + src)); };
            document.head.appendChild(s);
        });
        return _lazyScriptCache[src];
    }
    function ensureChartJs() { return window.Chart ? Promise.resolve() : loadScriptOnce('/static/js/chart.min.js'); }
    window.ensureChartJs = ensureChartJs;
    function ensureQrCodeJs() { return window.QRCode ? Promise.resolve() : loadScriptOnce('/static/js/qrcode.min.js'); }
    // Pinned version: jsDelivr caches exact versions for a year (the @1 range only 7 days).
    // Keep in sync with the preload in templates/index.html.
    const HLS_CDN_URL = 'https://cdn.jsdelivr.net/npm/hls.js@1.7.5/dist/hls.min.js';
    function ensureHlsJs() {
        return window.Hls
            ? Promise.resolve()
            : loadScriptOnce(HLS_CDN_URL).catch(() => loadScriptOnce('/static/js/hls.min.js'));
    }
    window.ensureHlsJs = ensureHlsJs;

    function refreshSystemResources() {
        if (!isPanelActive() || isTabVisible('cctv-tab')) return;
        fetch('/system_resources')
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    const r = data.data;
                    const cpuStr = r.cpu_usage + '%';
                    const memStr = r.memory_usage + '%';
                    const tempStr = (r.cpu_temp !== null && isFinite(+r.cpu_temp)) ? (+r.cpu_temp).toFixed(1) + '°C' : 'N/A';
                    const swapStr = r.swap_usage + '%';
                    const upStr = r.uptime;

                    const setTxt = (id, val) => { const el = document.getElementById(id); if (el) el.innerText = val; };
                    setTxt('cpuUsage', cpuStr);
                    setTxt('memoryUsage', memStr);
                    setTxt('diskUsage', r.disk_usage + '%');
                    setTxt('cpuTemp', tempStr);
                    setTxt('swapUsage', swapStr);
                    setTxt('bytesSent', formatBytes(r.bytes_sent));
                    setTxt('bytesReceived', formatBytes(r.bytes_recv));
                    setTxt('systemUptime', upStr);

                    setTxt('footerCpu', cpuStr);
                    setTxt('footerMem', memStr);
                    setTxt('footerTemp', tempStr);
                    setTxt('footerSwap', swapStr);
                    setTxt('footerUptime', upStr);
                }
            })
            .catch(() => {});
    }

    if (!window.__opiFooterTimerStarted) {
        window.__opiFooterTimerStarted = true;
        document.addEventListener('DOMContentLoaded', refreshSystemResources);
    }

    function formatBytes(bytes) {
        if (bytes < 1024) return bytes + " B";
        else if (bytes < 1048576) return (bytes / 1024).toFixed(2) + " KB";
        else if (bytes < 1073741824) return (bytes / 1048576).toFixed(2) + " MB";
        else return (bytes / 1073741824).toFixed(2) + " GB";
    }


    // ==========================================
    // 4. FAN SETTINGS
    // ==========================================
    function loadFanSettings() {
        fetch('/get_fan_settings')
            .then(res => res.json())
            .then(data => {
                if (data) populateFanSettings(data);
                localStorage.setItem('fanSettings', JSON.stringify(data));
            })
            .catch(() => {
                const local = JSON.parse(localStorage.getItem('fanSettings'));
                if (local) populateFanSettings(local);
            });
    }

    function setCpuFanLed(isOn) {
        const led = document.getElementById('fan-led');
        if (!led) return;
        led.className = isOn
            ? "w-3 h-3 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e]"
            : "w-3 h-3 rounded-full bg-red-500";
    }

    function populateFanSettings(f) {
        document.getElementById('min-temp').value = f.min_temp;
        document.getElementById('max-temp').value = f.max_temp;
        document.getElementById('fan-on-time').value = f.fan_on_time;
        document.getElementById('fan-off-time').value = f.fan_off_time;
        document.getElementById('fan-status').checked = f.fan_enabled;
        if (typeof f.relay_7_on === 'boolean') {
            setCpuFanLed(f.relay_7_on);
        }
    }

    document.getElementById('fan-control-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const fanSettings = {
        min_temp: parseInt(document.getElementById('min-temp').value, 10),
        max_temp: parseInt(document.getElementById('max-temp').value, 10),
        fan_on_time: parseInt(document.getElementById('fan-on-time').value, 10),
        fan_off_time: parseInt(document.getElementById('fan-off-time').value, 10),
        fan_enabled: document.getElementById('fan-status').checked
    };
    fetch('/save_fan_settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(fanSettings)
    })
    .then(r => r.json())
    .then(res => alert(res.message))
    .catch(err => alert('Error saving fan settings: ' + err));
});

    // CPU Temp polling for Fan Tab
function fetchCpuTemp() {
    if (!isTabVisible('fan-settings')) return;
    fetch('/get_cpu_temp').then(r => r.json()).then(data => {
        if (data.cpu_temp !== undefined) {
            const t = data.cpu_temp.toFixed(1);
            const el1 = document.getElementById('cpuUsage'); 
            const el2 = document.getElementById('cpu-temp-display'); 
            if(el1 && document.getElementById('cpuTemp')) document.getElementById('cpuTemp').textContent = t + '°C';
            if(el2) el2.textContent = t + '°C';
        }
    }).catch(() => {});
    fetch('/get_fan_settings').then(r => r.json()).then(cfg => {
        if (cfg && typeof cfg.relay_7_on === 'boolean') {
            setCpuFanLed(cfg.relay_7_on);
        }
    }).catch(() => {});

    // Inverter Fan State & Live Temp Polling
    fetch('/api/inv_fan_state').then(r => r.json()).then(data => {
        const tempEl = document.getElementById('inv-fan-live-temp');
        const ledEl = document.getElementById('inv-fan-plug-led');
        if (tempEl && data.inv_temp !== undefined) tempEl.innerText = data.inv_temp + ' °C';
        if (ledEl) {
            ledEl.className = data.is_on
                ? "w-3 h-3 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e] animate-pulse"
                : "w-3 h-3 rounded-full bg-red-600 shadow-none";
        }
    }).catch(() => {});
}

// One shared /load_devices request (~57 KB). Five features read the Tuya device
// list at startup; without this the page fetched it up to 6 times in a few seconds.
// Each caller gets its own copy, so in-place edits can't leak between features.
let _tuyaDevicesCache = null;
function getTuyaDevices(force) {
    if (localStorage.getItem('userRole') !== 'admin') return Promise.resolve([]); // admin-only list
    const now = Date.now();
    if (force || !_tuyaDevicesCache || now - _tuyaDevicesCache.t > 30000) {
        const p = fetch('/load_devices').then(r => {
            if (!r.ok) throw new Error('load_devices HTTP ' + r.status);
            return r.json();
        });
        _tuyaDevicesCache = { t: now, p };
        p.catch(() => { if (_tuyaDevicesCache && _tuyaDevicesCache.p === p) _tuyaDevicesCache = null; });
    }
    return _tuyaDevicesCache.p.then(d => (typeof structuredClone === 'function' ? structuredClone(d) : JSON.parse(JSON.stringify(d))));
}

function loadInvFanSettings() {
    // 1. Populate Tuya dropdown list first
    getTuyaDevices().then(devices => {
        const select = document.getElementById('inv-fan-device-select');
        if (!select) return;
        select.innerHTML = '<option value="">-- Choose Tuya Switch --</option>';

        devices.filter(d => d.ip && d.ip.trim() !== '').forEach(d => {
            Object.entries(d.mapping).forEach(([dp, info]) => {
                if (info.type === 'Boolean') {
                    select.innerHTML += `<option value="${d.id}_${dp}">${d.name} (Switch ${dp})</option>`;
                }
            });
        });

        // 2. Fetch stored persistent settings and bind
        return fetch('/get_inv_fan_settings');
    })
    .then(r => r ? r.json() : null)
    .then(cfg => {
        if (!cfg) return;
        document.getElementById('inv-min-temp').value = cfg.min_temp || 40;
        document.getElementById('inv-max-temp').value = cfg.max_temp || 50;
        document.getElementById('inv-fan-on-time').value = cfg.fan_on_time || 10;
        document.getElementById('inv-fan-off-time').value = cfg.fan_off_time || 5;
        document.getElementById('inv-fan-status').checked = cfg.fan_enabled !== false;
        
        if (cfg.device_id && cfg.dp) {
            const val = `${cfg.device_id}_${cfg.dp}`;
            const select = document.getElementById('inv-fan-device-select');
            if (select) select.value = val;
        }
    })
    .catch(err => console.error("Error loading inverter fan settings:", err));
}

document.getElementById('inv-fan-control-form')?.addEventListener('submit', function(e) {
    e.preventDefault();
    const selVal = document.getElementById('inv-fan-device-select').value;
    if (!selVal) return alert("Please select a Tuya Switch to control the fan.");

    const [devId, dpNum] = selVal.split('_');
    const payload = {
        device_id: devId,
        dp: parseInt(dpNum, 10),
        min_temp: parseInt(document.getElementById('inv-min-temp').value, 10),
        max_temp: parseInt(document.getElementById('inv-max-temp').value, 10),
        fan_on_time: parseInt(document.getElementById('inv-fan-on-time').value, 10),
        fan_off_time: parseInt(document.getElementById('inv-fan-off-time').value, 10),
        fan_enabled: document.getElementById('inv-fan-status').checked
    };

    fetch('/save_inv_fan_settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(res => alert(res.message || "Settings saved"))
    .catch(err => alert('Error saving inverter fan settings: ' + err));
});


    // ==========================================
    // 5. TUYA DEVICES
    // ==========================================
    function runWizard() {
    if (!confirm("Run TinyTuya wizard?")) return;
    const loader = document.getElementById('device-loading');
    loader.classList.remove('hidden');
    loader.innerText = 'Running wizard...';
    fetch('/run_wizard', { method: 'POST' })
        .then(r => r.json())
        .then(response => {
            alert(response.message || "Wizard complete");
            loadDevices(true);
        })
        .finally(() => loader.classList.add('hidden'));
}

function loadDevices(force) {
    const loader = document.getElementById('device-loading');
    loader.classList.remove('hidden');
    loader.innerText = 'Loading devices...';
    
    getTuyaDevices(force)
        .then(devices => {
            const container = document.getElementById('tuya-devices-container');
            container.innerHTML = '';
            if (devices.length === 0) {
                container.innerHTML = '<p class="text-gray-300">No devices found.</p>';
                return;
            }
            devices.filter(d => d.ip && d.ip.trim() !== '').forEach(d => {
                const card = document.createElement('fieldset');
                card.className = "border border-gray-600 rounded-xl p-4";
                card.innerHTML = `
                    <legend class="text-lg font-semibold text-teal-300">${d.name}</legend>
                    <p class="text-sm text-gray-400 mb-2 text-center pb-1">IP: ${d.ip}</p>
                `;
                Object.entries(d.mapping).filter(([dp, info]) => info.type === 'Boolean').forEach(([dp, info]) => {
                    const label = info.code.replace('switch_', '');
                    card.innerHTML += `
                        <div class="flex flex-col items-center gap-1 mb-4">
                            <span class="text-sm mb-1">Switch ${label}</span>
                            <div class="flex gap-3 justify-center">
                                <button onclick="sendTuyaCommand('${d.id}', ${dp}, true)" class="bg-green-500 hover:bg-green-600 text-white text-sm px-4 py-1 rounded">ON</button>
                                <button onclick="sendTuyaCommand('${d.id}', ${dp}, false)" class="bg-red-500 hover:bg-red-600 text-white text-sm px-4 py-1 rounded">OFF</button>
                            </div>
                        </div>`;
                });
                container.appendChild(card);
            });
        })
        .finally(() => loader.classList.add('hidden'));
}

    function sendTuyaCommand(deviceId, dp, state) {
    fetch('/send_tuya_command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_id: deviceId, dps: { [dp]: state } })
    })
    .catch(err => alert('Error: ' + err));
}

    // ==========================================
    // 6. RESTART
    // ==========================================
    
    // The dialog choice is the confirmation, so the two functions below act at once.
    function openRestartDialog() {
        document.getElementById('restart-dialog').showModal();
    }

    function confirmRestart(target) {
        document.getElementById('restart-dialog').close();
        if (target === 'opi') restartOrangePi();
        else if (target === 'flask') restartFlaskServer();
    }

    function restartOrangePi() {
        fetch('/restart', { method: 'POST' }).then(res => res.json())
        .then(data => alert(data.message)).catch(err => alert("Error: " + err));
    }

    function restartFlaskServer() {
        fetch('/restart_flask', { method: 'POST' })
        .then(r => r.json())
        .then(data => {
            if(data.status === 'success') {
                document.body.innerHTML = '<div class="flex h-screen items-center justify-center bg-gray-900 text-teal-400 text-2xl animate-pulse font-bold">Restarting Server...</div>';
                setTimeout(() => location.reload(), 3000);
            } else {
                alert("Error: " + data.message);
            }
        })
        .catch(err => {
            document.body.innerHTML = '<div class="flex h-screen items-center justify-center bg-gray-900 text-teal-400 text-2xl animate-pulse font-bold">Restarting Server...</div>';
            setTimeout(() => location.reload(), 3000);
        });
    }


    // ==========================================
    // 7. RELAY CONTROL
    // ==========================================
    function toggleRelay(relay, state) {
    const formData = new URLSearchParams();
    formData.append('relay', relay);
    formData.append('state', state);

    fetch('/toggle_relay', {
        method: 'POST',
        body: formData
    })
    .then(() => updateRelayIndicators())
    .catch(err => alert(`Error: ${err}`));
}

    function updateRelayIndicators() {
        if (!isTabVisible('relay-control-tab') && !isTabVisible('fan-settings')) return;
        const syncEl = document.getElementById('relay-sync-status');
        fetch('/relay_status').then(r => {
            if (!r.ok) throw new Error('Relay status HTTP ' + r.status);
            return r.json();
        }).then(data => {
            const relays = (data && data.relays) ? data.relays : (data && typeof data === 'object' ? data : null);
            if (!relays) return;
            for (const [relay, state] of Object.entries(relays)) {
                const m = relay.match(/\d+/);
                if (!m) continue;
                const id = parseInt(m[0], 10);
                const isOn = state === 'ON';
                const el = document.getElementById(`relay-status-${id}`);
                if (el) {
                    el.className = `w-3 h-3 rounded-full mx-auto mb-2 ${isOn ? 'bg-green-500' : 'bg-red-500'}`;
                }
                const txt = document.getElementById(`relay-state-text-${id}`);
                if (txt) {
                    txt.textContent = isOn ? 'ON' : 'OFF';
                    txt.classList.toggle('is-on', isOn);
                }
                const row = document.getElementById(`relay-row-${id}`);
                if (row) {
                    const onBtn = row.querySelector('[data-relay-btn="on"]');
                    const offBtn = row.querySelector('[data-relay-btn="off"]');
                    if (onBtn) { onBtn.classList.toggle('is-active', isOn); onBtn.setAttribute('aria-pressed', String(isOn)); }
                    if (offBtn) { offBtn.classList.toggle('is-active', !isOn); offBtn.setAttribute('aria-pressed', String(!isOn)); }
                }
                if (id === 7) { // Fan LED sync (Relay 7)
                    const fanLed = document.getElementById('fan-led');
                    if (fanLed) fanLed.className = `w-3 h-3 rounded-full ${isOn ? 'bg-green-500 shadow-[0_0_10px_#22c55e]' : 'bg-red-500'}`;
                }
            }
            if (syncEl) {
                syncEl.textContent = 'Live';
                syncEl.className = 'status-pill text-green-400';
            }
        }).catch(() => {
            if (syncEl) {
                syncEl.textContent = 'Relay status unavailable';
                syncEl.className = 'status-pill text-red-400';
            }
        });
    }


    // ==========================================
    // 8. NAS CONTROL & HEALTH
    // ==========================================
    function sendNasCommand(action) {
        alert(`Sending command: ${action.toUpperCase()}...`);
        fetch('/nas/control', { 
            method: 'POST', 
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ action: action })
        })
        .then(r => r.json())
        .then(data => {
            if(data.status === 'success') {
                console.log(data.message);
                
                // --- NEW: Turn off Work Mode on Shutdown/Reboot ---
                if (['shutdown', 'soft_shutdown', 'reboot'].includes(action)) {
                    const toggle = document.getElementById('work-mode-toggle');
                    if (toggle && toggle.checked) {
                        toggle.checked = false;
                        toggleWorkMode(); // This updates the UI shadow and saves the state to cache
                    }
                }
                // --------------------------------------------------

            } else {
                alert("❌ Error: " + data.message);
            }
        })
        .catch(err => alert("Network Error"));
    }

    function confirmNasAction(action, label) {
        if(confirm(`⚠️ WARNING ⚠️\n\nAre you sure you want to ${label} the NAS?\n\nThis will stop all services.`)) {
            sendNasCommand(action);
        }
    }

    function updateNasStatus() {
        if (!isTabVisible('nas-tab')) return;
        fetch('/nas_status').then(r => r.json()).then(data => {
            // Admin Panel Elements
            const ind = document.getElementById('nasStatusIndicator');
            const txt = document.getElementById('nasStatusText');
            
            // Member Panel Elements
            const memInd = document.getElementById('memNasStatusIndicator');
            const memTxt = document.getElementById('memNasStatusText');
            
            const isOnline = data.status === 'online';
            
            // Update Admin Tab
            if(ind && txt) {
                ind.className = isOnline ? "w-4 h-4 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e] animate-pulse" : "w-4 h-4 rounded-full bg-red-600 shadow-none";
                txt.innerText = isOnline ? "ONLINE" : "OFFLINE";
                txt.className = isOnline ? "text-xs text-green-400 font-bold font-mono" : "text-xs text-red-500 font-bold font-mono";
            }
            
            // Update Member Tab
            if(memInd && memTxt) {
                memInd.className = isOnline ? "w-3 h-3 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e] animate-pulse" : "w-3 h-3 rounded-full bg-red-600 shadow-none";
                memTxt.innerText = isOnline ? "ONLINE" : "OFFLINE";
                memTxt.className = isOnline ? "text-xs text-green-400 font-bold font-mono" : "text-xs text-red-500 font-bold font-mono";
            }

            // Handle Member WoL Button
            const memWolBtn = document.getElementById('mem-btn-wol');
            if(memWolBtn) {
                if(isOnline) {
                    // Disable button and grey it out
                    memWolBtn.disabled = true;
                    memWolBtn.className = "w-full bg-gray-800 text-gray-500 font-bold py-4 rounded-lg shadow-inner flex flex-col items-center gap-1 border border-gray-700 cursor-not-allowed transition-all";
                    memWolBtn.innerHTML = '<span class="text-3xl mb-1 opacity-50">✅</span><span class="tracking-wide">NAS IS ONLINE</span>';
                } else {
                    // Enable button and make it green
                    memWolBtn.disabled = false;
                    memWolBtn.className = "w-full bg-green-600 hover:bg-green-500 text-white font-bold py-4 rounded-lg shadow-lg flex flex-col items-center gap-1 transition-all active:scale-95 border border-green-500";
                    memWolBtn.innerHTML = '<span class="text-3xl mb-1">⚡</span><span class="tracking-wide">POWER ON NAS (WoL)</span>';
                }
            }
        })
        .catch(() => {});
    }

    function toggleSafetyMode() {
        const isUnlocked = document.getElementById('safety-toggle').checked;
        const dangerBtns = document.querySelectorAll('.btn-danger'); 
        
        dangerBtns.forEach(btn => {
            if(isUnlocked) {
                btn.disabled = false;
                btn.classList.remove('opacity-50', 'cursor-not-allowed', 'bg-gray-700');
                btn.classList.add('hover:bg-red-600', 'hover:border-red-500', 'bg-red-700');
            } else {
                btn.disabled = true;
                btn.classList.add('opacity-50', 'cursor-not-allowed', 'bg-gray-700');
                btn.classList.remove('hover:bg-red-600', 'hover:border-red-500', 'bg-red-700');
            }
        });
    }

    function updateServiceHealth() {
        if (!isTabVisible('nas-tab')) return;
        const container = document.getElementById('service-health-grid');
        if(!container) return;

        const serviceUrls = {
            "Unraid GUI":  "https://nas.rmdonesa.com",
            "Nginx Proxy": "https://dns.rmdonesa.com",
            "Jellyfin":    "https://media.rmdonesa.com",
            "Immich":      "https://photos.rmdonesa.com"
        };

        fetch('/nas/health')
        .then(r => r.json())
        .then(res => {
            if(res.status === 'success') {
                serviceUrls["SMB Shares"] = res.smb_url;
                container.innerHTML = ''; 
                for (const [name, status] of Object.entries(res.data)) {
                    const colorClass = status === 'online' 
                        ? 'bg-green-900/50 border-green-500 text-green-400 hover:bg-green-800/80' 
                        : 'bg-red-900/50 border-red-500 text-red-400 hover:bg-red-800/80';
                    const icon = status === 'online' ? '✅' : '❌';
                    
                    const a = document.createElement('a');
                    const url = serviceUrls[name] || '#';
                    
                    a.href = url;
                    if(url !== '#' && !url.startsWith('smb')) a.target = "_blank"; 
                    
                    a.className = `flex items-center justify-between p-2 rounded border ${colorClass} text-xs font-mono font-bold shadow-sm transition-colors duration-200 cursor-pointer no-underline block`;
                    a.innerHTML = `<span>${name}</span><span>${icon}</span>`;
                    
                    if (status !== 'online') {
                        a.onclick = (e) => {
                            e.preventDefault();
                            alert(`⚠️ ${name} is currently offline and cannot be opened.`);
                        };
                    }
                    container.appendChild(a);


                 
                    // (Put this right below where you construct the 'a' tags for the Admin panel)
                    const memInd = document.getElementById(`mem-ind-${name}`);
                    if (memInd) {
                        memInd.className = `w-4 h-4 rounded-full ${status === 'online' ? 'bg-green-500 shadow-[0_0_10px_#22c55e]' : 'bg-red-600'}`;
                    }

                }
            }
        })
        .catch(() => {});
    }
    
    function toggleWorkMode() {
        const toggle = document.getElementById('work-mode-toggle');
        const container = document.getElementById('work-mode-container');
        const isWorkMode = toggle.checked;
        
        if(isWorkMode) {
            container.classList.add('shadow-[0_0_20px_rgba(20,184,166,0.4)]');
        } else {
            container.classList.remove('shadow-[0_0_20px_rgba(20,184,166,0.4)]');
        }

        fetch('/nas/work_mode', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ state: isWorkMode })
        })
        .then(r => r.json())
        .then(data => {
            if(data.status === 'success') {
                console.log(data.message);
            } else {
                alert("❌ Error: " + data.message);
                toggle.checked = !isWorkMode;
            }
        })
        .catch(err => {
            alert("Network Error: Could not change NAS mode");
            toggle.checked = !isWorkMode;
        });
    }
    
    function fetchWorkModeStatus() {
        fetch('/nas/work_mode/status')
        .then(r => r.json())
        .then(data => {
            if(data.status === 'success') {
                const toggle = document.getElementById('work-mode-toggle');
                const container = document.getElementById('work-mode-container');
                
                toggle.checked = data.state;
                if(data.state) {
                    container.classList.add('shadow-[0_0_20px_rgba(20,184,166,0.4)]');
                } else {
                    container.classList.remove('shadow-[0_0_20px_rgba(20,184,166,0.4)]');
                }
            }
        })
        .catch(err => console.log("Could not fetch work mode state"));
    }


    // ==========================================
    // 9. MIKROTIK SCRIPTS & BACKUPS
    // ==========================================
    let mtInterval = null;
    let selectedFile = "";
    let countdownInterval;

	let currentMtTarget = 'home';

    function toggleMikrotikRouter(isRedtop) {
        currentMtTarget = isRedtop ? 'redtop' : 'home';

        const labelHome = document.getElementById('label-mt-home');
        const labelRedtop = document.getElementById('label-mt-redtop');

        if (isRedtop) {
            labelHome.className = "text-xs font-mono font-bold text-gray-500 tracking-wider transition-colors";
            labelRedtop.className = "text-xs font-mono font-bold text-purple-400 tracking-wider transition-colors";
        } else {
            labelHome.className = "text-xs font-mono font-bold text-teal-400 tracking-wider transition-colors";
            labelRedtop.className = "text-xs font-mono font-bold text-gray-500 tracking-wider transition-colors";
        }

        // Show immediate loading indicator with router tag
        document.getElementById("mt-info").innerText = `[${currentMtTarget.toUpperCase()}] Polling router telemetry...`;

        loadMikroTikScripts();
        updateMTInfo();
    }

    function updateMTInfo() {
        fetch(`/mikrotik_info?target=${currentMtTarget}`).then(r => r.json()).then(data => {
            if (data.status !== "error") {
                document.getElementById("mt-info").innerText = `[${currentMtTarget.toUpperCase()}] Uptime: ${data.uptime} | CPU: ${data.cpu_load}% | RAM: ${data.free_memory} | Users: ${data.users}`;
            } else {
                document.getElementById("mt-info").innerText = `[${currentMtTarget.toUpperCase()}] Offline or Unreachable (10.0.${currentMtTarget === 'home' ? '100' : '0'}.1)`;
            }
        }).catch(() => {
            document.getElementById("mt-info").innerText = `[${currentMtTarget.toUpperCase()}] Network unreachable`;
        });
    }

    function loadMikroTikScripts() {
        const pContainer = document.getElementById("priority-scripts");
        const oContainer = document.getElementById("other-scripts");
        
        pContainer.innerHTML = '<span class="text-gray-400 animate-pulse text-xs">Loading...</span>';
        oContainer.innerHTML = '<span class="text-gray-400 animate-pulse text-xs">Loading...</span>';

        fetch(`/mikrotik_scripts?target=${currentMtTarget}`).then(r => r.json()).then(data => {
            pContainer.innerHTML = "";
            oContainer.innerHTML = "";

            if (data.status === "success") {
                // Priority Scripts
                if (data.priority_scripts && data.priority_scripts.length > 0) {
                    data.priority_scripts.forEach(s => {
                        let btn = document.createElement("button");
                        btn.innerText = s.name;
                        btn.className = "bg-teal-600 hover:bg-teal-500 text-white font-bold px-4 py-2.5 rounded-xl shadow-md transition-all active:scale-95 text-xs border border-teal-400/30";
                        btn.onclick = function() { runMikroTikScript(s.name, this); };
                        pContainer.appendChild(btn);
                    });
                } else {
                    pContainer.innerHTML = '<span class="text-gray-600 text-xs italic">No priority scripts set (use comment: Script_1, Script_2, etc.)</span>';
                }

                // Other Scripts
                if (data.other_scripts && data.other_scripts.length > 0) {
                    data.other_scripts.forEach(s => {
                        let btn = document.createElement("button");
                        btn.innerText = s.name;
                        btn.className = "bg-gray-800 hover:bg-gray-700 text-gray-200 hover:text-white font-medium px-3.5 py-2 rounded-xl shadow transition-all active:scale-95 text-xs border border-gray-700";
                        btn.onclick = function() { runMikroTikScript(s.name, this); };
                        oContainer.appendChild(btn);
                    });
                } else {
                    oContainer.innerHTML = '<span class="text-gray-600 text-xs italic">No other scripts found.</span>';
                }
            } else {
                pContainer.innerText = "Error: " + data.message;
                oContainer.innerText = "Error: " + data.message;
            }
        }).catch(() => {
            pContainer.innerText = "Connection failed.";
            oContainer.innerText = "Connection failed.";
        });
    }

    function runMikroTikScript(name, btnElement) {
        const originalText = btnElement.innerText;
        btnElement.innerText = "Running...";
        btnElement.classList.add('cursor-not-allowed', 'opacity-75');
        btnElement.disabled = true;
        
        fetch("/mikrotik_run_script", {
            method: "POST", 
            headers: {"Content-Type": "application/json"}, 
            body: JSON.stringify({ name: name, target: currentMtTarget })
        }).then(r => r.json()).then(data => alert(data.status === "success" ? "✅ " + data.message : "❌ " + data.message))
          .finally(() => {
              btnElement.innerText = originalText;
              btnElement.classList.remove('cursor-not-allowed', 'opacity-75');
              btnElement.disabled = false;
          });
    }



    function loadBackups() {
        const container = document.getElementById('backup-list');
        fetch('/mikrotik_backups').then(r => r.json()).then(data => {
            container.innerHTML = '';
            if (data.status === 'success' && data.files && data.files.length > 0) {
                data.files.forEach(f => {
                    const div = document.createElement('div');
                    div.className = 'flex justify-between items-center bg-gray-900 p-3 rounded border border-gray-600 hover:border-gray-500 transition-colors';
                    div.innerHTML = `
                        <div class="flex flex-col"><span class="text-white font-medium text-sm">${f.name}</span><span class="text-xs text-gray-400">${f.date} • ${f.size}</span></div>
                        <div class="flex gap-2">
                            <a href="/download_backup/${f.name}" class="bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold px-3 py-2 rounded flex items-center" title="Download">⬇</a>
                            <button onclick="openUploadModal('${f.name}')" class="bg-orange-600 hover:bg-orange-500 text-white text-xs font-bold px-3 py-2 rounded flex items-center gap-1">⬆ To Router</button>
                        </div>`;
                    container.appendChild(div);
                });
            } else container.innerHTML = '<p class="text-gray-500 italic">No backup files found.</p>';
        });
    }

    function openUploadModal(filename) {
        selectedFile = filename;
        document.getElementById('modal-filename').innerText = filename;
        document.getElementById('safety-modal').classList.remove('hidden');
        
        const btn = document.getElementById('btn-confirm-upload');
        btn.disabled = true;
        btn.className = "bg-gray-600 text-gray-400 font-bold py-3 px-4 rounded cursor-not-allowed transition-all w-full";
        btn.innerHTML = 'Wait <span id="countdown-timer">3</span>s...';
        
        let timeLeft = 3;
        if (countdownInterval) clearInterval(countdownInterval);
        countdownInterval = setInterval(() => {
            timeLeft--;
            document.getElementById('countdown-timer').innerText = timeLeft;
            if (timeLeft <= 0) {
                clearInterval(countdownInterval);
                btn.disabled = false;
                btn.className = "bg-red-600 hover:bg-red-500 text-white font-bold py-3 px-4 rounded shadow-lg transform active:scale-95 transition-all w-full";
                btn.innerHTML = "🚀 CONFIRM UPLOAD";
            }
        }, 1000);
    }

    function closeModal() {
        document.getElementById('safety-modal').classList.add('hidden');
        if (countdownInterval) clearInterval(countdownInterval);
    }

    function executeUpload() {
        const btn = document.getElementById('btn-confirm-upload');
        btn.disabled = true;
        btn.innerHTML = "Uploading...";
        btn.className = "bg-orange-500 text-white font-bold py-3 px-4 rounded w-full animate-pulse";
        fetch('/upload_backup_to_mt', {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ filename: selectedFile })
        }).then(r => r.json()).then(data => {
            closeModal();
            alert(data.status === 'success' ? "✅ " + data.message : "❌ Error: " + data.message);
        });
    }



    // ==========================================
    // 10. BATTERY TIMERS
    // ==========================================
    function saveTime(id) {
        const input = document.getElementById(id === 1 ? 'bat1-time' : 'bat2-time');
        const val = parseInt(input.value);
        if (isNaN(val) || val < 0) return alert("Enter valid seconds");
        fetch(`/battery/${id}/set`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ cutoff_time: val }) })
            .then(r => r.json()).then(() => alert("Saved!"));
    }

    function updateBattery(id) {
        fetch(`/battery/${id}/status`).then(r => r.json()).then(data => {
            const prefix = id === 1 ? 'bat1' : 'bat2';
            const led = document.getElementById(`${prefix}-relay-indicator`);
            if(data.is_active) led.className = "w-4 h-4 rounded-full bg-green-500 border border-green-300 shadow-[0_0_15px_rgba(34,197,94,0.8)] animate-pulse";
            else led.className = "w-4 h-4 rounded-full bg-red-600 border border-gray-600 shadow-none";

            const cd = document.getElementById(`${prefix}-countdown`);
            if (data.is_active) {
                const s = data.countdown;
                cd.innerText = new Date(s * 1000).toISOString().substr(11, 8);
                cd.classList.replace('text-gray-500', 'text-teal-300');
            } else {
                cd.innerText = "OFF";
                cd.classList.replace('text-teal-300', 'text-gray-500');
            }
            // Sync input if empty
            const inp = document.getElementById(`${prefix}-time`);
            if (inp && inp.value === "" && data.cutoff_time > 0) inp.value = data.cutoff_time;
        });
    }
    
    // Battery Event Listeners attached directly
    ['bat1', 'bat2'].forEach((prefix, index) => {
        const id = index + 1;
        document.getElementById(`${prefix}-start`)?.addEventListener('click', () => fetch(`/battery/${id}/start`, { method: 'POST' }));
        document.getElementById(`${prefix}-stop`)?.addEventListener('click', () => fetch(`/battery/${id}/stop`, { method: 'POST' }));
    });


    // ==========================================
    // 11. BACKUP MONITORING
    // ==========================================
function updateBackupStatus() {
        if (!document.getElementById('backup-container')) return; // legacy tab not rendered (SHOW_LEGACY_CLOUD_SYNC off)
        fetch('/rclone_status')
        .then(r => r.json())
        .then(res => {
            if(res.status === 'success') {
                const container = document.getElementById('backup-container');
                
                // 1. Build the HTML structure ONLY once (so scrolling doesn't reset every second)
                if (container.children.length === 0 || container.children.length !== res.data.length) {
                    container.innerHTML = ''; 
                    res.data.forEach((job, idx) => {
                        const div = document.createElement('div');
                        div.id = `backup-job-${idx}`;
                        div.className = `bg-gray-700 p-4 rounded-lg border transition-all`;
                        
                        // --- INJECT CUSTOM MANUAL SYNC TRIGGERS INTO CARD INITS ---
                        const scriptNames = {
    "Dropbox": { "resync": "Resync_Dropbox", "bisync": "1_Sync_Dropbox" },
    "OneDrive": { "resync": "Resync_Onedrive", "bisync": "1_Sync_Onedrive" },
    "Google Drive": { "resync": "Resync_GDrive", "bisync": "1_Sync_Googledrive" }
};

                        // Use .trim() to ensure absolute key matching against python keys
                        const serviceKey = job.service ? job.service.trim() : "";
                        const currentScripts = scriptNames[serviceKey] || null;
                        let buttonRowHtml = "";

                        if (currentScripts) {
                            buttonRowHtml = `
                                <div class="flex gap-2 mb-3">
                                    <button onclick="triggerManualBackup('${currentScripts.resync}', '${job.service} Resync')" class="flex-1 bg-red-600 hover:bg-red-500 text-white font-bold py-2 rounded-lg text-xs tracking-wider transition-all active:scale-95 shadow-md">
                                        🔄 Manual Resync
                                    </button>
                                    <button onclick="triggerManualBackup('${currentScripts.bisync}', '${job.service} Bisync')" class="flex-1 bg-green-600 hover:bg-green-500 text-white font-bold py-2 rounded-lg text-xs tracking-wider transition-all active:scale-95 shadow-md">
                                        🔁 Manual Bisync
                                    </button>
                                </div>
                            `;
                        }

                        div.innerHTML = `
                            <div class="flex justify-between items-center mb-2">
                                <h3 class="text-xl font-bold text-white">${job.service}</h3>
                                <span id="backup-status-${idx}" class="font-mono font-bold"></span>
                            </div>
                            ${buttonRowHtml}
                            <div class="bg-gray-900 rounded p-3 mb-2 h-80 overflow-y-auto overflow-x-auto flex flex-col-reverse">
                                <pre id="backup-log-${idx}" class="text-xs text-green-400 font-mono leading-tight whitespace-pre-wrap"></pre>
                            </div>
                            <p id="backup-time-${idx}" class="text-xs text-gray-500 text-right"></p>
                        `;
                        container.appendChild(div);
                    });
                }

                // 2. Safely inject the new data into the existing HTML
                res.data.forEach((job, idx) => {
                    const card = document.getElementById(`backup-job-${idx}`);
                    const statusText = document.getElementById(`backup-status-${idx}`);
                    const logText = document.getElementById(`backup-log-${idx}`);
                    const timeText = document.getElementById(`backup-time-${idx}`);

                    if (card && statusText && logText && timeText) {
                        // Update UI Colors safely without clearing inner nodes
                        card.className = `bg-gray-700 p-4 rounded-lg border transition-all ${job.is_running ? 'border-blue-500 shadow-[0_0_10px_rgba(59,130,246,0.5)]' : 'border-gray-600'}`;
                        statusText.className = `font-mono font-bold ${job.status_color}`;
                        statusText.innerText = job.status_text;
                        timeText.innerText = `Updated: ${job.last_update}`;

                        if (logText.innerText !== job.last_message) {
                            logText.innerText = job.last_message;
                        }
                    }
                });
            }
        });
}
    
    // ==========================================
    // 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
    // ==========================================
	function triggerManualBackup(scriptName, label) {
	    if (confirm(`⚠️ MANUAL BACKUP TRIGGER ⚠️\n\nAre you sure you want to execute [${label}] on the Unraid server right now?`)) {
        
	        fetch('/unraid/run_script', {
	            method: 'POST',
	            headers: {'Content-Type': 'application/json'},
	            body: JSON.stringify({ script_name: scriptName })
	        })
	        .then(r => r.json())
	        .then(data => {
	            if (data.status === 'success') {
	                alert(`🚀 Command Sent! ${label} has been deployed to background tasks.`);
	            } else {
	                alert(`❌ Server rejected task invocation:\n${data.message}`);
	            }
	        })
	        .catch(err => alert("❌ Network Timeout: Unable to deliver process command to script engine."));
	    }
	}


    // ==========================================
    // 13. UNRAID SCRIPTS
    // ==========================================
    function _urEl(tag, cls, text) {
        const el = document.createElement(tag);
        if (cls) el.className = cls;
        if (text != null) el.textContent = text;
        return el;
    }

    function _urStatus(state, text) {
        const log = document.getElementById('unraid-status-log');
        if (!log) return;
        log.dataset.state = state;
        const t = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        log.textContent = state === 'idle' ? text : `${text} · ${t}`;
    }

    function _urMessage(container, cls, text, retry) {
        container.replaceChildren();
        const li = _urEl('li', 'ur-msg ' + cls, text);
        if (retry) {
            const btn = _urEl('button', 'btn ur-retry', 'Try again');
            btn.type = 'button';
            btn.onclick = loadUnraidScripts;
            li.appendChild(btn);
        }
        container.appendChild(li);
    }

    function _urHidden(names) {
        const box = document.getElementById('unraid-hidden');
        if (!box) return;
        box.hidden = !names.length;
        if (!names.length) return;
        box.querySelector('summary').textContent = `${names.length} script${names.length > 1 ? 's' : ''} hidden`;
        box.querySelector('.ur-hidden__list').replaceChildren(...names.map(n => _urEl('li', '', n)));
    }

    function loadUnraidScripts() {
        const container = document.getElementById('unraid-scripts-list');
        const refresh = document.getElementById('unraid-refresh');
        if (!container) return;
        container.setAttribute('aria-busy', 'true');
        if (refresh) refresh.disabled = true;
        container.replaceChildren(...[0, 1, 2].map(() => _urEl('li', 'ur-row ur-row--skeleton')));

        fetch('/unraid/scripts')
        .then(r => r.json())
        .then(data => {
            if (data.status !== 'success') {
                _urMessage(container, 'ur-msg--error', `Couldn't reach the NAS: ${data.message || 'unknown error'}`, true);
                return;
            }
            _urHidden(data.hidden || []);
            if (!data.scripts.length) {
                _urMessage(container, '', 'No user scripts on the NAS.');
                return;
            }
            container.replaceChildren(...data.scripts.map(name => {
                const row = _urEl('li', 'ur-row');
                const text = _urEl('div', 'ur-row__text');
                const pretty = name.replace(/[_-]+/g, ' ').trim();
                text.appendChild(_urEl('span', 'ur-row__name', pretty));
                if (pretty !== name) text.appendChild(_urEl('span', 'ur-row__id', name));
                const btn = _urEl('button', 'btn ur-run', 'Run');
                btn.type = 'button';
                btn.setAttribute('aria-label', `Run ${name}`);
                btn.onclick = () => runUnraidScript(name, btn);
                row.append(text, btn);
                return row;
            }));
        })
        .catch(err => {
            _urMessage(container, 'ur-msg--error', `Couldn't load scripts (${err.message || err}).`, true);
        })
        .finally(() => {
            container.removeAttribute('aria-busy');
            if (refresh) refresh.disabled = false;
        });
    }

    function runUnraidScript(name, btn) {
        if (!confirm(`Run "${name}" on the NAS?\n\nIt runs in the background.`)) return;

        if (btn) { btn.disabled = true; btn.textContent = 'Starting…'; }
        _urStatus('busy', `Starting ${name}…`);
        const done = (ok, label) => {
            if (!btn) return;
            btn.textContent = label;
            btn.dataset.state = ok ? 'ok' : 'err';
            setTimeout(() => { btn.disabled = false; btn.textContent = 'Run'; delete btn.dataset.state; }, 4000);
        };

        fetch('/unraid/run_script', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({script_name: name})
        })
        .then(r => r.json())
        .then(data => {
            if (data.status === 'success') {
                _urStatus('ok', data.message || `Started ${name}`);
                done(true, 'Started');
            } else {
                _urStatus('err', data.message || `Couldn't start ${name}`);
                done(false, 'Failed');
            }
        })
        .catch(() => {
            _urStatus('err', `Network error while starting ${name}`);
            done(false, 'Failed');
        });
    }



    // ==========================================
    // 14. HDD SPIN STATUS LOGIC
    // ==========================================
    function updateDiskStatus() {
        if (!isTabVisible('nas-tab')) return;

        fetch('/nas/disk_status')
        .then(r => r.json())
        .then(res => {
            if(res.status === 'success') {
                ['1', '2'].forEach(diskNum => {
                    const state = res.data[diskNum];
                    const indicator = document.getElementById(`disk${diskNum}-indicator`);
                    const textEl = document.getElementById(`disk${diskNum}-status-text`);
                    
                    if(!indicator || !textEl) return;

                    if(textEl.innerText === 'WAKING...' && state !== 'active') return; 

                    if(state === 'active') {
                        indicator.className = "w-4 h-4 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e]";
                        textEl.innerText = "SPINNING (ACTIVE)";
                        textEl.className = "text-xs text-green-400 font-mono uppercase font-bold";
                    } else if (state === 'standby') {
                        indicator.className = "w-4 h-4 rounded-full bg-gray-600";
                        textEl.innerText = "ASLEEP (STANDBY)";
                        textEl.className = "text-xs text-gray-500 font-mono uppercase font-bold";
                    } else {
                        indicator.className = "w-4 h-4 rounded-full bg-red-500";
                        textEl.innerText = "UNKNOWN";
                    }
                });
            }
        }).catch(err => console.log("Disk check error", err));
    }

    function wakeDisk(target) {
        if(target === '1' || target === 'both') setDiskWakingUI('1');
        if(target === '2' || target === 'both') setDiskWakingUI('2');

        fetch('/nas/wake_disk', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ target: target })
        })
        .then(r => r.json())
        .then(data => {
            if(data.status !== 'success') {
                alert("Error waking disk: " + data.message);
                updateDiskStatus(); 
            }
        }).catch(err => {
            alert("Network Error waking disk");
            updateDiskStatus(); 
        });
    }

    function setDiskWakingUI(diskNum) {
        const indicator = document.getElementById(`disk${diskNum}-indicator`);
        const textEl = document.getElementById(`disk${diskNum}-status-text`);
        if(indicator && textEl) {
            indicator.className = "w-4 h-4 rounded-full bg-yellow-400 shadow-[0_0_10px_#facc15] animate-pulse";
            textEl.innerText = "WAKING...";
            textEl.className = "text-xs text-yellow-400 font-mono uppercase font-bold";
        }
    }


    // ==========================================
    // 15. JAMES WATT / BMS
    // ==========================================
    
    let bmsChart;
    let memberBmsChart;

    function getChartConfig(labels, voltages, socs) {
        return {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Voltage (V)',
                        data: voltages,
                        borderColor: '#14b8a6', 
                        backgroundColor: 'rgba(20, 184, 166, 0.1)',
                        yAxisID: 'y',
                        tension: 0.3,
                        fill: true,
                        pointRadius: 0, 
                        pointHitRadius: 10
                    },
                    {
                        label: 'SOC (%)',
                        data: socs,
                        borderColor: '#f97316',
                        borderDash: [5, 5],
                        yAxisID: 'y1',
                        tension: 0.3,
                        pointRadius: 0,
                        pointHitRadius: 10
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                scales: {
                    x: { ticks: { maxTicksLimit: 10 } },
                    y: {
                        type: 'linear', display: true, position: 'left',
                        title: { display: true, text: 'Voltage (V)' },
                        min: 20 
                    },
                    y1: {
                        type: 'linear', display: true, position: 'right',
                        title: { display: true, text: 'SOC (%)' },
                        grid: { drawOnChartArea: false }, 
                        min: 0, max: 100
                    }
                }
            }
        };
    }

   async function loadBMSGraph() {
        if (!isTabVisible('james-watt-tab')) return;
        try {
            await ensureChartJs();
            const response = await fetch('/bms/graph_data');
            const data = await response.json();

            if (!data || !Array.isArray(data) || data.length === 0) return;

            // Filter out any corrupted or malformed rows
            const validData = data.filter(row => row && row.timestamp && !isNaN(parseFloat(row.v)));
            if (validData.length === 0) return;

            const labels = validData.map(row => {
                const parts = (row.timestamp || '').split(' ');
                return parts.length > 1 ? parts[1] : parts[0];
            }); 
            const voltages = validData.map(row => parseFloat(row.v));
            const socs = validData.map(row => parseInt(row.soc) || 0);

            const ctx1 = document.getElementById('bmsChart');
            if (!ctx1) return;

            Chart.defaults.color = '#9ca3af'; 
            Chart.defaults.borderColor = '#374151'; 

            if (bmsChart) {
                bmsChart.data.labels = labels;
                bmsChart.data.datasets[0].data = voltages;
                bmsChart.data.datasets[1].data = socs;
                bmsChart.update();
            } else {
                bmsChart = new Chart(ctx1.getContext('2d'), getChartConfig(labels, voltages, socs));
            }
        } catch (error) {
            console.error("Error loading BMS graph:", error);
        }
    }
    
    function switchJwUi() {
        const mode = document.getElementById('jw-mode-toggle').value;
        document.getElementById('jw-timer-box').classList.toggle('hidden', mode !== 'timer');
        document.getElementById('jw-volt-box').classList.toggle('hidden', mode !== 'realtime');
    }

function saveJwConfig() {
    // 1. Get values and apply safe defaults if inputs are empty
    const mode = document.getElementById('jw-mode-toggle').value;
    const timerVal = parseInt(document.getElementById('jw-time-input').value) || 0;
    const voltVal = parseFloat(document.getElementById('jw-volt-input').value) || 0.0;
    const socVal = parseInt(document.getElementById('jw-soc-input').value) || 0;
    
    // Grab new auto values with validation
    const autoEnabled = document.getElementById('jw-auto-enabled').checked;
    const autoSoc = parseInt(document.getElementById('jw-auto-soc').value) || 0;
    const autoStart = document.getElementById('jw-auto-start').value || "09:00";
    const autoEnd = document.getElementById('jw-auto-end').value || "15:00";

    // 2. Log payload to console for debugging if values are missing
    const payload = { 
        mode: mode, 
        timer_sec: timerVal, 
        target_v: voltVal, 
        target_soc: socVal,
        auto_charge_enabled: autoEnabled,
        auto_charge_soc: autoSoc,
        auto_charge_start: autoStart,
        auto_charge_end: autoEnd
    };

    console.log("Saving JW Settings:", payload);

    // 3. POST to backend
    fetch('/jw/settings', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    })
    .then(r => { clearTimeout(startTimer); return r.json(); })
    .then(data => {
        if (enrollStopPending) return;
        if(data.status === 'success') {
            alert("✅ Settings Saved: Charger logic updated.");
        } else {
            alert("❌ Save failed: " + (data.message || "Unknown error"));
        }
    })
    .catch(err => {
        console.error("Save error:", err);
        alert("❌ Error: Could not reach the server.");
    });
}

    function jwAction(act) {
        fetch('/jw/control', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ action: act })
        });
    }

    function pollJw() {
        const jwTab = document.getElementById('james-watt-tab');
        if (jwTab && jwTab.classList.contains('hidden')) return;
        if (document.hidden) return;

        fetch('/jw/settings').then(r => r.json()).then(data => {
            const cd = document.getElementById('jw-cd-display');
            const memCd = document.getElementById('mem-jw-cd-display');
            let txt = "", cls = "";

            if(data.countdown > 0) {
                txt = "CHARGING: " + new Date(data.countdown * 1000).toISOString().substr(11, 8) + " REMAINING";
                cls = "mt-6 p-3 bg-gray-800 rounded-lg font-mono text-teal-400 text-sm animate-pulse";
            } else if (data.mode === 'realtime') {
                txt = "SMART CUTOFF ACTIVE (Target: " + data.target_v + "V)";
                cls = "mt-6 p-3 bg-gray-800 rounded-lg font-mono text-orange-400 text-sm";
            } else {
                txt = "STATUS: CHARGER OFF";
                cls = "mt-6 p-3 bg-gray-800 rounded-lg font-mono text-gray-500 text-sm";
            }

            if(cd) { cd.innerText = txt; cd.className = cls; }
            if(memCd) { memCd.innerText = txt; memCd.className = cls.replace('mt-6', 'mt-4').replace('text-sm', 'text-xs'); }
        });

        fetch('/bms/history').then(r => r.json()).then(data => {
            if(data && Array.isArray(data) && data.length > 0) {
                const last = data[0]; 
                if (!last || last.v === undefined || last.soc === undefined) return;
                const vNum = parseFloat(last.v);
                const socNum = parseInt(last.soc);
                if (isNaN(vNum) || isNaN(socNum)) return;

                const voltage = vNum.toFixed(2);
                const isLow = vNum < 25.0;
                
                const vDisplay = document.getElementById('jw-v-display');
                const socDisplay = document.getElementById('jw-soc-display');
                if(vDisplay && socDisplay) {
                    vDisplay.innerText = voltage + "V";
                    vDisplay.className = isLow ? "text-7xl font-mono font-bold text-red-500" : "text-7xl font-mono font-bold text-white";
                    socDisplay.innerText = socNum + "% SOC";
                }

                const memVDisplay = document.getElementById('mem-jw-v-display');
                if(memVDisplay) {
                    memVDisplay.innerText = voltage + "V";
                    memVDisplay.className = isLow ? "text-6xl font-mono font-bold text-red-500" : "text-6xl font-mono font-bold text-white";
                    const memSoc = document.getElementById('mem-jw-soc-display');
                    if (memSoc) memSoc.innerText = socNum + "% SOC";
                }
            }
        }).catch(err => console.log("BMS Log Error:", err));
    }


function sendTTS() {
        const textInput = document.getElementById('tts-input');
        const text = textInput.value.trim();
        const btn = document.getElementById('btn-main-tts');

        if (!text) return alert("Please enter some text to speak.");

        // Lock button to prevent spamming
        btn.disabled = true;
        btn.innerHTML = '<span>⏳</span> Sending...';
        btn.classList.add('opacity-50', 'cursor-not-allowed');

        const voiceEl = document.getElementById('tts-voice');
        const voice = voiceEl ? voiceEl.value : undefined;
        const rate = formatRateParam(document.getElementById('tts-rate')?.value);

        fetch('/api/speak', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text, voice: voice, rate: rate })
        })
        .then(r => r.json())
        .then(data => {
            if (data.status !== 'success') alert("Error: " + data.message);
            else textInput.value = ''; // Clear box after talking
        })
        .catch(err => alert("Network Error: Could not send speech"))
        .finally(() => {
            // Restore button
            setTimeout(() => {
                btn.disabled = false;
                btn.innerHTML = '<span id="btn-main-tts-icon">🔊</span> <span id="btn-main-tts-label">Speak on Pi</span>';
                btn.classList.remove('opacity-50', 'cursor-not-allowed');
            }, 1000);
        });
    }
    

function parseRateNum(raw) {
    if (raw === undefined || raw === null || raw === '') return 0;
    const n = parseInt(String(raw).replace('%', ''), 10);
    return Number.isNaN(n) ? 0 : Math.max(-25, Math.min(20, n));
}

function formatRateParam(raw) {
    const n = parseRateNum(raw);
    return (n >= 0 ? '+' : '') + n + '%';
}

function updateRateLabel(displayId, raw) {
    const el = document.getElementById(displayId);
    if (!el) return;
    const n = parseRateNum(raw);
    if (n === 0) el.textContent = 'Normal (0%)';
    else if (n < 0) el.textContent = `${n}% (Slower)`;
    else el.textContent = `+${n}% (Faster)`;
}

function syncRateSliders(val) {
    const n = parseRateNum(val);
    const ttsRate = document.getElementById('tts-rate');
    const alertRate = document.getElementById('alert-rate');
    if (ttsRate && parseInt(ttsRate.value, 10) !== n) ttsRate.value = n;
    if (alertRate && parseInt(alertRate.value, 10) !== n) alertRate.value = n;
    updateRateLabel('tts-rate-display', n);
    updateRateLabel('alert-rate-display', n);
    if (window.currentAlertSettingsCache) {
        window.currentAlertSettingsCache.tts_rate = formatRateParam(n);
    }
    loadAlertCacheStatus();
}

function changeTtsRate(val) {
    syncRateSliders(val);
    fetch('/api/alerts', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ tts_rate: formatRateParam(val) })
    }).catch(() => {});
}

function syncVoiceDropdowns(val) {
    const ttsEl = document.getElementById('tts-voice');
    const alertEl = document.getElementById('alert-voice');
    if (ttsEl && ttsEl.value !== val) ttsEl.value = val;
    if (alertEl && alertEl.value !== val) alertEl.value = val;
    if (window.currentAlertSettingsCache) {
        window.currentAlertSettingsCache.tts_voice = val;
    }
    loadAlertCacheStatus(val);
}

function changeTtsVoice(val) {
    syncVoiceDropdowns(val);
    fetch('/api/alerts', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ tts_voice: val })
    }).catch(() => {});
}

function saveVoiceSetting(selectId) {
    const el = document.getElementById(selectId);
    const val = el ? el.value : 'en-US-AvaMultilingualNeural';
    const rateEl = document.getElementById(selectId === 'alert-voice' ? 'alert-rate' : 'tts-rate');
    const rate = formatRateParam(rateEl ? rateEl.value : 0);
    const btnId = selectId === 'alert-voice' ? 'btn-save-alert-voice' : 'btn-save-tts-voice';
    const btn = document.getElementById(btnId);
    const btnLabel = btn ? btn.textContent : '';
    syncVoiceDropdowns(val);
    syncRateSliders(rate);
    if (btn) {
        btn.disabled = true;
        btn.textContent = '⏳ Saving...';
    }
    fetch('/api/alerts', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ tts_voice: val, tts_rate: rate })
    })
    .then(r => r.json())
    .then(() => {
        if (btn) btn.textContent = '✅ Saved';
        if (window.onSpeakDefaultSaved) onSpeakDefaultSaved();
        setTimeout(() => loadAlertCacheStatus(val, rate), 1500);
    })
    .catch(() => {
        if (btn) btn.textContent = '❌ Error';
    })
    .finally(() => {
        setTimeout(() => {
            if (btn) {
                btn.disabled = false;
                btn.textContent = btnLabel;
            }
        }, 1400);
    });
}

function loadAlertCacheStatus(voiceOverride, rateOverride) {
    const statusEl = document.getElementById('alert-cache-status');
    if (!statusEl) return;
    const alertEl = document.getElementById('alert-voice');
    const rateEl = document.getElementById('alert-rate');
    const voice = voiceOverride || (alertEl && alertEl.value) || '';
    const rate = rateOverride || formatRateParam(rateEl ? rateEl.value : 0);
    const params = new URLSearchParams();
    if (voice) params.set('voice', voice);
    if (rate) params.set('rate', rate);
    fetch('/api/tts/cache?' + params.toString())
        .then(r => r.json())
        .then(d => {
            if (d.status === 'success') {
                statusEl.textContent = `Cached ${d.cached}/${d.total}`;
                statusEl.className = d.cached >= d.total
                    ? 'text-xs font-mono text-emerald-400'
                    : 'text-xs font-mono text-amber-400';
            }
        })
        .catch(() => {});
}

function cacheAlertPhrasesNow() {
    const btn = document.getElementById('btn-cache-alerts');
    const alertEl = document.getElementById('alert-voice');
    const rateEl = document.getElementById('alert-rate');
    const voice = alertEl ? alertEl.value : undefined;
    const rate = formatRateParam(rateEl ? rateEl.value : 0);
    if (btn) {
        btn.disabled = true;
        btn.textContent = '⏳ Caching...';
    }
    fetch('/api/tts/cache', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ voice: voice, rate: rate })
    })
    .then(r => r.json())
    .then(d => {
        if (d.status === 'success') {
            const statusEl = document.getElementById('alert-cache-status');
            if (statusEl) {
                statusEl.textContent = `Cached ${d.cached}/${d.total}`;
                statusEl.className = d.cached >= d.total
                    ? 'text-xs font-mono text-emerald-400'
                    : 'text-xs font-mono text-amber-400';
            }
            if (btn) btn.textContent = `✅ Cached ${d.cached}/${d.total}`;
        } else if (btn) {
            btn.textContent = '❌ Failed';
        }
    })
    .catch(() => {
        if (btn) btn.textContent = '❌ Error';
    })
    .finally(() => {
        setTimeout(() => {
            if (btn) {
                btn.disabled = false;
                btn.textContent = '⚡ Cache Alerts Now';
            }
        }, 2000);
    });
}

function loadSavedTtsPhrases() {
    fetch('/api/tts/phrases')
        .then(r => r.json())
        .then(d => {
            if (d.status === 'success') renderSavedTtsPhrases(d.phrases || []);
        })
        .catch(() => {});
}

function renderSavedTtsPhrases(phrases) {
    const container = document.getElementById('saved-phrases-container');
    if (!container) return;
    container.innerHTML = '';
    // Only admins may add or delete phrases; members just play them.
    const isAdmin = localStorage.getItem('userRole') === 'admin';
    const addBtn = document.getElementById('btn-add-tts-phrase');
    if (addBtn) addBtn.classList.toggle('hidden', !isAdmin);
    if (!phrases.length) {
        const empty = document.createElement('p');
        empty.className = 'text-xs text-gray-500 col-span-full';
        empty.textContent = isAdmin
            ? 'No saved phrases yet. Click "Add Phrase" to cache one for instant playback.'
            : 'No saved phrases yet.';
        container.appendChild(empty);
        return;
    }
    phrases.forEach(p => {
        const row = document.createElement('div');
        row.className = 'flex items-center gap-1.5 bg-gray-800/90 border border-gray-700 rounded-lg p-1.5';

        const playBtn = document.createElement('button');
        playBtn.type = 'button';
        playBtn.className = 'flex-1 text-left px-2.5 py-2 rounded-md hover:bg-gray-700/80 transition-all active:scale-95 min-w-0';
        playBtn.onclick = () => playSavedTtsPhrase(p.id, playBtn);

        const title = document.createElement('div');
        title.className = 'text-xs font-bold text-white truncate';
        title.textContent = '🔊 ' + (p.label || p.text);

        const sub = document.createElement('div');
        sub.className = 'text-[10px] text-gray-400 truncate';
        sub.textContent = p.text;

        playBtn.appendChild(title);
        playBtn.appendChild(sub);

        const delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.title = 'Delete saved phrase';
        delBtn.className = 'px-2.5 py-2 text-xs text-red-400 hover:text-red-300 hover:bg-red-900/30 rounded-md transition-all active:scale-95';
        delBtn.textContent = '🗑️';
        delBtn.onclick = () => deleteSavedTtsPhrase(p.id, p.label || p.text);

        row.appendChild(playBtn);
        if (isAdmin) row.appendChild(delBtn);
        container.appendChild(row);
    });
}

function openAddPhraseModal() {
    const modal = document.getElementById('tts-phrase-modal');
    const ttsVoice = document.getElementById('tts-voice');
    const modalVoice = document.getElementById('tts-phrase-voice');
    const ttsRate = document.getElementById('tts-rate');
    const modalRate = document.getElementById('tts-phrase-rate');
    const labelEl = document.getElementById('tts-phrase-label');
    const textEl = document.getElementById('tts-phrase-text');
    if (labelEl) labelEl.value = '';
    if (textEl) textEl.value = '';
    if (ttsVoice && modalVoice) modalVoice.value = ttsVoice.value;
    if (ttsRate && modalRate) {
        modalRate.value = ttsRate.value;
        updateRateLabel('tts-phrase-rate-display', modalRate.value);
    }
    if (modal) modal.classList.remove('hidden');
    if (textEl) setTimeout(() => textEl.focus(), 50);
}

function closeAddPhraseModal() {
    const modal = document.getElementById('tts-phrase-modal');
    if (modal) modal.classList.add('hidden');
}

function saveNewTtsPhrase() {
    const labelEl = document.getElementById('tts-phrase-label');
    const textEl = document.getElementById('tts-phrase-text');
    const voiceEl = document.getElementById('tts-phrase-voice');
    const rateEl = document.getElementById('tts-phrase-rate');
    const btn = document.getElementById('btn-save-tts-phrase');
    const text = textEl ? textEl.value.trim() : '';
    const label = labelEl ? labelEl.value.trim() : '';
    const voice = voiceEl ? voiceEl.value : undefined;
    const rate = formatRateParam(rateEl ? rateEl.value : 0);
    if (!text) return alert('Please enter a phrase to save.');
    if (btn) {
        btn.disabled = true;
        btn.textContent = '⏳ Caching...';
    }
    fetch('/api/tts/phrases', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ label: label, text: text, voice: voice, rate: rate })
    })
    .then(r => r.json())
    .then(d => {
        if (d.status !== 'success') {
            alert('Error: ' + (d.message || 'Could not save phrase'));
            return;
        }
        closeAddPhraseModal();
        loadSavedTtsPhrases();
    })
    .catch(() => alert('Network error while saving phrase.'))
    .finally(() => {
        if (btn) {
            btn.disabled = false;
            btn.textContent = '💾 Save & Cache';
        }
    });
}

function playSavedTtsPhrase(phraseId, btn) {
    const toggle = document.getElementById('sfx-routing-toggle');
    const target = (toggle && !toggle.checked) ? 'phone' : 'pi';
    if (btn) btn.classList.add('opacity-60');
    if (target === 'pi') {
        fetch('/api/tts/phrases/' + encodeURIComponent(phraseId) + '/play', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ target: 'pi' })
        })
        .catch(() => alert('Failed to play saved phrase.'))
        .finally(() => {
            if (btn) setTimeout(() => btn.classList.remove('opacity-60'), 400);
        });
    } else {
        const audioPlayer = document.getElementById('phone-audio-player');
        if (audioPlayer) {
            audioPlayer.pause();
            audioPlayer.currentTime = 0;
        }
        fetch('/api/tts/phrases/' + encodeURIComponent(phraseId) + '/play', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ target: 'phone' })
        })
        .then(r => {
            if (!r.ok) throw new Error('Audio stream error');
            return r.blob();
        })
        .then(blob => {
            if (!audioPlayer) return;
            const url = URL.createObjectURL(blob);
            audioPlayer.src = url;
            const vol = parseInt(document.getElementById('tts-volume')?.value) || 100;
            audioPlayer.volume = Math.max(0, Math.min(1, vol / 100));
            audioPlayer.play().catch(() => {});
        })
        .catch(() => alert('Failed to play saved phrase on this device.'))
        .finally(() => {
            if (btn) setTimeout(() => btn.classList.remove('opacity-60'), 400);
        });
    }
}

function deleteSavedTtsPhrase(phraseId, label) {
    if (!confirm(`Delete saved phrase "${label}" and its cached audio?`)) return;
    fetch('/api/tts/phrases/' + encodeURIComponent(phraseId), { method: 'DELETE' })
        .then(r => r.json())
        .then(() => loadSavedTtsPhrases())
        .catch(() => alert('Failed to delete saved phrase.'));
}

function adjustTtsTabVolume(val) {
    document.getElementById('tts-vol-display').innerText = val + "%";
    // Quietly update our global storage cache array track
    if(window.currentAlertSettingsCache) {
        window.currentAlertSettingsCache.tts_volume = parseInt(val);
        // Sync setting to backend silently
        fetch('/api/alerts', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(window.currentAlertSettingsCache)
        });
    }
}

window.soundboardFilesCache = [];

function dispatchTtsAnnouncement() {
    const toggle = document.getElementById('sfx-routing-toggle');
    const isPiTarget = toggle ? toggle.checked : true;
    if (isPiTarget) {
        sendTTS();
    } else {
        sendPhoneTTS();
    }
}

function toggleSfxOutputRoute(isPiChecked) {
    const label = document.getElementById('sfx-routing-label');
    const btn = document.getElementById('btn-main-tts');
    const btnIcon = document.getElementById('btn-main-tts-icon');
    const btnLabel = document.getElementById('btn-main-tts-label');

    if (isPiChecked) {
        if (label) {
            label.classList.remove('text-amber-500');
            label.classList.add('text-gray-400');
        }
        if (btn) {
            btn.className = "w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 px-4 rounded-lg shadow-lg transition-all active:scale-95 flex items-center justify-center gap-2";
            if (btnIcon) btnIcon.innerText = "🔊";
            if (btnLabel) btnLabel.innerText = "Speak on Pi";
        }
    } else {
        if (label) {
            label.classList.remove('text-teal-400', 'text-blue-400');
            label.classList.add('text-amber-500');
        }
        if (btn) {
            btn.className = "w-full bg-amber-600 hover:bg-amber-500 text-white font-bold py-3 px-4 rounded-lg shadow-lg transition-all active:scale-95 flex items-center justify-center gap-2";
            if (btnIcon) btnIcon.innerText = "💻";
            if (btnLabel) btnLabel.innerText = "Play on this device";
        }
    }
    renderSoundboardGrid();
}

function loadDynamicSoundboardButtons() {
    const container = document.getElementById('sfx-buttons-container');
    if(!container) return;
    
    container.innerHTML = '<span class="text-xs text-gray-600 italic col-span-full">Scanning directory...</span>';

    fetch('/api/list_sfx')
    .then(r => r.json())
    .then(data => {
        if (data.status === 'success' && data.sounds && data.sounds.length > 0) {
            window.soundboardFilesCache = data.sounds;
            renderSoundboardGrid();
        } else {
            container.innerHTML = '<span class="text-xs text-gray-600 italic col-span-full">No .mp3 files found inside /home/orangepi/sounds/</span>';
        }
    })
    .catch(err => {
        console.error("Soundboard scanner error:", err);
        container.innerHTML = '<span class="text-xs text-red-500 italic col-span-full">Error loading files.</span>';
    });
}

function renderSoundboardGrid() {
    const container = document.getElementById('sfx-buttons-container');
    if(!container || !window.soundboardFilesCache) return;
    
    container.innerHTML = '';
    
    const isPiTarget = document.getElementById('sfx-routing-toggle').checked;
    const targetRoute = isPiTarget ? 'pi' : 'device';

    window.soundboardFilesCache.forEach(name => {
        const displayLabel = name.replace(/[_-]/g, ' ').toUpperCase();
        const btn = document.createElement('button');
        
        if (isPiTarget) {
            btn.className = "bg-gray-800 hover:bg-blue-600 text-blue-400 hover:text-white border border-blue-500/20 font-mono py-2.5 px-3 rounded-lg transition-all active:scale-95 text-xs truncate uppercase font-bold";
            btn.innerText = `📢 ${displayLabel}`;
        } else {
            btn.className = "bg-gray-800 hover:bg-amber-600 text-amber-500 hover:text-white border border-amber-500/20 font-mono py-2.5 px-3 rounded-lg transition-all active:scale-95 text-xs truncate uppercase font-bold";
            btn.innerText = `📱 ${displayLabel}`;
        }
        
        btn.onclick = () => triggerSoundEffect(name, targetRoute);
        container.appendChild(btn);
    });
}

// Integrated automated audio interruption handler inside sendPhoneTTS
function sendPhoneTTS() {
    const textInput = document.getElementById('tts-input');
    const text = textInput.value.trim();
    const btn = document.getElementById('btn-main-tts');
    const audioPlayer = document.getElementById('phone-audio-player');

    if (!text) return alert("Please enter some text to speak.");

    // INTERRUPT: Stop any audio currently playing locally before fetching new TTS
    if (audioPlayer) {
        audioPlayer.pause();
        audioPlayer.currentTime = 0;
    }

    btn.disabled = true;
    btn.innerHTML = '<span>⏳</span> Generating...';
    btn.classList.add('opacity-50', 'cursor-not-allowed');

    const voiceEl = document.getElementById('tts-voice');
    const voice = voiceEl ? voiceEl.value : undefined;
    const rate = formatRateParam(document.getElementById('tts-rate')?.value);

    fetch('/api/phone_speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text, voice: voice, rate: rate })
    })
    .then(response => {
        if (!response.ok) throw new Error("Audio generation process dropped.");
        return response.blob();
    })
    .then(blob => {
        const audioUrl = URL.createObjectURL(blob);
        audioPlayer.src = audioUrl;
        
        const currentVolSetting = parseInt(document.getElementById('tts-volume').value) || 100;
        audioPlayer.volume = currentVolSetting / 100.0;
        
        audioPlayer.load();
        return audioPlayer.play();
    })
    .then(() => {
        textInput.value = ''; 
    })
    .catch(err => {
        console.error(err);
        alert("Error: Unable to play audio.");
    })
    .finally(() => {
        btn.disabled = false;
        btn.innerHTML = '<span id="btn-main-tts-icon">💻</span> <span id="btn-main-tts-label">Play on this device</span>';
        btn.classList.remove('opacity-50', 'cursor-not-allowed');
    });
}

// Intercepts original sendTTS to halt competing server-side playback tasks
const originalSendTTS = sendTTS;
sendTTS = function() {
    // Clear out active audio signals running on backend before pushing new track entries
    fetch('/api/stop_audio', { method: 'POST' })
    .then(() => {
        originalSendTTS();
    });
};

function triggerSoundEffect(sfxName, targetDevice) {
    const audioPlayer = document.getElementById('phone-audio-player');
    
    if (targetDevice === 'device') {
        // INTERRUPT: Clear running browser tracks before playing new file select click
        if (audioPlayer) {
            audioPlayer.pause();
            audioPlayer.currentTime = 0;
        }

        fetch('/api/play_sfx', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ effect: sfxName, target: 'device' })
        })
        .then(res => {
            if (!res.ok) throw new Error("SFX stream rejected.");
            return res.blob();
        })
        .then(blob => {
            const audioUrl = URL.createObjectURL(blob);
            audioPlayer.src = audioUrl;
            
            const currentVolSetting = parseInt(document.getElementById('tts-volume').value) || 100;
            audioPlayer.volume = currentVolSetting / 100.0;
            
            audioPlayer.load();
            audioPlayer.play();
        })
        .catch(err => console.error(err));
    } else {
        // INTERRUPT: Kill current active mpg123 signals on backend before pushing next file trigger call
        fetch('/api/stop_audio', { method: 'POST' })
        .then(() => {
            return fetch('/api/play_sfx', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ effect: sfxName, target: 'pi' })
            });
        })
        .then(res => res.json())
        .catch(err => console.error(err));
    }
}

function stopAllActiveAudio() {
    const audioPlayer = document.getElementById('phone-audio-player');
    if (audioPlayer) {
        audioPlayer.pause();
        audioPlayer.currentTime = 0; 
    }

    fetch('/api/stop_audio', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    })
    .catch(err => console.error(err));
}

    // ==========================================
    // 17. CONSOLIDATED MASTER INIT
    // ==========================================
// ==========================================
// SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
// ==========================================
function _parseHashAndCam() {
    const rawHash = (window.location.hash || '').replace('#', '').trim();
    const parts = rawHash.split('?');
    const searchCam = new URLSearchParams(window.location.search || '').get('cam') || '';
    const hashCam = parts[1] ? (new URLSearchParams(parts[1]).get('cam') || '') : '';
    return { tab: (parts[0] || '').trim(), cam: (searchCam || hashCam).trim() };
}
const _bootRoute = _parseHashAndCam();
let pendingHashTab = _bootRoute.tab || (sessionStorage.getItem('pendingHashTab') || '').trim();
let pendingFocusCam = _bootRoute.cam || (sessionStorage.getItem('pendingFocusCam') || '').trim();
if (pendingHashTab) sessionStorage.removeItem('pendingHashTab');
if (pendingFocusCam) sessionStorage.removeItem('pendingFocusCam');

function getRequestedHashTab(role, allowedMemberTabs) {
    const raw = (pendingHashTab || _parseHashAndCam().tab);
    if (!raw) return '';
    const el = document.getElementById(raw);
    if (!el || !el.classList.contains('tab')) return '';
    if (role !== 'admin') {
        if (ADMIN_ONLY_TABS.includes(raw)) return '';
        if (Array.isArray(allowedMemberTabs) && !allowedMemberTabs.includes(raw)) return '';
    }
    return raw;
}

document.addEventListener("DOMContentLoaded", function() {
    // Global context bindings registered before fast resume so deep-linked tabs (e.g. #cctv-tab) trigger immediately
    window.tabTriggers = {
        'james-watt-tab': () => { pollJw(); setTimeout(loadBMSGraph, 60); },
        'unraid-tab': loadUnraidScripts,
        'backup-tab': updateBackupStatus,
        'mikrotik-tab': () => { loadMikroTikScripts(); updateMTInfo(); loadBackups(); },
        'solar-tab': () => { updateSolarDashboard(); setTimeout(loadSolarGraph, 60); },
        'member-panel-tab': () => { updateDashboardGlance(); loadHotspotProfileStatus(); },
        'wifi-codes-tab': loadDashWifiCodes, 
        'cctv-tab': () => {
            // Start hls.js (Android/Desktop only) but don't wait for it: tiles render and
            // show CONNECTING right away; cctv-player.js attaches each stream once it loads.
            // iPhone Safari uses native HLS and never downloads hls.js.
            if (window.MediaSource && !window.Hls) ensureHlsJs().catch(() => {});
            openCctvConsoleWithTimeout();
        },
        'tts-tab': () => { if (window.loadSpeakDefaults) loadSpeakDefaults(); loadDynamicSoundboardButtons(); loadSavedTtsPhrases(); },
        'enroll-devices-tab': syncEnrollmentStateFromRouter,
        'info-tab': () => { pollPowerData(); setTimeout(loadPowerGraph, 60); },
        'relay-control-tab': updateRelayIndicators,
        'fan-settings': fetchCpuTemp,
        'nas-tab': () => { updateNasStatus(); updateDiskStatus(); updateServiceHealth(); if (window.loadOneDriveBackupCard) loadOneDriveBackupCard(); },
        'alerts-tab': () => { pollEmergencyStatus(); loadAlertCacheStatus(); }
    };

    // 1. FAST LOCAL RESUME: If device was previously verified, immediately display dashboard
    initRelayGrid();
    setupMenuNudgeCancellation();
    setupSwipeTabNavigation();
    const savedLogin = localStorage.getItem('loggedIn') === 'true';
    const savedRole = localStorage.getItem('userRole');

    if (savedLogin && savedRole) {
        document.getElementById('login-form').style.display = 'none';
        const cp = document.getElementById('control-panel');
        cp.classList.remove('hidden');
        cp.style.display = 'block';
        runDashboardInitialization();
    }

    // 2. BACKGROUND VALIDATION: Verify server cookie without kicking user to login on minor network glitches
    fetch('/login', { 
        method: 'POST', 
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ check_session: true })
    })
    .then(res => res.json())
    .then(authData => {
        if (authData.success) {
            localStorage.setItem('loggedIn', 'true');
            localStorage.setItem('userRole', authData.role);
            if (authData.email) localStorage.setItem('userEmail', authData.email.toLowerCase());
            if (!savedLogin) {
                document.getElementById('login-form').style.display = 'none';
                document.getElementById('control-panel').style.display = 'block';
                runDashboardInitialization();
            }
        } else {
            // The server is the source of truth: no valid session means the login
            // screen, even if this device remembered a login (logged out elsewhere,
            // expired, or revoked). Offline/network errors are handled in catch().
            localStorage.removeItem('loggedIn');
            localStorage.removeItem('userRole');
            if (savedLogin) {
                returnToLogin();
                return;
            } // stop polls started by fast resume
            document.getElementById('login-form').style.display = '';
            document.getElementById('control-panel').style.display = 'none';
        }
    })
    .catch(() => {
        // Network timeout / offline: keep user logged in on device
        console.log("Session handshake check skipped: running in offline/cached device mode.");
    });

    // CCTV grid is not rebuilt on resize: CSS reflows it, and a rebuild restarted every stream.
    // showTab() already invokes window.tabTriggers[tabId](), so no duplicate click listeners needed.
});


function initDashboardUI() {
    const role = localStorage.getItem('userRole') || 'member';
    
    // 1. INSTANT LOCAL TAB SELECTION (Zero Flash) — preserve URL hash deep link (e.g. #cctv-tab)
    const cachedDefault = localStorage.getItem('cachedDefaultTab') || (role === 'admin' ? 'systemResourcesTab' : 'member-panel-tab');
    const requestedHashTab = getRequestedHashTab(role);
    const initialTab = requestedHashTab || cachedDefault;
    showTab(initialTab);

    const tuyaGrid = document.getElementById('member-tuya-grid');
    if (tuyaGrid && !tuyaGrid.children.length) {
        tuyaGrid.innerHTML = '<p class="text-gray-400 text-sm col-span-full text-center py-4">Loading devices…</p>';
    }

    fetch('/api/app_settings')
    .then(r => r.json())
    .then(settings => {
        currentAppSettings = settings;
        
        renderMemberTuyaGrid(); 

        if (settings && settings.member_tabs && typeof settings.member_tabs === 'string') {
            try {
                settings.member_tabs = JSON.parse(settings.member_tabs);
            } catch(e) {
                settings.member_tabs = settings.member_tabs.split(',').map(t => t.trim());
            }
        }

        if (!settings || !settings.member_tabs || !Array.isArray(settings.member_tabs) || settings.member_tabs.length === 0) {
            settings = settings || {};
            settings.member_tabs = ["member-panel-tab", "speedtest-tab", "wifi-codes-tab"];
        }
        
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('control-panel').style.display = 'block';

        const allButtons = document.querySelectorAll('.tab-link');
        allButtons.forEach(btn => {
            const onclickAttr = btn.getAttribute('onclick') || '';
            const tabId = onclickAttr.replace('showTab(', '').replace(')', '').replace(/['"]/g, '').trim();

            if (tabId) {
                const isAdminTab = ADMIN_ONLY_TABS.includes(tabId);
                const isMemberAllowed = settings.member_tabs.includes(tabId);

                if (role === 'admin' || isMemberAllowed) {
                    btn.style.display = 'inline-block';
                } else {
                    btn.style.display = 'none';
                }
            }
        });

        const settingsBtn = document.getElementById('btn-tab-settings');
        const restartCard = document.getElementById('restart-card');
        const solarRefreshBtn = document.getElementById('btn-refresh-solar');

        if (role === 'admin') {
            if (settingsBtn) {
                settingsBtn.style.display = 'inline-block';
                settingsBtn.classList.remove('hidden');
            }
            if (restartCard) restartCard.style.display = 'flex';
            if (solarRefreshBtn) solarRefreshBtn.style.display = 'flex';
            if (isTabVisible('cctv-tab')) {
                setTimeout(() => populateSettingsMenu(settings), 6000);
            } else {
                populateSettingsMenu(settings);
            }
        } else {
            if (settingsBtn) settingsBtn.style.display = 'none';
            if (restartCard) restartCard.style.display = 'none';
            if (solarRefreshBtn) solarRefreshBtn.style.display = 'none';
        }

        // 2. Persist target default tab to local memory
        let defaultTab = (role === 'admin') ? settings.admin_default_tab : settings.member_default_tab;
        if (role !== 'admin' && ADMIN_ONLY_TABS.includes(defaultTab)) {
            defaultTab = 'member-panel-tab';
        }
        localStorage.setItem('cachedDefaultTab', defaultTab);

        // Keep requested deep-link hash tab (e.g. #cctv-tab) if permitted; otherwise apply defaultTab
        const allowedHashTab = getRequestedHashTab(role, settings.member_tabs);
        pendingHashTab = '';
        if (allowedHashTab) {
            if (allowedHashTab !== initialTab) showTab(allowedHashTab);
        } else if (defaultTab !== initialTab) {
            showTab(defaultTab);
        }
    })
    .catch(() => {
        const grid = document.getElementById('member-tuya-grid');
        if (grid) {
            grid.innerHTML = '<p class="text-red-400 text-sm col-span-full text-center py-4">Could not reach panel for devices. <button type="button" onclick="initDashboardUI()" class="underline font-bold ml-1">Retry</button></p>';
        }
    });
}

function runDashboardInitialization() {
    if (window.__opiDashboardInitialized) return;
    if (window.tvRedirect && window.tvRedirect.maybeGo()) return; // TV browsers → /tv
    window.__opiDashboardInitialized = true;
    const role = localStorage.getItem('userRole') || 'member';
    
    initDashboardUI();

    // Defer non-visible tab/settings prefetches until browser is idle so first paint
    // and direct #cctv-tab streaming don't compete for the 6-connection browser pool.
    const scheduleIdlePrefetch = () => {
        const runPrefetch = () => {
            if (isTabVisible('cctv-tab')) {
                setTimeout(scheduleIdlePrefetch, 4000);
                return;
            }
            if (role === 'admin') syncEnrollmentStateFromRouter();
            fetch('/jw/settings', { method: 'GET' })
                .then(r => r.json())
                .then(data => {
                    const modeToggle = document.getElementById('jw-mode-toggle');
                    if (modeToggle) {
                        modeToggle.value = data.mode;
                        document.getElementById('jw-time-input').value = data.timer_sec;
                        document.getElementById('jw-volt-input').value = data.target_v;
                        document.getElementById('jw-soc-input').value = data.target_soc || 85;
                        document.getElementById('jw-auto-enabled').checked = data.auto_charge_enabled;
                        document.getElementById('jw-auto-soc').value = data.auto_charge_soc;
                        document.getElementById('jw-auto-start').value = data.auto_charge_start;
                        document.getElementById('jw-auto-end').value = data.auto_charge_end;
                        switchJwUi();
                    }
                })
                .catch(() => console.log("Could not load BMS parameters."));

            if (role === 'admin') {
                loadFanSettings();
                loadInvFanSettings();
                initJwDischargeUI();
                loadDevices();
                loadNasLifepo4Shutdown();
                updateNasStatus();
                updateServiceHealth();
                toggleSafetyMode();
                fetchWorkModeStatus();
                loadNetworkSettings();
                loadAlertSettings();
                loadDitoSettings();
            }
        };
        if (window.requestIdleCallback) {
            requestIdleCallback(runPrefetch, { timeout: 3500 });
        } else {
            setTimeout(runPrefetch, 1500);
        }
    };
    setTimeout(scheduleIdlePrefetch, 1500);

    // --- UNIVERSAL BACKGROUND TELEMETRY ---
    // If the user landed directly on #cctv-tab, defer non-CCTV startup requests so
    // video streams don't compete for the browser/Cloudflare connection pool.
    if (!isTabVisible('cctv-tab')) {
        updateDashboardGlance();                         // Immediate run on startup
        refreshSystemResources();                        // Immediate footer stats for all roles
        loadHotspotProfileStatus();
    }
    setInterval(updateDashboardGlance, 4000);        // 1 single combined request every 4s
    setInterval(refreshSystemResources, 15000);      // Footer CPU/Mem/Temp/Swap/Uptime for all roles
    setInterval(loadHotspotProfileStatus, 15000);
    setInterval(loadSolarGraph, 60000);
    setInterval(pollEmergencyStatus, 3000);

    // --- CONDITIONAL LOOP REFRESH ENGINE ---
    if (role === 'admin') {
        setInterval(fetchCpuTemp, 5000);
        setInterval(updateRelayIndicators, 3000);
        setInterval(updateNasStatus, 5000);
        setInterval(updateDiskStatus, 5000);
        setInterval(pollJw, 2000); 
        setInterval(pollPowerData, 5000); 
        setInterval(loadPowerGraph, 60000); 
       } else {
        // Essential universal telemetry loops for lower privilege roles
        setInterval(loadBMSGraph, 10000); 
        setInterval(updateNasStatus, 5000);      
        setInterval(updateServiceHealth, 10000); 

        fetch('/api/app_settings')
        .then(r => r.json())
        .then(liveSettings => {
            let allowed = liveSettings.member_tabs || [];
            if (typeof allowed === 'string') {
                try { allowed = JSON.parse(allowed); } catch(e) { allowed = allowed.split(','); }
            }

            // (The old conditional updateIspStatus loop is safe to leave blank or remove here since it runs above now)
            if (allowed.includes('wifi-codes-tab')) { 
                setInterval(loadDashWifiCodes, 10000); 
                loadDashWifiCodes(); 
            }
            if (allowed.includes('james-watt-tab') || allowed.includes('member-panel-tab')) { 
                setInterval(pollJw, 4000); 
                pollJw(); 
            }
        })
        .catch(err => console.error("Handshake loop context desync mapping errors:", err));
    }

    // Refresh visible tab immediately when user wakes screen or returns to tab
    if (!window.__opiVisibilityRefreshBound) {
        window.__opiVisibilityRefreshBound = true;
        document.addEventListener('visibilitychange', () => {
            if (!isPanelActive()) return;
            const activeTab = document.querySelector('.tab:not(.hidden)');
            // cctv-player.js already resumes active camera streams on visibilitychange
            if (activeTab && activeTab.id === 'cctv-tab') return;
            refreshSystemResources();
            if (activeTab && window.tabTriggers && typeof window.tabTriggers[activeTab.id] === 'function') {
                window.tabTriggers[activeTab.id]();
            }
        });
    }

    // High frequency operational triggers
    let _backupTickCount = 0;
    setInterval(() => {
        if (document.hidden) return;
        const batTab = document.getElementById('battery-timers-tab');
        if (role === 'admin' && batTab && !batTab.classList.contains('hidden')) { 
            updateBattery(1); updateBattery(2); 
        }
        const backupTab = document.getElementById('backup-tab');
        if (role === 'admin' && backupTab && !backupTab.classList.contains('hidden')) {
            _backupTickCount = (_backupTickCount + 1) % 5;
            if (_backupTickCount === 0) updateBackupStatus();
        }
    }, 1000);
}



// ==========================================
// 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
// ==========================================
let currentShareUrl = "";
let currentShareCode = "";
let hotspotLoginUrl = "";  // sent with the codes: this file is public, so no home addresses here

async function loadDashWifiCodes() {
    if (!isTabVisible('wifi-codes-tab')) return;

    try {
        const res = await fetch('/api/get_daily_wifi_codes?v=' + Date.now());
        const result = await res.json();
        
        if (result.status === 'success' && result.data) {
            const data = result.data;
            hotspotLoginUrl = result.login_url || "";
            const guestEl = document.getElementById('dash-code-guest');
            const helperEl = document.getElementById('dash-code-helper');
            const updatedEl = document.getElementById('dash-codes-updated');

            if (guestEl) guestEl.innerText = data.guest || "No Code";
            if (helperEl) helperEl.innerText = data.helper || "No Code";
            if (updatedEl) updatedEl.innerText = "Updated: " + (data.updated || "Today");
        }
    } catch (err) {
        console.error("Error loading Wi-Fi codes:", err);
    }
}

function copyDashCode(elementId) {
    const code = document.getElementById(elementId).innerText.trim();
    if (code === "Loading..." || code === "No Code" || !code) return;

    currentShareCode = code;
    // Direct public landing URL to send to family/visitors
    currentShareUrl = `https://rmdonesa.com/RMP/code.php?username=${code}`;
    // Local router direct auth string for QR scanning
    const rawRouterUrl = `${hotspotLoginUrl}?username=${code}`;

    // Render fresh high-correction QR
    const qrContainer = document.getElementById('qrcode-container');
    if (qrContainer) {
        qrContainer.innerHTML = '';
        ensureQrCodeJs().then(() => {
            qrContainer.innerHTML = '';
            new QRCode(qrContainer, {
                text: rawRouterUrl,
                width: 180,
                height: 180,
                colorDark: "#000000",
                colorLight: "#ffffff",
                correctLevel: QRCode.CorrectLevel.H
            });
        }).catch(() => {});
        
        const qrLinkEl = document.getElementById('qr-copied-link');
        if (qrLinkEl) qrLinkEl.innerText = currentShareUrl;
        
        // Hide native share button on devices/browsers that don't support it
        const shareBtn = document.getElementById('btn-native-share');
        if (shareBtn) {
            shareBtn.style.display = navigator.share ? 'flex' : 'none';
        }

        document.getElementById('qr-modal').classList.remove('hidden');
    }

    // Automatically copy the public link on initial click
    copyModalLinkOnly();
}

function copyModalLinkOnly() {
    if (!currentShareUrl) return;

    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(currentShareUrl).then(showModalToast).catch(legacyCopyFallback);
    } else {
        legacyCopyFallback();
    }
}

function legacyCopyFallback() {
    const tempInput = document.createElement("input");
    tempInput.value = currentShareUrl;
    document.body.appendChild(tempInput);
    tempInput.select();
    try {
        document.execCommand("copy");
        showModalToast();
    } catch (e) {
        console.error("Copy failed", e);
    }
    document.body.removeChild(tempInput);
}

function triggerWebShare() {
    if (!navigator.share || !currentShareUrl) return;

    navigator.share({
        title: 'Home Wi-Fi Access',
        text: `Here is the Wi-Fi access pass (Code: ${currentShareCode}):`,
        url: currentShareUrl
    }).catch(err => {
        // User canceled share sheet; do nothing
        if (err.name !== 'AbortError') console.error('Share failure:', err);
    });
}

function showModalToast() {
    const toast = document.getElementById('modal-toast-msg');
    const dashToast = document.getElementById('dash-copy-msg');
    
    if (toast) {
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('hidden'), 2500);
    }
    if (dashToast) {
        dashToast.innerText = "✅ Link Copied to Clipboard!";
        dashToast.classList.remove('hidden');
        setTimeout(() => dashToast.classList.add('hidden'), 2500);
    }
}

function closeQrModal(event) {
    if (event) {
        if (event.target.id === 'qr-modal') {
            document.getElementById('qr-modal').classList.add('hidden');
        }
    } else {
        document.getElementById('qr-modal').classList.add('hidden');
    }
}


// ==========================================
// 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
// ==========================================
function saveNetworkConfig() {
    const config = {
        ssid: document.getElementById('jw-ssid').value,
        password: document.getElementById('jw-password').value,
        server_ip: document.getElementById('jw-server-ip').value,
        mac: document.getElementById('jw-mac').value
    };
    
    fetch('/jw/network_settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
    })
    .then(r => r.json())
    .then(data => {
        if (data.status !== 'success') throw new Error(data.message || 'not saved');
        alert("✅ Network Config Saved Permanently");
        loadNetworkSettings();
    })
    .catch(err => alert("Error saving network config: " + err));
}

function loadNetworkSettings() {
    fetch('/jw/network_settings')
    .then(r => r.json())
    .then(data => {
        const ssidEl = document.getElementById('jw-ssid');
        const passEl = document.getElementById('jw-password');
        const ipEl = document.getElementById('jw-server-ip');
        const macEl = document.getElementById('jw-mac');

        if (ssidEl) ssidEl.value = data.ssid || '';
        // The saved password is never sent here. Leaving the box empty keeps it.
        if (passEl) {
            passEl.value = '';
            passEl.placeholder = data.has_password ? 'Saved. Type to change' : 'Not set';
        }
        if (ipEl) ipEl.value = data.server_ip || '';
        if (macEl) macEl.value = data.mac || '';
    })
    .catch(err => console.error("Could not load network settings:", err));
}

// --- MEMBER TUYA LOGIC ---

// --- NEW AUTOMATED MEMBER TUYA LOGIC ---

function populateTuyaSelector() {
    getTuyaDevices()
    .then(devices => {
        const container = document.getElementById('cfg-tuya-selector');
        container.innerHTML = '';
        
        const activeDevices = devices.filter(d => d.ip && d.ip.trim() !== '');
        
        if(activeDevices.length === 0) {
            container.innerHTML = '<p class="text-red-400 text-sm">No active devices found. Run the Tuya Wizard on the TinyTuya tab first.</p>';
            return;
        }

        activeDevices.forEach(d => {
            Object.entries(d.mapping).forEach(([dp, info]) => {
                if (info.type === 'Boolean') {
                    const dpNum = parseInt(dp);
                    
                    const existing = (currentAppSettings.member_tuya_devices || []).find(m => m.id === d.id && m.dp === dpNum);
                    const isChecked = existing ? 'checked' : '';
                    const nickname = existing ? existing.name : '';

                    container.innerHTML += `
                        <div class="flex items-center gap-3 bg-gray-800 p-3 rounded border ${existing ? 'border-teal-500' : 'border-gray-700'} tuya-select-row" 
                             data-id="${d.id}" data-dp="${dpNum}" data-ip="${d.ip}">
                            <input type="checkbox" class="tuya-cb w-5 h-5 accent-teal-500 cursor-pointer" ${isChecked}>
                            <div class="flex-1">
                                <p class="text-[10px] text-gray-400 font-bold uppercase tracking-wider mb-1">${d.name} (Switch ${dpNum})</p>
                                <input type="text" class="tuya-nickname w-full bg-gray-900 border border-gray-600 text-white text-sm p-2 rounded focus:border-teal-500 outline-none" 
                                       placeholder="Nickname (e.g. Living Room AC)" value="${nickname}">
                            </div>
                        </div>
                    `;
                }
            });
        });
    })
    .catch(err => {
        document.getElementById('cfg-tuya-selector').innerHTML = '<p class="text-red-500 text-sm">Error loading devices.json</p>';
    });
}

// ==========================================
// CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
// ==========================================
let cachedTuyaOptionsHtml = '';
window.serverDiscoveredCameras = [];

function addCctvMappingRow(savedCam = '', savedNickname = '', savedTargetKey = '') {
    const tbody = document.getElementById('cctv-mapping-table-body');
    const rowId = 'cctv_row_' + Date.now() + Math.floor(Math.random() * 100);
    
    let camOptionsHtml = '<option value="">-- Choose Camera --</option>';
    const camerasToRender = window.serverDiscoveredCameras.length > 0 ? window.serverDiscoveredCameras : window.discoveredCctvBases;
    
    if (camerasToRender && camerasToRender.length > 0) {
        camerasToRender.forEach(cam => {
            const isSel = (cam === savedCam) ? 'selected' : '';
            camOptionsHtml += `<option value="${cam}" ${isSel}>${cam}</option>`;
        });
    }

    const tr = document.createElement('tr');
    tr.id = rowId;
    tr.className = "cctv-config-row border-b border-gray-800/40";
    tr.innerHTML = `
        <td class="py-2 pr-2">
            <select class="cctv-map-cam w-full bg-gray-800 p-2 rounded text-white text-xs border border-gray-600 outline-none focus:border-teal-500">
                ${camOptionsHtml}
            </select>
        </td>
        <td class="py-2 pr-2">
            <input type="text" class="cctv-map-nick w-full bg-gray-900 border border-gray-600 text-white text-xs p-2 rounded focus:border-teal-500 outline-none" 
                   placeholder="e.g. Front Gate" value="${savedNickname}">
        </td>
        <td class="py-2 pr-2">
            <select class="cctv-map-dev w-full bg-gray-800 p-2 rounded text-white text-xs border border-gray-600 outline-none focus:border-teal-500">
                ${cachedTuyaOptionsHtml}
            </select>
        </td>
        <td class="py-2 text-center">
            <button onclick="document.getElementById('${rowId}').remove()" class="text-red-500 hover:text-red-400 text-lg font-bold px-2 focus:outline-none">&times;</button>
        </td>
    `;
    
    tbody.appendChild(tr);
    
    if (savedTargetKey) {
        const selectDev = tr.querySelector('.cctv-map-dev');
        if (selectDev) selectDev.value = savedTargetKey;
    }
}

function prebuildTuyaDropdownCache(devices, savedMappings, serverCameras) {
    let options = '<option value="">-- Choose Mapped Switch --</option>';
    const activeDevices = devices.filter(d => d.ip && d.ip.trim() !== '');
    
    activeDevices.forEach(d => {
        Object.entries(d.mapping).forEach(([dp, info]) => {
            if (info.type === 'Boolean') {
                const combinedKey = `${d.id}_${dp}`;
                options += `<option value="${combinedKey}">${d.name} (Switch ${dp})</option>`;
            }
        });
    });
    
    cachedTuyaOptionsHtml = options;
    window.serverDiscoveredCameras = serverCameras || [];
    
    document.getElementById('cctv-mapping-table-body').innerHTML = '';
    Object.entries(savedMappings).forEach(([camName, targetInfo]) => {
        const lookupKey = `${targetInfo.device_id}_${targetInfo.dp}`;
        const nickname = targetInfo.nickname || '';
        addCctvMappingRow(camName, nickname, lookupKey);
    });
}

// Intercept save routine to post all settings synchronously
const originalSaveAppSettings = saveAppSettings;
saveAppSettings = function() {
    const configData = {};
    const rows = document.querySelectorAll('.cctv-config-row');
    
    rows.forEach(row => {
        const cam = row.querySelector('.cctv-map-cam').value;
        const nick = row.querySelector('.cctv-map-nick').value.trim();
        const devCombined = row.querySelector('.cctv-map-dev').value;
        
        if (cam) {
            if (devCombined) {
                const [devId, dpNum] = devCombined.split('_');
                configData[cam] = { device_id: devId, dp: parseInt(dpNum), nickname: nick };
            } else if (nick) {
                configData[cam] = { device_id: '', dp: 1, nickname: nick };
            }
        }
    });

    const selectedTabs = Array.from(document.querySelectorAll('.cfg-member-tab-cb:checked')).map(cb => cb.value.trim());
    const tuyaRows = document.querySelectorAll('.tuya-select-row');
    const memberDevices = [];
    
    tuyaRows.forEach(row => {
        const cb = row.querySelector('.tuya-cb');
        if (cb && cb.checked) {
            memberDevices.push({
                id: row.dataset.id,
                dp: parseInt(row.dataset.dp),
                ip: row.dataset.ip,
                name: row.querySelector('.tuya-nickname').value.trim() || 'Unnamed Switch'
            });
        }
    });

    currentAppSettings.admin_default_tab = document.getElementById('cfg-admin-default').value;
    currentAppSettings.member_default_tab = document.getElementById('cfg-member-default').value;
    currentAppSettings.member_tabs = selectedTabs;
    currentAppSettings.member_tuya_devices = memberDevices;

    const ditoPayload = {
        allocation_mb: parseFloat(document.getElementById('cfg-dito-alloc')?.value) || 10240,
        start_date: document.getElementById('cfg-dito-date')?.value || new Date().toISOString().split('T')[0],
        start_hour: parseInt(document.getElementById('cfg-dito-hour')?.value) || 0
    };

    // Run all 3 POSTs concurrently, then alert & reload ONCE when all finish
    Promise.all([
        fetch('/api/cctv_tuya/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(configData)
        }),
        fetch('/api/dito/settings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(ditoPayload)
        }),
        fetch('/api/app_settings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(currentAppSettings)
        })
    ])
    .then(() => {
        alert('✅ Settings Saved Successfully!');
        location.reload();
    })
    .catch(err => {
        console.error("Save error:", err);
        alert('❌ Error saving settings.');
    });
};

function fireCctvOverlayAction(cameraName, actionType) {
    fetch('/api/cctv_tuya/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: cameraName, action: actionType })
    })
    .then(res => res.json())
    .then(data => {
        if(data.status !== 'success') console.log("Overlay macro execution dropped:", data.message);
    });
}

function hydrateCctvOverlayButtons() {
    const maps = window.activeCctvTuyaMaps || {};
    document.querySelectorAll('#dynamic-cctv-grid .cctv-card[data-cam-id]').forEach(card => {
        const baseName = card.dataset.camId;
        const mappedInfo = maps[baseName] || {};
        const nameEl = card.querySelector('.cctv-cam-label');
        if (nameEl) {
            nameEl.textContent = mappedInfo.nickname ? mappedInfo.nickname.toUpperCase() : baseName.replace('cam_', 'CAMERA ');
        }
        const actionContainer = card.querySelector(`#cctv-actions-for-${baseName}`);
        if (actionContainer && mappedInfo.device_id) {
            actionContainer.innerHTML = `
                <button onclick="fireCctvOverlayAction('${baseName}', 'trickle')" class="w-36 bg-amber-600 hover:bg-amber-500 text-white font-bold text-lg py-1 rounded-lg border border-amber-500/30 transition-all transform active:scale-90 shadow-md uppercase">Burst</button>
                <button onclick="fireCctvOverlayAction('${baseName}', 'on')" class="w-36 bg-green-600 hover:bg-green-500 text-white font-bold text-lg py-1 rounded-lg border border-green-500/30 transition-all transform active:scale-90 shadow-md uppercase">ON</button>
                <button onclick="fireCctvOverlayAction('${baseName}', 'off')" class="w-36 bg-red-600 hover:bg-red-500 text-white font-bold text-lg py-1 rounded-lg border border-red-500/30 transition-all transform active:scale-90 shadow-md uppercase">OFF</button>
            `;
        }
    });
}

const originalRunDashboardInitialization = runDashboardInitialization;
runDashboardInitialization = function() {
    originalRunDashboardInitialization();

    const fetchCctvMappings = () => fetch('/api/cctv_tuya/config').then(r => r.json()).catch(() => ({}));
    const hydrateCctvOnly = (dataPayload) => {
        const savedMappings = dataPayload.mappings || {};
        window.activeCctvTuyaMaps = savedMappings;
        hydrateCctvOverlayButtons();
        return { savedMappings, serverCameras: dataPayload.discovered_cameras || [] };
    };

    if (isTabVisible('cctv-tab')) {
        // On direct #cctv-tab load, fetch only the tiny mapping config first; defer the
        // heavy /load_devices dropdown cache until after video has started.
        fetchCctvMappings().then(dataPayload => {
            const { savedMappings, serverCameras } = hydrateCctvOnly(dataPayload);
            setTimeout(() => {
                getTuyaDevices().then(devices => {
                    prebuildTuyaDropdownCache(devices, savedMappings, serverCameras);
                }).catch(() => {});
            }, 6000);
        });
        return;
    }

    Promise.all([
        getTuyaDevices(),
        fetchCctvMappings()
    ])
    .then(([devices, dataPayload]) => {
        const { savedMappings, serverCameras } = hydrateCctvOnly(dataPayload);
        prebuildTuyaDropdownCache(devices, savedMappings, serverCameras);
    });
};

// Intercept frame generation pass to handle nicknames dynamically
renderCctvFrames = function() {
    const gridContainer = document.getElementById('dynamic-cctv-grid');
    // Read the toggle checkbox state: if checked it's high (HD), otherwise it's low (SD)
    const currentMode = document.getElementById('cctv-quality-toggle').checked ? 'high' : 'low';
    
    const prevFullscreenEl = gridContainer.querySelector('.cctv-card.is-fullscreen');
    const prevFullscreenCam = prevFullscreenEl ? prevFullscreenEl.dataset.camId : '';
    const desiredCam = pendingFocusCam || prevFullscreenCam;
    const focusCam = (desiredCam && window.discoveredCctvBases.includes(desiredCam)) ? desiredCam : '';

    gridContainer.className = "grid grid-cols-1 landscape:grid-cols-2 sm:grid-cols-2 lg:grid-cols-3 gap-1 flex-1 bg-black rounded-b-xl overflow-y-auto h-full mt-1 pb-10";
    gridContainer.querySelectorAll('video').forEach(v => {
        if (window.cctvPlayer && window.cctvPlayer.destroyTile) {
            window.cctvPlayer.destroyTile(v);
        } else if (v._hls) {
            v._hls.destroy();
            v._hls = null;
        }
    });
    gridContainer.innerHTML = ''; 

    if (window.discoveredCctvBases.length === 0) {
        gridContainer.innerHTML = '<div class="col-span-full text-center text-gray-500 py-10 font-sans">No active camera profiles detected.</div>';
        return;
    }

    let focusedWrapper = null;
    window.discoveredCctvBases.forEach(baseName => {
        const wrapper = document.createElement('div');
        wrapper.dataset.camId = baseName;
        wrapper.className = "cctv-card w-full h-[30vh] landscape:h-[45vh] sm:h-[45vh] bg-black relative flex items-center justify-center min-h-[200px] sm:min-h-[250px] cursor-pointer z-10 overflow-hidden";
        
        const mappedInfo = (window.activeCctvTuyaMaps && window.activeCctvTuyaMaps[baseName]) ? window.activeCctvTuyaMaps[baseName] : {};
        const displayName = mappedInfo.nickname ? mappedInfo.nickname.toUpperCase() : baseName.replace('cam_', 'CAMERA ');
        const hlsUrl = `/cctv/${baseName}_${currentMode}/index.m3u8`;
        const shouldAttachNow = !focusCam || focusCam === baseName;

        // Build <video> via createElement (not innerHTML) so iOS Safari honors muted/playsInline
        // properties and native HTML <source> autoplay on direct #cctv-tab refreshes.
        const videoEl = document.createElement('video');
        videoEl.setAttribute('data-hls-src', hlsUrl);
        videoEl.className = 'cctv-media absolute top-0 left-0 right-0 w-full h-[calc(100%-3rem)] object-contain pointer-events-none bg-black';
        videoEl.muted = true;
        videoEl.defaultMuted = true;
        videoEl.playsInline = true;
        videoEl.autoplay = true;
        videoEl.preload = 'auto';
        videoEl.setAttribute('muted', '');
        videoEl.setAttribute('playsinline', '');
        videoEl.setAttribute('webkit-playsinline', '');
        videoEl.setAttribute('autoplay', '');
        if (shouldAttachNow && !window.MediaSource && !!videoEl.canPlayType('application/vnd.apple.mpegurl')) {
            const srcEl = document.createElement('source');
            srcEl.src = hlsUrl;
            srcEl.type = 'application/vnd.apple.mpegurl';
            videoEl.appendChild(srcEl);
            videoEl.dataset.nativePrebound = '1';
        }

        wrapper.innerHTML = `
    <div class="absolute top-0 left-0 right-0 h-[calc(100%-3rem)] z-20 click-overlay"></div>
    
    <div class="absolute bottom-0 left-0 right-0 h-12 bg-gray-950/75 border-t border-gray-800/40 flex items-center justify-between px-2 z-30">
        <span class="cctv-cam-label text-xs text-teal-400 font-bold tracking-wider uppercase truncate max-w-[20%] select-none">${displayName}</span>
        <div id="cctv-actions-for-${baseName}" class="flex gap-1.5 justify-end items-center w-[80%]">
            <span class="text-[9px] text-gray-600 italic">No device mapped</span>
        </div>
    </div>

            <button class="back-grid-btn hidden absolute top-4 left-4 z-50 bg-gray-900/90 hover:bg-gray-800 text-teal-400 font-bold text-xs uppercase px-3 py-2 rounded-lg border border-teal-500/50 shadow-lg">
                ⬅ Back to Grid
            </button>
        `;
        wrapper.prepend(videoEl);

        const overlay = wrapper.querySelector('.click-overlay');
        const backBtn = wrapper.querySelector('.back-grid-btn');

        const enterFullscreen = () => {
            if (wrapper.classList.contains('is-fullscreen')) return;
            Array.from(gridContainer.children).forEach(card => {
                if (card !== wrapper) card.classList.add('hidden');
            });
            wrapper.classList.remove('h-[30vh]', 'landscape:h-[45vh]', 'sm:h-[45vh]', 'min-h-[200px]', 'sm:min-h-[250px]');
            wrapper.className = "cctv-card is-fullscreen fixed inset-0 h-full w-full bg-black z-40 flex items-center justify-center overflow-hidden";
            const vid = wrapper.querySelector('.cctv-media') || wrapper.querySelector('video');
            if (vid) {
                vid.className = "cctv-media absolute top-0 left-0 right-0 w-full h-[calc(100%-3rem)] object-contain pointer-events-none bg-black";
                if (!vid._cctv) attachCctvHls(vid);
                if (window.cctvPlayer && window.cctvPlayer.pauseExcept) window.cctvPlayer.pauseExcept(vid);
            }
            backBtn.classList.remove('hidden');
            overlay.classList.add('hidden');
        };
        wrapper._enterFullscreen = enterFullscreen;

        overlay.addEventListener('click', enterFullscreen);

        backBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            pendingFocusCam = '';
            if (window.location.search.includes('cam=')) {
                history.replaceState(null, null, '/#cctv-tab');
            }
            Array.from(gridContainer.children).forEach(card => card.classList.remove('hidden'));
            wrapper.className = "cctv-card w-full h-[30vh] landscape:h-[45vh] sm:h-[45vh] bg-black relative flex items-center justify-center min-h-[200px] sm:min-h-[250px] cursor-pointer z-10 overflow-hidden";
            const vid = wrapper.querySelector('.cctv-media') || wrapper.querySelector('video');
            if (vid) vid.className = "cctv-media absolute top-0 left-0 right-0 w-full h-[calc(100%-3rem)] object-contain pointer-events-none bg-black";
            // Attach any cameras that were deferred while deep-linked to a single camera
            gridContainer.querySelectorAll('video[data-hls-src]').forEach(v => {
                if (!v._cctv) attachCctvHls(v);
            });
            if (window.cctvPlayer && window.cctvPlayer.resumeAll) window.cctvPlayer.resumeAll();
            backBtn.classList.add('hidden');
            overlay.classList.remove('hidden');
        });

        gridContainer.appendChild(wrapper);
        if (!focusCam || focusCam === baseName) {
            attachCctvHls(wrapper.querySelector('video[data-hls-src]'));
        }
        if (focusCam === baseName) focusedWrapper = wrapper;
        
        // --- PASTE THIS INSTEAD RIGHT BEFORE THE CLOSING ACC_LATCH OF THE FOREACH LOOP ---
const actionContainer = wrapper.querySelector(`#cctv-actions-for-${baseName}`);
if(actionContainer && mappedInfo.device_id) {
    actionContainer.innerHTML = `
        <button onclick="fireCctvOverlayAction('${baseName}', 'trickle')" class="w-36 bg-amber-600 hover:bg-amber-500 text-white font-bold text-lg py-1 rounded-lg border border-amber-500/30 transition-all transform active:scale-90 shadow-md uppercase">Burst</button>
        <button onclick="fireCctvOverlayAction('${baseName}', 'on')" class="w-36 bg-green-600 hover:bg-green-500 text-white font-bold text-lg py-1 rounded-lg border border-green-500/30 transition-all transform active:scale-90 shadow-md uppercase">ON</button>
        <button onclick="fireCctvOverlayAction('${baseName}', 'off')" class="w-36 bg-red-600 hover:bg-red-500 text-white font-bold text-lg py-1 rounded-lg border border-red-500/30 transition-all transform active:scale-90 shadow-md uppercase">OFF</button>
    `;
}
    });
    if (focusedWrapper && typeof focusedWrapper._enterFullscreen === 'function') {
        focusedWrapper._enterFullscreen();
        pendingFocusCam = '';
    }
};

function renderMemberTuyaGrid() {
    const container = document.getElementById('member-tuya-grid');
    if(!container) return;
    const devices = currentAppSettings.member_tuya_devices || [];
    
    if(devices.length === 0) {
        container.innerHTML = '<p class="text-gray-400 text-sm col-span-full text-center py-4">No devices assigned to your account.</p>';
        return;
    }
    
    container.innerHTML = '';
    devices.forEach(d => {
        container.innerHTML += `
            <div class="bg-gray-900 p-4 rounded-xl flex flex-col items-center shadow-md border border-gray-700">
                <span class="text-teal-300 font-bold mb-3 text-center tracking-wide uppercase text-sm">${d.name}</span>
                <div class="flex gap-2 w-full">
                    <button onclick="toggleMemberTuya('${d.id}', ${d.dp}, true)" class="flex-1 bg-green-600 hover:bg-green-500 text-white py-2 rounded font-bold shadow active:scale-95 transition-transform">ON</button>
                    <button onclick="toggleMemberTuya('${d.id}', ${d.dp}, false)" class="flex-1 bg-red-600 hover:bg-red-500 text-white py-2 rounded font-bold shadow active:scale-95 transition-transform">OFF</button>
                </div>
            </div>
        `;
    });
}

function toggleMemberTuya(id, dp, state) {
    fetch('/send_tuya_command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_id: id, dps: { [dp]: state } })
    })
    .then(r => r.json())
    .then(res => console.log("Success:", res.message))
    .catch(err => alert('Error sending command: ' + err));
}

function launchApp(service) {
  const isIOS = /iPhone|iPad|iPod/i.test(navigator.userAgent);
  const isAndroid = /Android/i.test(navigator.userAgent);

  const config = {
    'jellyfin': {
      ios: 'jellyfin://',
      android: 'intent://media.rmdonesa.com#Intent;scheme=https;package=org.jellyfin.mobile;S.browser_fallback_url=https%3A%2F%2Fmedia.rmdonesa.com;end',
      web: 'https://media.rmdonesa.com'
    },
    'immich': {
      ios: 'immich://',
      android: 'intent://photos.rmdonesa.com#Intent;scheme=https;package=app.alextran.immich;S.browser_fallback_url=https%3A%2F%2Fphotos.rmdonesa.com;end',
      web: 'https://photos.rmdonesa.com'
    }
  };

  const target = config[service];
  if (!target) return;

  if (isIOS) {
    // Try opening the native app via custom scheme
    window.location.href = target.ios;
    // If native app isn't installed, fall back to the root web URL
    setTimeout(() => {
      if (!document.hidden) {
        window.location.href = target.web;
      }
    }, 1200);
  } else if (isAndroid) {
    window.location.href = target.android;
  } else {
    // Desktop: navigate directly in the existing window/tab
    window.location.assign(target.web);
  }
}


let powerChartObj;
let meterCharts = {}; 
window.meterNames = {}; // NEW: Global dictionary to remember device names for the graph legend

function rescanPowerMeters() {
    fetch('/power/rescan', { method: 'POST' })
    .then(r => r.json())
    .then(data => {
        alert(data.message);
        document.getElementById('power-meters-grid').innerHTML = ''; 
        pollPowerData(); 
    });
}

function pollPowerData() {
    const tab = document.getElementById('info-tab');
    if ((tab && tab.classList.contains('hidden')) || document.hidden) return;

    fetch('/power/live').then(r => r.json()).then(data => {
        const totalWEl = document.getElementById('power-total-w');
        if (totalWEl) totalWEl.innerText = data.total_w.toFixed(1);

        const grid = document.getElementById('power-meters-grid');
        const meters = Object.entries(data.meters);
        
        if (meters.length === 0) {
            grid.innerHTML = '<p class="text-gray-500 text-sm">No power meters found. Ensure you ran the TinyTuya Wizard first.</p>';
            return;
        }

        if (grid.innerHTML.includes('Scanning')) grid.innerHTML = '';

        meters.forEach(([id, m]) => {
            window.meterNames[id] = m.name; // Save the name for the big graph legend!

            let card = document.getElementById(`meter-card-${id}`);
            const statusColor = m.online ? 'bg-green-500' : 'bg-red-500';
            const valueColor = m.online ? 'text-teal-300' : 'text-gray-500';
            const textW = m.online ? m.w.toFixed(1) : 'OFF';
            
            if (!card) {
                const div = document.createElement('div');
                div.id = `meter-card-${id}`;
                div.className = "bg-gray-900 p-5 rounded-lg border border-gray-700 shadow flex flex-col h-56";
                div.innerHTML = `
                    <div class="flex justify-between items-center mb-1">
                        <span class="font-bold text-gray-200 truncate pr-2">${m.name}</span>
                        <div id="meter-status-${id}" class="w-3 h-3 rounded-full ${statusColor} shadow"></div>
                    </div>
                    <div class="flex items-baseline gap-1 z-10 relative">
                        <span id="meter-w-${id}" class="text-3xl font-mono font-bold ${valueColor}">${textW}</span>
                        <span class="text-gray-500 font-bold text-sm">W</span>
                    </div>
                    <div class="flex justify-between text-[10px] text-gray-500 font-mono z-10 relative">
                        <span id="meter-v-${id}">${m.v.toFixed(1)} V</span>
                        <span id="meter-c-${id}">${m.c.toFixed(2)} A</span>
                    </div>
                    <div class="mt-auto -mx-5 -mb-5 opacity-80 pointer-events-none">
                        <div style="position: relative; height:80px; width:100%">
                            <canvas id="chart-${id}"></canvas>
                        </div>
                    </div>
                `;
                grid.appendChild(div);
            } else {
                document.getElementById(`meter-status-${id}`).className = `w-3 h-3 rounded-full ${statusColor} shadow`;
                const wEl = document.getElementById(`meter-w-${id}`);
                wEl.className = `text-3xl font-mono font-bold ${valueColor}`;
                wEl.innerText = textW;
                document.getElementById(`meter-v-${id}`).innerText = `${m.v.toFixed(1)} V`;
                document.getElementById(`meter-c-${id}`).innerText = `${m.c.toFixed(2)} A`;
            }
        });
    }).catch(err => console.log("Power fetch error"));
}

function loadPowerGraph() {
    if (!isTabVisible('info-tab')) return;
    if (!window.Chart) {
        ensureChartJs().then(() => loadPowerGraph()).catch(() => {});
        return;
    }
    // 1. Fetch the live data first to GUARANTEE we have the correct device names
    fetch('/power/live').then(r => r.json()).then(liveData => {
        const secureNames = {};
        if (liveData && liveData.meters) {
            Object.entries(liveData.meters).forEach(([id, m]) => {
                secureNames[id] = m.name;
            });
        }

        // 2. NOW fetch the history and draw the graph
        fetch('/power/graph').then(r => r.json()).then(data => {
            if (!data || data.length === 0) return;
            
            const labels = data.map(d => d.t);
            const totalWatts = data.map(d => d.total);

            // Start with the main Total line
            const masterDatasets = [{
                label: 'Total Usage (W)',
                data: totalWatts,
                borderColor: '#eab308', 
                backgroundColor: 'rgba(234, 179, 8, 0.1)',
                fill: true, tension: 0.4, pointRadius: 0, pointHitRadius: 10,
                borderWidth: 3
            }];

            const lineColors = ['#3b82f6', '#10b981', '#f43f5e', '#8b5cf6', '#06b6d4', '#f97316'];
            let colorIndex = 0;

            const latestMeters = data[data.length - 1].meters || {};
            
            Object.keys(latestMeters).forEach(devId => {
                const devWatts = data.map(d => (d.meters && d.meters[devId]) ? d.meters[devId] : 0);
                
                // USE THE SECURE NAMES WE JUST FETCHED
                const devName = secureNames[devId] || `Device ${devId.substring(0,4)}`;

                masterDatasets.push({
                    label: devName,
                    data: devWatts,
                    borderColor: lineColors[colorIndex % lineColors.length],
                    borderDash: [5, 5],
                    fill: false, tension: 0.4, pointRadius: 0, pointHitRadius: 10,
                    borderWidth: 2
                });
                colorIndex++;
            });

            // Update or Create Master Graph
            const ctx = document.getElementById('powerChart');
            if (ctx) {
                if (powerChartObj) {
                    powerChartObj.data.labels = labels;
                    powerChartObj.data.datasets = masterDatasets; 
                    powerChartObj.update();
                } else {
                    powerChartObj = new Chart(ctx.getContext('2d'), {
                        type: 'line',
                        data: { labels: labels, datasets: masterDatasets },
                        options: {
                            responsive: true, maintainAspectRatio: false,
                            interaction: { mode: 'index', intersect: false },
                            plugins: {
                                legend: {
                                    display: true, position: 'top',
                                    labels: { color: '#9ca3af', usePointStyle: true, boxWidth: 8 }
                                }
                            },
                            scales: {
                                x: { ticks: { maxTicksLimit: 12 } },
                                y: { beginAtZero: true, title: { display: true, text: 'Watts' } }
                            }
                        }
                    });
                }
            }

            // Update Mini Meter Graphs
            Object.keys(latestMeters).forEach(devId => {
                const devWatts = data.map(d => (d.meters && d.meters[devId]) ? d.meters[devId] : 0);
                const miniCtx = document.getElementById(`chart-${devId}`);
                if (!miniCtx) return; 

                if (meterCharts[devId]) {
                    meterCharts[devId].data.labels = labels;
                    meterCharts[devId].data.datasets[0].data = devWatts;
                    meterCharts[devId].update();
                } else {
                    meterCharts[devId] = new Chart(miniCtx.getContext('2d'), {
                        type: 'line',
                        data: {
                            labels: labels,
                            datasets: [{
                                data: devWatts, borderColor: '#14b8a6', 
                                backgroundColor: 'rgba(20, 184, 166, 0.15)',
                                fill: true, tension: 0.4, pointRadius: 0
                            }]
                        },
                        options: {
                            responsive: true, maintainAspectRatio: false,
                            plugins: { legend: { display: false }, tooltip: { enabled: false } },
                            scales: { x: { display: false }, y: { display: false, min: 0 } },
                            layout: { padding: 0 }
                        }
                    });
                }
            });
        });
    });
}

function updatePldtIcmp() {
    const tab = document.getElementById('member-panel-tab');
    if ((tab && tab.classList.contains('hidden')) || document.hidden) return;

    fetch('/api/pldt_icmp')
    .then(r => {
        if (!r.ok) throw new Error("ICMP route error");
        return r.json();
    })
    .then(res => {
        if(res.status === 'success') {
            const latEl = document.getElementById('pldt-latency');
            const lossEl = document.getElementById('pldt-loss');
            const jitEl = document.getElementById('pldt-jitter');
            const sinceEl = document.getElementById('pldt-since');

            if (latEl) latEl.innerText = res.rtt_avg || "-- ms";
            if (jitEl) jitEl.innerText = res.rtt_jitter || "-- ms";
            
            if (sinceEl && res.since) {
                sinceEl.innerText = res.since.includes(' ') ? res.since.split(' ')[1] : res.since;
            }

            if (lossEl) {
                lossEl.innerText = res.loss_percent || "0%";
                const lossVal = parseFloat(res.loss_percent) || 0;
                if (lossVal > 0) {
                    lossEl.className = "text-xs text-red-400 font-semibold animate-pulse";
                } else {
                    lossEl.className = "text-xs text-green-400 font-semibold";
                }
            }
        }
    })
    .catch(() => {});
}


function updateDitoTelemetry() {
    const tab = document.getElementById('member-panel-tab');
    if ((tab && tab.classList.contains('hidden')) || document.hidden) return;

    fetch('/api/dito/telemetry')
    .then(r => {
        if (!r.ok) throw new Error("Telemetry route error");
        return r.json();
    })
    .then(res => {
        if (res.status === 'success') {
            const leftEl = document.getElementById('dito-data-left');
            const todayEl = document.getElementById('dito-today-usage');
            const totalEl = document.getElementById('dito-total-consumed');
            const allocEl = document.getElementById('dito-alloc-display');

            if (leftEl) {
                leftEl.innerText = res.data_left || "--";
                if (res.data_left_mb !== undefined && res.data_left_mb <= 1024) {
                    leftEl.className = "text-red-400 font-bold animate-pulse";
                } else {
                    leftEl.className = "text-teal-400 font-bold";
                }
            }
            if (todayEl) todayEl.innerText = res.today_usage || "--";
            if (totalEl) totalEl.innerText = (res.total_consumed_mb !== undefined ? `${res.total_consumed_mb} MB` : "--");
            if (allocEl) allocEl.innerText = res.allocation_formatted || "--";
        }
    })
    .catch(() => {});
}

function loadDitoSettings() {
    fetch('/api/dito/settings')
    .then(r => r.json())
    .then(data => {
        const allocInput = document.getElementById('cfg-dito-alloc');
        const dateInput = document.getElementById('cfg-dito-date');
        const hourInput = document.getElementById('cfg-dito-hour');

        if (allocInput) allocInput.value = data.allocation_mb || 10240;
        if (dateInput) dateInput.value = data.start_date || new Date().toISOString().split('T')[0];
        if (hourInput) hourInput.value = data.start_hour !== undefined ? data.start_hour : 0;
    })
    .catch(err => console.error("Error loading DITO settings:", err));
}

function updateIspStatus() {
    const tab = document.getElementById('member-panel-tab');
    if (tab && tab.classList.contains('hidden')) return;

    fetch('/api/get_isp_status')
    .then(r => r.json())
    .then(res => {
        if(res.status === 'success') {
            const isps = ['PLDT', 'DITO', 'Converge'];
            isps.forEach(isp => {
                const led = document.getElementById(`led-${isp}`);
                if(led) {
                    if(res.data[isp] === 'online') {
                        led.className = "w-4 h-4 rounded-full bg-green-500 shadow-[0_0_12px_#22c55e] animate-pulse transition-all duration-500";
                    } else {
                        led.className = "w-4 h-4 rounded-full bg-red-700 shadow-none transition-all duration-500";
                    }
                }
            });
        }
    })
    .catch(err => console.log("ISP Status Check Error:", err));
}

// ==========================================
// UNIFIED GLANCE TELEMETRY WORKER
// ==========================================
function updateDashboardGlance() {
    if (!isTabVisible('member-panel-tab') && !isTabVisible('solar-tab')) return; // Pauses when hidden or on other tabs

    fetch('/api/glance')
    .then(r => {
        if (!r.ok) throw new Error("Glance fetch failed");
        return r.json();
    })
    .then(res => {
        if (res.status !== 'success') return;

        // 0. Show the stop button on Home only while a siren is active (it is always on the Alerts tab)
        const alarmStopBtn = document.getElementById('member-alarm-stop');
        if (alarmStopBtn && typeof res.emergency_running === 'boolean') {
            alarmStopBtn.hidden = !res.emergency_running;
        }

        // 1. Render Solar & Battery Estimation
        if (res.solar && Object.keys(res.solar).length > 0) {
            applySolarPayloadToUI(res.solar);
        }

        // 2. Render ISP Status LEDs + accessible Up/Down labels
        if (res.isp) {
            ['PLDT', 'DITO', 'Converge'].forEach(isp => {
                const isUp = res.isp[isp] === 'online';
                const led = document.getElementById(`led-${isp}`);
                if (led) {
                    led.className = isUp
                        ? "w-3 h-3 rounded-full bg-green-500 transition-all duration-300"
                        : "w-3 h-3 rounded-full bg-red-700 transition-all duration-300";
                }
                const st = document.getElementById(`isp-state-${isp}`);
                if (st) {
                    st.textContent = isUp ? 'Up' : 'Down';
                    st.classList.toggle('is-up', isUp);
                }
            });
        }

        // 3. Render PLDT ICMP Latency/Loss
        if (res.icmp && res.icmp.status === 'success') {
            const latEl = document.getElementById('pldt-latency');
            const lossEl = document.getElementById('pldt-loss');
            const jitEl = document.getElementById('pldt-jitter');
            const sinceEl = document.getElementById('pldt-since');

            if (latEl) latEl.innerText = res.icmp.rtt_avg || "-- ms";
            if (jitEl) jitEl.innerText = res.icmp.rtt_jitter || "-- ms";
            if (sinceEl && res.icmp.since) {
                sinceEl.innerText = res.icmp.since.includes(' ') ? res.icmp.since.split(' ')[1] : res.icmp.since;
            }
            if (lossEl) {
                lossEl.innerText = res.icmp.loss_percent || "0%";
                const lossVal = parseFloat(res.icmp.loss_percent) || 0;
                lossEl.className = lossVal > 0 ? "text-xs text-red-400 font-semibold animate-pulse" : "text-xs text-green-400 font-semibold";
            }
        }

        // 4. Render DITO Mobile Data Telemetry
        if (res.dito && res.dito.status === 'success') {
            const leftEl = document.getElementById('dito-data-left');
            const todayEl = document.getElementById('dito-today-usage');
            const totalEl = document.getElementById('dito-total-consumed');
            const allocEl = document.getElementById('dito-alloc-display');

            if (leftEl) {
                leftEl.innerText = res.dito.data_left || "--";
                leftEl.className = (res.dito.data_left_mb !== undefined && res.dito.data_left_mb <= 1024)
                    ? "text-red-400 font-bold"
                    : "text-teal-400 font-bold";
            }
            const peekEl = document.getElementById('dito-data-left-peek');
            if (peekEl) peekEl.textContent = res.dito.data_left || "--";
            if (todayEl) todayEl.innerText = res.dito.today_usage || "--";
            if (totalEl) totalEl.innerText = (res.dito.total_consumed_mb !== undefined ? `${res.dito.total_consumed_mb} MB` : "--");
            if (allocEl) allocEl.innerText = res.dito.allocation_formatted || "--";
        }
    })
    .catch(() => {
        setSolarStatusBadges('Connection error', true);
    });
}

function loadHotspotProfileStatus() {
    if (!isTabVisible('member-panel-tab')) return;
    const led = document.getElementById('hotspot-profile-led');
    const label = document.getElementById('hotspot-profile-label');
    const button = document.getElementById('hotspot-profile-toggle');
    if (!led || !label || !button) return;

    fetch('/api/hotspot/profile')
    .then(r => r.json())
    .then(data => {
        if (!data || data.status !== 'success') {
            led.className = 'h-3 w-3 rounded-full bg-gray-600';
            label.className = 'text-gray-400';
            label.innerText = (data && data.message) ? data.message : 'Profile status unavailable';
            button.disabled = true;
            button.classList.add('opacity-50', 'cursor-not-allowed');
            return;
        }

        const isBlocked = data.enabled === false;
        button.disabled = isBlocked;
        button.title = isBlocked ? 'Profile switching disabled while PLDT is active' : '';

        if (isBlocked) {
            button.classList.add('opacity-50', 'cursor-not-allowed');
        } else {
            button.classList.remove('opacity-50', 'cursor-not-allowed');
        }

        led.className = data.stable
            ? 'h-3 w-3 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e]'
            : 'h-3 w-3 rounded-full bg-red-600';

        label.className = 'text-gray-200 font-medium';
        const count = data.device_count || 1;
        const prettyProfile = String(data.profile || '')
            .replace(/^home_bypassed_non_heavy$/i, 'Home Stable')
            .replace(/^home_bypassed$/i, 'Home Bypass')
            .replace(/_/g, ' ');
        label.innerText = prettyProfile + ' (' + count + ' device' + (count > 1 ? 's' : '') + ')';
    })
    .catch(() => {
        if (label) label.innerText = 'Error contacting server';
    });
}

function toggleHotspotProfile() {
    const button = document.getElementById('hotspot-profile-toggle');
    if (button) button.disabled = true;

    fetch('/api/hotspot/profile', { method: 'POST' })
    .then(r => r.json())
    .then(data => {
        if (data && data.status === 'success') {
            loadHotspotProfileStatus();
        } else {
            alert((data && data.message) ? data.message : 'Failed to update profile');
            loadHotspotProfileStatus();
        }
    })
    .catch(() => {
        alert('Network error toggling profile');
        loadHotspotProfileStatus();
    });
}

let showFilteredDevicesOpen = false;
let enrollCountdownInterval = null;
let hotspotScanInterval = null;
let enrollEndsAtEpoch = 0;
let enrollStopPending = false;
let enrollIsScanning = false;
let enrollScanGeneration = 0;

function setEnrollButtonsUi(scanning) {
    enrollIsScanning = scanning;
    const btnOn = document.getElementById('btn-hotspot-on');
    const btnOff = document.getElementById('btn-hotspot-off');
    const indicator = document.getElementById('enroll-scanning-indicator');
    if (btnOn) {
        btnOn.disabled = scanning;
        btnOn.classList.toggle('opacity-50', scanning);
        btnOn.classList.toggle('cursor-not-allowed', scanning);
    }
    if (btnOff) {
        btnOff.disabled = false;
        btnOff.classList.toggle('opacity-50', !scanning);
        btnOff.classList.toggle('cursor-not-allowed', !scanning);
    }
    if (indicator) {
        indicator.classList.toggle('hidden', !scanning);
    }
}

function updateEnrollTimerDisplay() {
    const timerEl = document.getElementById('enroll-scan-timer');
    if (!timerEl || !enrollEndsAtEpoch) return;
    const rem = Math.max(0, Math.floor(enrollEndsAtEpoch - (Date.now() / 1000)));
    const mins = String(Math.floor(rem / 60)).padStart(2, '0');
    const secs = String(rem % 60).padStart(2, '0');
    timerEl.textContent = `Time Remaining: ${mins}:${secs} (Auto-stops when timer reaches 00:00)`;
    if (rem <= 0) {
        stopLocalEnrollCountdown();
        if (enrollIsScanning) {
            stopHotspotEnrollScan();
        }
    }
}

function startLocalEnrollCountdown(secondsRemaining) {
    const sec = Math.max(0, Number(secondsRemaining || 0));
    if (sec <= 0) {
        stopLocalEnrollCountdown();
        return;
    }
    enrollEndsAtEpoch = (Date.now() / 1000) + sec;
    updateEnrollTimerDisplay();
    if (enrollCountdownInterval) clearInterval(enrollCountdownInterval);
    enrollCountdownInterval = setInterval(updateEnrollTimerDisplay, 1000);
}

function stopLocalEnrollCountdown() {
    enrollEndsAtEpoch = 0;
    if (enrollCountdownInterval) {
        clearInterval(enrollCountdownInterval);
        enrollCountdownInterval = null;
    }
}

function toggleFilteredDevicesDrawer() {
    showFilteredDevicesOpen = !showFilteredDevicesOpen;
    const drawer = document.getElementById('filtered-devices-drawer');
    const btn = document.getElementById('btn-toggle-filtered-devices');
    const countSpan = document.getElementById('filtered-devices-count');
    const cnt = countSpan ? countSpan.textContent : '0';
    if (drawer) drawer.classList.toggle('hidden', !showFilteredDevicesOpen);
    if (btn) {
        btn.innerHTML = showFilteredDevicesOpen
            ? `🙈 Hide Filtered Devices (<span id="filtered-devices-count">${cnt}</span>)`
            : `👁️ Show More (Other Filtered Devices: <span id="filtered-devices-count">${cnt}</span>)`;
    }
}

document.addEventListener('visibilitychange', () => {
    if (!document.hidden && !enrollIsScanning && !enrollStopPending && localStorage.getItem('userRole') === 'admin') {
        syncEnrollmentStateFromRouter();
    }
});

function syncEnrollmentStateFromRouter() {
    if (enrollStopPending) return;
    const genAtCall = enrollScanGeneration;
    fetch('/api/hotspot/status')
    .then(r => r.json())
    .then(data => {
        if (enrollStopPending || genAtCall !== enrollScanGeneration) return;
        const rem = Number(data.seconds_remaining || 0);
        if ((data.active || data.enrollstatus === "1") && rem > 0) {
            setEnrollButtonsUi(true);
            startLocalEnrollCountdown(rem);
            if (!hotspotScanInterval) {
                hotspotScanInterval = setInterval(pollHotspotEnrollCandidates, 2000);
                pollHotspotEnrollCandidates();
            }
        } else {
            setEnrollButtonsUi(false);
            stopLocalEnrollCountdown();
            if (hotspotScanInterval) {
                clearInterval(hotspotScanInterval);
                hotspotScanInterval = null;
            }
        }
    })
    .catch(err => console.log("Failed to sync hotspot enrollment state:", err));
}

function startHotspotEnrollScan() {
    enrollStopPending = false;
    enrollScanGeneration++;
    const genAtCall = enrollScanGeneration;
    const list = document.getElementById('scanned-devices-list');
    const lastRes = document.getElementById('enroll-last-result');
    if (lastRes) lastRes.classList.add('hidden');

    setEnrollButtonsUi(true);
    list.innerHTML = '<tr><td colspan="5" class="p-6 text-center text-teal-400 italic animate-pulse">Locking baseline on MikroTik &amp; arming scan...</td></tr>';

    const startCtrl = new AbortController();
    const startTimer = setTimeout(() => startCtrl.abort(), 8000);

    fetch('/api/hotspot/enroll/start', { method: 'POST', signal: startCtrl.signal })
    .then(r => { clearTimeout(startTimer); return r.json(); })
    .then(data => {
        if (enrollStopPending || genAtCall !== enrollScanGeneration) return;
        if (data.status === 'scanning') {
            setEnrollButtonsUi(true);
            startLocalEnrollCountdown(data.seconds_remaining || 300);
            list.innerHTML = `<tr><td colspan="5" class="p-6 text-center text-yellow-400 italic animate-pulse">Baseline locked (${data.baseline_count} existing hosts). Pair or power on your IoT device now...</td></tr>`;
            if (hotspotScanInterval) clearInterval(hotspotScanInterval);
            hotspotScanInterval = setInterval(pollHotspotEnrollCandidates, 2000);
            pollHotspotEnrollCandidates();
        } else {
            alert("Error starting scan: " + (data.message || "Unknown error"));
            stopHotspotEnrollScan();
        }
    })
    .catch((err) => {
        clearTimeout(startTimer);
        if (!enrollStopPending) {
            alert(err && err.name === 'AbortError' ? "MikroTik scan start timed out (8s)." : "Network error starting enrollment scan.");
            stopHotspotEnrollScan();
        }
    });
}

function stopHotspotEnrollScan() {
    enrollStopPending = true;
    enrollScanGeneration++;
    const list = document.getElementById('scanned-devices-list');
    const moreWrap = document.getElementById('enroll-show-more-wrapper');

    if (hotspotScanInterval) {
        clearInterval(hotspotScanInterval);
        hotspotScanInterval = null;
    }
    stopLocalEnrollCountdown();
    setEnrollButtonsUi(false);
    if (moreWrap) moreWrap.classList.add('hidden');
    if (list) {
        list.innerHTML = '<tr><td colspan="5" class="p-6 text-center text-gray-500 italic">Scan stopped. Click "Start Enrollment Scan" to scan again.</td></tr>';
    }

    const stopCtrl = new AbortController();
    const stopTimer = setTimeout(() => stopCtrl.abort(), 5000);
    fetch('/api/hotspot/enroll/stop', { method: 'POST', signal: stopCtrl.signal })
    .then(r => { clearTimeout(stopTimer); return r.json(); })
    .catch(() => { clearTimeout(stopTimer); })
    .finally(() => {
        enrollStopPending = false;
        setEnrollButtonsUi(false);
    });
}

// Make outside text (device names) safe inside HTML and quoted attributes.
function escapeHtml(str) {
    return String(str ?? '')
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function renderEnrollRow(dev, isFilteredRow) {
    const existingInput = document.querySelector(`.enroll-comment-input[data-mac="${dev.mac}"]`);
    const savedText = existingInput ? existingInput.value : "";
    const hasName = dev.hostname && dev.hostname !== "Unknown Device";
    const defaultPlaceholder = hasName ? dev.hostname : "e.g. Living Room Plug";
    const safeName = escapeHtml(defaultPlaceholder);  // guests choose their own hostname

    const vendorBadge = dev.iot_match
        ? `<span class="bg-emerald-900/80 text-emerald-300 border border-emerald-500/50 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase">✅ ${dev.vendor}</span>`
        : `<span class="bg-gray-800 text-gray-400 border border-gray-600 text-[10px] font-bold px-2 py-0.5 rounded-full uppercase">${dev.vendor}</span>`;

    const loginBadge = dev.seen_login_attempt
        ? `<span class="bg-teal-900/70 text-teal-300 border border-teal-500/40 text-[10px] font-mono px-2 py-0.5 rounded">MAC Login</span>`
        : ``;

    const thirdColHtml = isFilteredRow
        ? `<span class="text-xs font-mono text-amber-300 bg-amber-950/60 border border-amber-500/30 px-2 py-1 rounded">${dev.filter_reason || 'Filtered'}</span>`
        : `<div class="text-xs font-mono text-gray-200">${dev.detected_at || '--:--:--'}</div><div class="text-[10px] text-gray-400">${dev.ago_seconds}s ago</div>`;

    return `
        <tr class="border-t border-gray-700/80 hover:bg-gray-800/70 transition-colors">
            <td class="p-3">
                <div class="font-mono font-bold text-teal-300 text-xs">${dev.mac}</div>
                <div class="text-white font-semibold text-sm mt-0.5">${hasName ? safeName : '<span class="text-gray-500 italic font-normal">No Hostname</span>'}</div>
                <div class="flex flex-wrap gap-1 mt-1">${vendorBadge} ${loginBadge}</div>
            </td>
            <td class="p-3 font-mono text-xs text-gray-300">${dev.ip}</td>
            <td class="p-3">${thirdColHtml}</td>
            <td class="p-3">
                <input type="text" data-mac="${dev.mac}" class="enroll-comment-input w-full min-w-[160px] bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white outline-none focus:border-teal-500 text-sm" value="${escapeHtml(savedText)}" placeholder="${safeName}">
            </td>
            <td class="p-3 text-right">
                <button data-mac="${dev.mac}" data-name="${safeName}" onclick="confirmHotspotEnroll(this.dataset.mac, this.dataset.name)" class="bg-blue-600 hover:bg-blue-500 text-white font-bold px-4 py-2 rounded-lg shadow transition-all active:scale-95 text-xs whitespace-nowrap">
                    ✅ Enroll
                </button>
            </td>
        </tr>
    `;
}

function pollHotspotEnrollCandidates() {
    if (document.hidden || enrollStopPending) return;
    const genAtCall = enrollScanGeneration;
    fetch('/api/hotspot/enroll/candidates')
    .then(r => r.json())
    .then(data => {
        if (data.status === 'timeout' || data.status === 'stopped') {
            stopHotspotEnrollScan();
            if (data.status === 'timeout') {
                document.getElementById('scanned-devices-list').innerHTML = '<tr><td colspan="5" class="p-6 text-center text-amber-400 italic">Scan timed out (5:00 elapsed). Click "Start Enrollment Scan" to scan again.</td></tr>';
            }
            return;
        }

        if (data.status === 'scanning') {
            if (typeof data.seconds_remaining === 'number') {
                enrollEndsAtEpoch = (Date.now() / 1000) + data.seconds_remaining;
                updateEnrollTimerDisplay();
            }

            const list = document.getElementById('scanned-devices-list');
            const filteredList = document.getElementById('filtered-devices-list');
            const moreWrap = document.getElementById('enroll-show-more-wrapper');
            const countSpan = document.getElementById('filtered-devices-count');

            const candidates = data.candidates || [];
            const filtered = data.filtered_devices || [];

            if (candidates.length === 0) {
                list.innerHTML = '<tr><td colspan="5" class="p-6 text-center text-yellow-400 italic">Waiting for new IoT device on Main Hotspot... (Click "Show More" below if your device booted earlier)</td></tr>';
            } else {
                list.innerHTML = candidates.map(dev => renderEnrollRow(dev, false)).join('');
            }

            if (moreWrap && filteredList) {
                if (filtered.length > 0) {
                    moreWrap.classList.remove('hidden');
                    if (countSpan) countSpan.textContent = String(filtered.length);
                    filteredList.innerHTML = filtered.map(dev => renderEnrollRow(dev, true)).join('');
                } else {
                    moreWrap.classList.add('hidden');
                }
            }
        }
    })
    .catch(err => console.log("Candidate poll skipped:", err));
}

function confirmHotspotEnroll(mac, fallbackName) {
    const input = document.querySelector(`.enroll-comment-input[data-mac="${mac}"]`);
    let deviceName = "IoT Device";
    if (input && input.value.trim() !== "") {
        deviceName = input.value.trim();
    } else if (fallbackName && fallbackName !== "e.g. Living Room Plug") {
        deviceName = fallbackName;
    }

    if (!confirm(`Enroll ${mac} as "${deviceName}"?\n\nThis will assign a static IP (.50 to .149), apply the IOT-Devices CAKE queue, and bypass the Hotspot captive portal immediately.`)) {
        return;
    }

    const list = document.getElementById('scanned-devices-list');
    list.innerHTML = `<tr><td colspan="5" class="p-6 text-center text-teal-300 italic animate-pulse">Enrolling ${mac} (${escapeHtml(deviceName)}) on MikroTik...</td></tr>`;

    fetch('/api/hotspot/enroll/confirm', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mac: mac, device_name: deviceName })
    })
    .then(r => r.json())
    .then(data => {
        if (data.status === 'enrolled') {
            if (hotspotScanInterval) {
                clearInterval(hotspotScanInterval);
                hotspotScanInterval = null;
            }
            stopLocalEnrollCountdown();
            const btnOn = document.getElementById('btn-hotspot-on');
            const btnOff = document.getElementById('btn-hotspot-off');
            const indicator = document.getElementById('enroll-scanning-indicator');
            const moreWrap = document.getElementById('enroll-show-more-wrapper');
            const lastRes = document.getElementById('enroll-last-result');

            btnOn.disabled = false; btnOn.classList.remove('opacity-50', 'cursor-not-allowed');
            btnOff.disabled = true; btnOff.classList.add('opacity-50', 'cursor-not-allowed');
            indicator.classList.add('hidden');
            if (moreWrap) moreWrap.classList.add('hidden');

            if (lastRes) {
                lastRes.classList.remove('hidden');
                lastRes.innerHTML = `
                    <div class="bg-emerald-950/70 border border-emerald-500/60 rounded-xl p-4 text-center space-y-1">
                        <div class="text-emerald-300 font-bold text-sm">✅ Device Enrolled &amp; Online (MikroTik Status: COMPLETE)</div>
                        <div class="text-xs text-gray-300 font-mono">MAC: <span class="text-white font-bold">${data.mac}</span> &rarr; Static IP: <span class="text-teal-300 font-bold">${data.ip}</span> (${escapeHtml(deviceName)})</div>
                    </div>
                `;
            }
            list.innerHTML = '<tr><td colspan="5" class="p-6 text-center text-gray-500 italic">Click "Start Enrollment Scan" to enroll another device.</td></tr>';
        } else {
            alert("Failed to enroll device:\n" + (data.message || "Unknown error"));
            pollHotspotEnrollCandidates();
        }
    })
    .catch(() => {
        alert("Network error confirming device enrollment.");
        pollHotspotEnrollCandidates();
    });
}


// ==========================================
// 20. GOODWE SOLAR GRAPH
// ==========================================
let goodweChartObj;
let solarHealthChartObj;

// Axis shows HH:MM only; the tooltip keeps the full date.
function solarTimeTick(value) {
    const lbl = String(this.getLabelForValue(value) || '');
    return lbl.length > 11 ? lbl.slice(11) : lbl;
}

function loadSolarGraph() {
    if (!isTabVisible('solar-tab')) return;
    if (!window.Chart) {
        ensureChartJs().then(() => loadSolarGraph()).catch(() => {});
        return;
    }

    fetch('/solar/graph_data')
    .then(r => r.json())
    .then(data => {
        if (!data || !Array.isArray(data) || data.length === 0) return;

        const labels = data.map(d => d['Time'] || '');
        const pv = data.map(d => parseFloat(d['PV Power (W)']) || 0);
        const soc = data.map(d => parseFloat(d['Battery SOC (%)']) || 0);
        const battPwr = data.map(d => parseFloat(d['Battery Power (W)']) || 0);
        const grid = data.map(d => parseFloat(d['Grid Power (W)']) || 0);
        const load = data.map(d => parseFloat(d['Load Power (W)']) || 0);
        const genDay = data.map(d => parseFloat(d['Daily Gen (kWh)']) || 0);
        const importDay = data.map(d => parseFloat(d['Daily Import (kWh)']) || 0);
        const consumeDay = data.map(d => parseFloat(d['Daily Consumed (kWh)']) || 0);

        const cbList = document.querySelectorAll('#solar-checkboxes input');

        const datasets = [
            { label: 'PV Power', data: pv, borderColor: '#f97316', backgroundColor: 'rgba(249, 115, 22, 0.1)', fill: true, tension: 0.4, pointRadius: 0, yAxisID: 'y', hidden: cbList[0] ? !cbList[0].checked : false },
            { label: 'Battery SOC', data: soc, borderColor: '#4ade80', borderDash: [5, 5], fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y1', hidden: cbList[1] ? !cbList[1].checked : false },
            { label: 'Battery Power', data: battPwr, borderColor: '#6ee7b7', fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y', hidden: cbList[2] ? !cbList[2].checked : false },
            { label: 'Grid Power', data: grid, borderColor: '#f87171', fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y', hidden: cbList[3] ? !cbList[3].checked : false },
            { label: 'Load Power', data: load, borderColor: '#60a5fa', fill: false, tension: 0.4, pointRadius: 0, borderDash: [2, 2], yAxisID: 'y', hidden: cbList[4] ? !cbList[4].checked : false },
            { label: 'Daily Gen', data: genDay, borderColor: '#c084fc', fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y1', hidden: cbList[5] ? !cbList[5].checked : true },
            { label: 'Daily Import', data: importDay, borderColor: '#f472b6', fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y1', hidden: cbList[6] ? !cbList[6].checked : true },
            { label: 'Daily Consumed', data: consumeDay, borderColor: '#5eead4', fill: false, tension: 0.4, pointRadius: 0, yAxisID: 'y1', hidden: cbList[7] ? !cbList[7].checked : true }
        ];

        // --- 1. GOODWE MAIN POWER CHART ---
        const ctx = document.getElementById('goodweChart');
        if (ctx) {
            if (goodweChartObj) {
                goodweChartObj.destroy();
                goodweChartObj = null;
            }
            goodweChartObj = new Chart(ctx.getContext('2d'), {
                type: 'line',
                data: { labels: labels, datasets: datasets },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { mode: 'index', intersect: false },
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { ticks: { maxTicksLimit: 12, color: '#9ca3af', callback: solarTimeTick } },
                        y: { type: 'linear', display: true, position: 'left', title: { display: true, text: 'Watts (W)', color: '#9ca3af' }, ticks: { color: '#9ca3af' } },
                        y1: { type: 'linear', display: true, position: 'right', grid: { drawOnChartArea: false }, title: { display: true, text: 'SOC % / kWh', color: '#9ca3af' }, ticks: { color: '#9ca3af' } }
                    }
                }
            });
        }

        // --- 2. THERMAL HEALTH CHART ---
        const healthCanvas = document.getElementById('solarHealthChart');
        if (healthCanvas) {
            const invTemps = data.map(d => {
                const v = parseFloat(d['Inv Temp (C)']);
                return (isNaN(v) || v <= 0) ? null : v;
            });
            const bmsTemps = data.map(d => {
                const v = parseFloat(d['BMS Temp (C)']);
                return (isNaN(v) || v <= 0) ? null : v;
            });

            const healthDatasets = [
                {
                    label: 'Inverter Core Temp (°C)',
                    data: invTemps,
                    borderColor: '#eab308',
                    backgroundColor: 'rgba(234, 179, 8, 0.1)',
                    fill: true,
                    tension: 0.3,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    spanGaps: true
                },
                {
                    label: 'BMS Battery Temp (°C)',
                    data: bmsTemps,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: false,
                    tension: 0.3,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    spanGaps: true
                }
            ];

            if (solarHealthChartObj) {
                solarHealthChartObj.destroy();
                solarHealthChartObj = null;
            }
            solarHealthChartObj = new Chart(healthCanvas.getContext('2d'), {
                type: 'line',
                data: { labels: labels, datasets: healthDatasets },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { mode: 'index', intersect: false },
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top',
                            labels: { color: '#9ca3af', usePointStyle: true, boxWidth: 8 }
                        }
                    },
                    scales: {
                        x: { ticks: { maxTicksLimit: 12, color: '#9ca3af', callback: solarTimeTick } },
                        y: {
                            beginAtZero: false,
                            title: { display: true, text: 'Temperature (°C)', color: '#9ca3af' },
                            ticks: { color: '#9ca3af' }
                        }
                    }
                }
            });
        }
    })
    .catch(err => console.error("Solar graph failure:", err));
}

function toggleSolarDataset(index) {
    if (goodweChartObj) {
        const isChecked = document.querySelectorAll('#solar-checkboxes input')[index].checked;
        goodweChartObj.setDatasetVisibility(index, isChecked);
        goodweChartObj.update();
    }
}

function applySolarPayloadToUI(data) {
    if (!data || Object.keys(data).length === 0) return;

    const setTxt = (id, val) => {
        const el = document.getElementById(id);
        if (el && val !== undefined && val !== null) el.innerText = val;
    };

    // 1. Primary Live Cards (Admin Tab)
    setTxt('solar-live-pv', data.pv);
    setTxt('solar-live-load', data.load);
    setTxt('solar-live-grid', data.grid);
    setTxt('solar-live-soc', data.soc);
    setTxt('solar-live-battw', data.battery_w);
    setTxt('solar-live-gridv', data.grid_v);
    setTxt('solar-live-gen', data.daily_gen);

    // 2. Primary Live Cards (Member Tab). Whole watts: decimals add noise and
    // make the narrow phone stations wrap ("1462.2" pushed the unit to a new line).
    const wholeW = v => (v === '' || v === null || v === undefined || !isFinite(+v)) ? v : Math.round(+v);
    setTxt('mem-solar-live-pv', wholeW(data.pv));
    setTxt('mem-solar-live-load', wholeW(data.load));
    setTxt('mem-solar-live-grid', wholeW(data.grid));
    setTxt('mem-solar-live-soc', data.soc);
    setTxt('mem-solar-live-battw', wholeW(data.battery_w));
    setTxt('mem-solar-live-gridv', data.grid_v);
    setTxt('mem-solar-live-gen', data.daily_gen);

    // 3. Detailed Expanded Parameters
    setTxt('solar-pv1-v', data.pv1_v);
    setTxt('solar-pv1-c', data.pv1_c);
    setTxt('solar-pv2-v', data.pv2_v);
    setTxt('solar-pv2-c', data.pv2_c);
    setTxt('solar-batt-v', (data.batt_v || 0) + ' V');
    setTxt('solar-batt-c', (data.batt_c || 0) + ' A');
    setTxt('solar-out-v', data.output_v);
    setTxt('solar-out-c', data.output_c);
    setTxt('solar-out-freq', data.output_freq);
    setTxt('solar-work-mode', data.work_mode || data.status);
    setTxt('solar-soh', data.soh || '100%');
    setTxt('solar-backup-pwr', data.backup_power || 0);
    setTxt('solar-inv-temp', data.inv_temp || '--');
    setTxt('solar-bms-temp', data.bms_temp || '--');
    setTxt('solar-bms-discharge', data.bms_discharge_limit || 225);

    // Timestamps
    const timeStampStr = data.last_updated ? 'As of ' + data.last_updated : '';
    setTxt('solar-last-updated', timeStampStr);
    setTxt('mem-solar-last-updated', timeStampStr);

    // 4. Estimation Time Containers (BOTH Admin and Member tabs explicitly updated)
    const estimationTargets = [
        { cont: 'bat-estimate-container', time: 'solar-live-time-left', dep: 'solar-live-depletion' },
        { cont: 'mem-bat-estimate-container', time: 'mem-solar-live-time-left', dep: 'mem-solar-live-depletion' }
    ];

    estimationTargets.forEach(tgt => {
        const c = document.getElementById(tgt.cont);
        const t = document.getElementById(tgt.time);
        const d = document.getElementById(tgt.dep);

        if (!c || !t || !d) return;

        if (data.show_estimate) {
            c.classList.remove('hidden');
            t.innerText = `${data.time_left} ${data.estimate_label}`;
            t.className = data.estimate_label === 'until 100%' 
                ? 'text-green-400 font-bold text-xs' 
                : (data.estimate_label === 'at 100%' ? 'text-teal-300 font-bold text-xs' : 'text-yellow-400 font-bold text-xs');
            d.innerText = 'Est: ' + data.target_time;
        } else {
            c.classList.add('hidden');
        }
    });

    // 5. Badges
    setSolarStatusBadges(data.status, false);
}

function setSolarStatusBadges(rawStatus, isError = false) {
    const label = rawStatus ? String(rawStatus) : (isError ? 'Connection error' : 'Waiting…');
    const norm = label.toLowerCase();
    const isOk = !isError && (norm === 'normal' || norm === 'online' || norm === 'ok');
    const isWarn = !isError && (norm.includes('wait') || norm.includes('stale') || norm.includes('standby'));
    const cls = isOk
        ? 'status-pill text-green-400'
        : (isWarn ? 'status-pill text-amber-400' : 'status-pill text-red-400');

    ['solar-status-badge', 'mem-solar-status-badge'].forEach(id => {
        const b = document.getElementById(id);
        if (!b) return;
        b.innerText = isError ? 'Inverter unreachable' : `Status: ${label}`;
        b.className = cls;
    });

    document.querySelectorAll('.powerline[data-prefix]').forEach(line => {
        const errId = `${line.id}-err`;
        let note = document.getElementById(errId);
        if (isError) {
            line.dataset.state = 'error';
            if (!note) {
                note = document.createElement('p');
                note.id = errId;
                note.className = 'powerline-note powerline-note--error';
                note.innerHTML = '<span>Could not reach the panel for live solar data.</span><button type="button" class="powerline-retry" onclick="updateDashboardGlance(); updateSolarDashboard();">Retry</button>';
                line.after(note);
            }
        } else {
            if (line.dataset.state === 'error') line.dataset.state = 'live';
            if (note) note.remove();
        }
    });
}

function updateSolarDashboard() {
    fetch('/solar/live')
    .then(r => r.json())
    .then(data => {
        if (!data || Object.keys(data).length === 0) return;

        const setTxt = (id, val) => {
            const el = document.getElementById(id);
            if (el && val !== undefined && val !== null) el.innerText = val;
        };

        // --- 1. MEMBER TAB (Simple 4 Cards) ---
        setTxt('mem-solar-live-pv', data.pv);
        setTxt('mem-solar-live-soc', data.soc);
        setTxt('mem-solar-live-battw', data.battery_w);
        setTxt('mem-solar-live-gen', data.daily_gen);
        setTxt('mem-solar-live-load', data.load);
        setTxt('mem-solar-live-grid', data.grid);
        setTxt('mem-solar-live-gridv', data.grid_v);
        setTxt('mem-solar-last-updated', data.last_updated ? 'As of ' + data.last_updated : '');

        // --- 2. SOLAR TAB (Full Admin View - 4 Live Cards + 8 Detailed Cards) ---
        setTxt('solar-live-pv', data.pv);
        setTxt('solar-live-soc', data.soc);
        setTxt('solar-live-battw', data.battery_w);
        setTxt('solar-live-gen', data.daily_gen);
        setTxt('solar-live-load', data.load);
        setTxt('solar-live-grid', data.grid);
        setTxt('solar-live-gridv', data.grid_v);
        setTxt('solar-last-updated', data.last_updated ? 'As of ' + data.last_updated : '');

        // Detailed parameters for Solar Tab only
        setTxt('solar-pv1-v', data.pv1_v);
        setTxt('solar-pv1-c', data.pv1_c);
        setTxt('solar-pv2-v', data.pv2_v);
        setTxt('solar-pv2-c', data.pv2_c);
        setTxt('solar-batt-v', (data.batt_v || 0) + ' V');
        setTxt('solar-batt-c', (data.batt_c || 0) + ' A');
        setTxt('solar-out-v', data.output_v);
        setTxt('solar-out-c', data.output_c);
        setTxt('solar-out-freq', data.output_freq);
        setTxt('solar-work-mode', data.work_mode || data.status);
        setTxt('solar-soh', data.soh || '100%');
        setTxt('solar-backup-pwr', data.backup_power || 0);
        setTxt('solar-inv-temp', data.inv_temp || '--');
        setTxt('solar-bms-temp', data.bms_temp || '--');
        setTxt('solar-bms-discharge', data.bms_discharge_limit || 225);

        // --- 3. BATTERY ESTIMATION (Guaranteed for BOTH Member Tab and Solar Tab) ---
        const estimateTargets = [
            { box: 'mem-bat-estimate-container', time: 'mem-solar-live-time-left', dep: 'mem-solar-live-depletion' },
            { box: 'bat-estimate-container', time: 'solar-live-time-left', dep: 'solar-live-depletion' }
        ];

        estimateTargets.forEach(tgt => {
            const container = document.getElementById(tgt.box);
            const timeEl = document.getElementById(tgt.time);
            const depEl = document.getElementById(tgt.dep);

            if (!container || !timeEl || !depEl) return;

            if (data.show_estimate) {
                container.classList.remove('hidden');
                timeEl.innerText = `${data.time_left} ${data.estimate_label}`;

                if (data.estimate_label === 'until 100%') {
                    timeEl.className = "text-green-400 font-bold text-xs font-mono";
                } else if (data.estimate_label === 'at 100%') {
                    timeEl.className = "text-teal-300 font-bold text-xs font-mono";
                } else {
                    timeEl.className = "text-yellow-400 font-bold text-xs font-mono";
                }

                depEl.innerText = 'Est: ' + data.target_time;
            } else {
                container.classList.add('hidden');
            }
        });

        // --- 4. STATUS BADGES ---
        setSolarStatusBadges(data.status, false);
    })
    .catch(err => {
        console.log("Solar update error:", err);
        setSolarStatusBadges('Connection error', true);
    });
}

function updateSolarLiveCards() {
    updateSolarDashboard();
}

function loadAlertSettings() {
    fetch('/api/alerts').then(r => r.json()).then(data => {
        window.currentAlertSettingsCache = data;

        
        if (data.volume !== undefined) {
            document.getElementById('alert-volume').value = data.volume;
            document.getElementById('vol-display').innerText = data.volume + "%";
        }
        if (data.tts_volume !== undefined) {
            document.getElementById('tts-volume').value = data.tts_volume;
            document.getElementById('tts-vol-display').innerText = data.tts_volume + "%";
        }
        const ttsVoiceEl = document.getElementById('tts-voice');
        const alertVoiceEl = document.getElementById('alert-voice');
        if (data.tts_voice) {
            if (ttsVoiceEl) ttsVoiceEl.value = data.tts_voice;
            if (alertVoiceEl) alertVoiceEl.value = data.tts_voice;
        }
        if (data.tts_rate !== undefined) {
            syncRateSliders(data.tts_rate);
        } else {
            loadAlertCacheStatus(data.tts_voice);
        }

        // Re-render fresh matrix loops
const tbody = document.getElementById('mute-schedule-table-body');
if(tbody) {
    tbody.innerHTML = '';
    if (data.mute_schedules && Array.isArray(data.mute_schedules)) {
        data.mute_schedules.forEach(window => {
            // Pass volume value down dynamically (default to 0 if legacy entry)
            addMuteScheduleRow(window.label, window.start, window.end, window.volume !== undefined ? window.volume : 0);
        });
    }
}
    });
}

function saveAlertSettings(showAlert = false) {
    // Collect all schedule parameters from the table body element tracks
    const activeSchedules = [];
document.querySelectorAll('.mute-config-row').forEach(row => {
    const labelVal = row.querySelector('.mute-row-label').value.trim() || 'Quiet Window';
    const startVal = row.querySelector('.mute-row-start').value;
    const endVal = row.querySelector('.mute-row-end').value;
    const volumeVal = parseInt(row.querySelector('.mute-row-volume').value); // Harvest volume value
    
    if(startVal && endVal) {
        activeSchedules.push({ label: labelVal, start: startVal, end: endVal, volume: volumeVal });
    }
});

    const data = {
        volume: parseInt(document.getElementById('alert-volume').value),
        tts_volume: parseInt(document.getElementById('tts-volume').value),
        tts_voice: (document.getElementById('alert-voice') && document.getElementById('alert-voice').value)
            || (document.getElementById('tts-voice') && document.getElementById('tts-voice').value)
            || 'en-US-AvaMultilingualNeural',
        tts_rate: formatRateParam(document.getElementById('alert-rate')?.value ?? document.getElementById('tts-rate')?.value ?? 0),
        mute_schedules: activeSchedules  // NEW: Save array data
    };
    
    window.currentAlertSettingsCache = data;
    
    return fetch('/api/alerts', {
        method: 'POST', 
        headers: {'Content-Type': 'application/json'}, 
        body: JSON.stringify(data)
    }).then(r => r.json()).then(d => {
        if(showAlert) alert("✅ Voice Alerts and Mute Schedules Saved!");
    });
}

function testAlertAudio() {
    // Save settings quietly first so the Python backend has the new volume setting instantly
    saveAlertSettings(false).then(() => {
        fetch('/api/alerts/test', { method: 'POST' });
    });
}

function addMuteScheduleRow(label = '', start = '05:00', end = '13:00', volume = 0) {
    const tbody = document.getElementById('mute-schedule-table-body');
    const rowId = 'mute_row_' + Date.now() + Math.floor(Math.random() * 100);

    const tr = document.createElement('tr');
    tr.id = rowId;
    tr.className = "mute-config-row border-b border-gray-900/30 font-sans text-xs";
    tr.innerHTML = `
        <td class="py-2 pr-2 pl-2">
            <input type="text" class="mute-row-label w-full bg-gray-900 border border-gray-700 text-white p-1.5 rounded outline-none focus:border-teal-500 font-medium" placeholder="e.g. Sleep/Shift Work" value="${label}">
        </td>
        <td class="py-2 pr-2">
            <input type="time" class="mute-row-start bg-gray-800 border border-gray-700 text-white p-1.5 rounded outline-none font-mono focus:border-teal-500" value="${start}">
        </td>
        <td class="py-2 pr-2">
            <input type="time" class="mute-row-end bg-gray-800 border border-gray-700 text-white p-1.5 rounded outline-none font-mono focus:border-teal-500" value="${end}">
        </td>
        <td class="py-2 pr-2">
            <select class="mute-row-volume bg-gray-800 border border-gray-700 text-white p-1.5 rounded outline-none focus:border-teal-500 font-mono">
                <option value="0" ${volume == 0 ? 'selected' : ''}>Mute (0%)</option>
                <option value="10" ${volume == 10 ? 'selected' : ''}>10%</option>
                <option value="20" ${volume == 20 ? 'selected' : ''}>20%</option>
                <option value="35" ${volume == 35 ? 'selected' : ''}>35%</option>
                <option value="50" ${volume == 50 ? 'selected' : ''}>50%</option>
            </select>
        </td>
        <td class="py-2 text-center">
            <button onclick="document.getElementById('${rowId}').remove()" class="text-red-500 hover:text-red-400 font-bold text-lg px-2 focus:outline-none">&times;</button>
        </td>
    `;
    tbody.appendChild(tr);
}


// Keep track of active cameras globally
window.discoveredCctvBases = [];
window.cctvBackendHost = ''; // Will hold local IP if home, or empty string (relative path) if away

function initRelayGrid() {
    const container = document.querySelector('#relay-control-tab .grid');
    if (!container) return;
    const relayNames = ["Vacant 1", "Vacant 2 - NO Wire", "Vacant 3", "Coin Pin", "LifePo4 Charger", "Vacant 6", "Max Fan", "Vacant 8"];
    const renderRow = (i) => `
        <div id="relay-row-${i}" class="relay-row text-center bg-gray-700 p-4 rounded-lg shadow-md">
            <p class="mb-2 text-white font-medium">${relayNames[i-1]} <span id="relay-state-text-${i}" class="relay-pill">…</span></p>
            <div id="relay-status-${i}" class="w-3 h-3 rounded-full mx-auto mb-2 bg-red-500" aria-hidden="true"></div>
            <div class="flex gap-2 justify-center">
            <button type="button" data-relay-btn="on" aria-pressed="false" onclick="toggleRelay(${i}, true)" class="bg-green-500 hover:bg-green-600 text-white px-2 py-1 rounded text-sm">ON</button>
            <button type="button" data-relay-btn="off" aria-pressed="false" onclick="toggleRelay(${i}, false)" class="bg-red-500 hover:bg-red-600 text-white px-2 py-1 rounded text-sm">OFF</button>
            </div>
        </div>`;

    let activeHtml = '';
    let vacantHtml = '';
    let vacantCount = 0;
    for (let i = 1; i <= 8; i++) {
        if (/^vacant/i.test(relayNames[i - 1])) {
            vacantHtml += renderRow(i);
            vacantCount++;
        } else {
            activeHtml += renderRow(i);
        }
    }
    container.innerHTML = activeHtml + (vacantCount ? `
        <details class="relay-vacant">
            <summary>Vacant channels (${vacantCount})</summary>
            <div class="relay-vacant__list">${vacantHtml}</div>
        </details>` : '');
}

  

function loadAutomatedCctvGrid() {
    const gridContainer = document.getElementById('dynamic-cctv-grid');
    if (!gridContainer) return;

    const isHttps = window.location.protocol === 'https:';
    window.cctvBackendHost = '';
    const fetchStreamsPromise = Promise.resolve({
        cam_49_low: {},
        cam_54_low: {},
        cam_79_low: {},
        cam_91_low: {}
    });

    fetchStreamsPromise
        .then(streams => {
            // Extract unique base camera names (e.g., 'cam_31', 'cam_49')
            const uniqueBases = new Set();
            Object.keys(streams).forEach(key => {
                const match = key.match(/^(cam_\d+)/);
                if (match) uniqueBases.add(match[1]);
            });

            window.discoveredCctvBases = Array.from(uniqueBases);
            renderCctvFrames(); 
        })
        .catch(err => {
            console.error("CCTV Automation Fetch Failure:", err);
            gridContainer.innerHTML = '<div class="col-span-full text-center text-red-500 py-10 font-sans">Failed to map camera definitions from stream engine.</div>';
        });
}

function renderCctvFrames() {
    const gridContainer = document.getElementById('dynamic-cctv-grid');
    const currentMode = document.getElementById('cctv-quality-toggle').checked ? 'high' : 'low';
    
    // Dynamic Layout Shift: Adds landscape handling to multi-monitor grid
    gridContainer.className = "grid grid-cols-1 landscape:grid-cols-2 sm:grid-cols-2 lg:grid-cols-3 gap-1 flex-1 bg-black rounded-b-xl overflow-y-auto h-full mt-1 pb-10";
    gridContainer.innerHTML = ''; 

    if (window.discoveredCctvBases.length === 0) {
        gridContainer.innerHTML = '<div class="col-span-full text-center text-gray-500 py-10 font-sans">No active camera profiles detected in go2rtc.yaml</div>';
        return;
    }

    window.discoveredCctvBases.forEach(baseName => {
        const wrapper = document.createElement('div');
        // Adjusted height classes to dynamically scale down in portrait/landscape splits
        wrapper.className = "cctv-card w-full h-[30vh] landscape:h-[45vh] sm:h-[45vh] bg-black relative flex items-center justify-center min-h-[200px] sm:min-h-[250px] cursor-pointer transition-all duration-300 z-10 overflow-hidden";
        
        const hlsUrl = `/cctv/${baseName}_${currentMode}/index.m3u8`;
        const mappedInfo = (window.activeCctvTuyaMaps && window.activeCctvTuyaMaps[baseName]) ? window.activeCctvTuyaMaps[baseName] : {};
        const displayName = mappedInfo.nickname ? mappedInfo.nickname.toUpperCase() : baseName.replace('cam_', 'CAMERA ');
            
        wrapper.innerHTML = `
            <video data-hls-src="${hlsUrl}" autoplay muted playsinline webkit-playsinline
                   class="cctv-media absolute top-0 left-0 right-0 w-full h-[calc(100%-3rem)] object-contain pointer-events-none bg-black">
            </video>
            <div class="absolute top-0 left-0 right-0 h-[calc(100%-3rem)] z-20 click-overlay"></div>
            
            <div class="absolute bottom-0 left-0 right-0 h-12 bg-gray-900/5 backdrop-blur-[1px] border-t border-gray-800/10 flex items-center justify-between px-2 z-30 shadow-2xl">
                <span class="cctv-cam-label text-xs text-teal-400 font-bold tracking-wider uppercase truncate max-w-[20%] select-none">${displayName}</span>
                <div id="cctv-actions-for-${baseName}" class="flex gap-1.5 justify-end items-center w-[80%]">
                    <span class="text-[9px] text-gray-600 italic">No device mapped</span>
                </div>
            </div>

            <button class="back-grid-btn hidden absolute top-4 left-4 z-50 bg-gray-900/90 hover:bg-gray-800 text-teal-400 font-bold text-xs uppercase px-3 py-2 rounded-lg border border-teal-500/50 shadow-lg backdrop-blur-sm transition-all">
                ⬅ Back to Grid
            </button>
        `;

        const overlay = wrapper.querySelector('.click-overlay');
        const backBtn = wrapper.querySelector('.back-grid-btn');

        // Fullscreen Mode Logic
        overlay.addEventListener('click', () => {
            if (!wrapper.classList.contains('is-fullscreen')) {
                Array.from(gridContainer.children).forEach(card => {
                    if (card !== wrapper) card.classList.add('hidden');
                });
                wrapper.classList.remove('h-[30vh]', 'landscape:h-[45vh]', 'sm:h-[45vh]', 'min-h-[200px]', 'sm:min-h-[250px]');
                wrapper.className = "cctv-card is-fullscreen fixed inset-0 h-full w-full bg-black z-40 flex items-center justify-center transition-all duration-300 overflow-hidden";
                const iframe = wrapper.querySelector('.cctv-media') || wrapper.querySelector('video') || wrapper.querySelector('iframe');
                iframe.className = "absolute inset-0 w-full h-full border-none pointer-events-none bg-black transform scale-100 origin-center";
                backBtn.classList.remove('hidden');
                overlay.classList.add('hidden');
            }
        });

        // Restore Grid Logic
        backBtn.addEventListener('click', (e) => {
            e.stopPropagation(); 
            Array.from(gridContainer.children).forEach(card => card.classList.remove('hidden'));
            wrapper.className = "cctv-card w-full h-[30vh] landscape:h-[45vh] sm:h-[45vh] bg-black relative flex items-center justify-center min-h-[200px] sm:min-h-[250px] cursor-pointer transition-all duration-300 z-10 overflow-hidden";
            const iframe = wrapper.querySelector('.cctv-media') || wrapper.querySelector('video') || wrapper.querySelector('iframe');
            iframe.className = "absolute inset-0 w-full h-full border-none pointer-events-none bg-black transform scale-105 origin-center";
            backBtn.classList.add('hidden');
            overlay.classList.remove('hidden');
        });

        gridContainer.appendChild(wrapper);
        
        // --- HIGH-VISIBILITY TOUCH TARGETS AT 1.5rem (text-2xl) ---
        const actionContainer = wrapper.querySelector(`#cctv-actions-for-${baseName}`);
        if(actionContainer && mappedInfo.device_id) {
            actionContainer.innerHTML = `
                <button onclick="fireCctvOverlayAction('${baseName}', 'trickle')" class="w-36 bg-amber-600 hover:bg-amber-500 text-white font-bold text-2xl py-1 rounded-lg border border-amber-500/30 transition-all transform active:scale-90 shadow-md uppercase">Trickle</button>
                <button onclick="fireCctvOverlayAction('${baseName}', 'on')" class="w-36 bg-green-600 hover:bg-green-500 text-white font-bold text-2xl py-1 rounded-lg border border-green-500/30 transition-all transform active:scale-90 shadow-md uppercase">ON</button>
                <button onclick="fireCctvOverlayAction('${baseName}', 'off')" class="w-36 bg-red-600 hover:bg-red-500 text-white font-bold text-2xl py-1 rounded-lg border border-red-500/30 transition-all transform active:scale-90 shadow-md uppercase">OFF</button>
            `;
        }
    });
}



    
    function launchICSeeApp() {
    const userAgent = navigator.userAgent || navigator.vendor || window.opera;
    const isIOS = /iPad|iPhone|iPod/.test(userAgent) && !window.MSStream;
    const isAndroid = /Android/i.test(userAgent);

    // Official global app store target lines
    const iosStoreUrl = 'https://apps.apple.com/ph/app/icsee/id1130153523';
    const androidStoreUrl = 'https://play.google.com/store/apps/details?id=com.xm.csee';

    if (isIOS) {
        // Use a hidden iframe trick to test the app protocol quietly.
        // This stops Safari from displaying the ugly "Invalid Address" alert box.
        const iframe = document.createElement("iframe");
        iframe.style.display = "none";
        iframe.src = "icsee://";
        document.body.appendChild(iframe);

        // Safety timeout bounce out to App Store if app doesn't intercept within 1 second
        const start = Date.now();
        setTimeout(() => {
            document.body.removeChild(iframe);
            if (Date.now() - start < 1200 && document.hasFocus()) {
                window.location.href = iosStoreUrl;
            }
        }, 1000);
    } 
    else if (isAndroid) {
        // Native Android execution loop line
        window.location.href = "intent://#Intent;package=com.xm.csee;scheme=icsee;end";
    } 
    else {
        // Desktop environments target
        window.open(iosStoreUrl, '_blank');
    }
}



    function toggleCctvStreamQuality() {
    const isHD = document.getElementById('cctv-quality-toggle').checked;
    const label = document.getElementById('cctv-quality-label');
    
    if (isHD) {
        label.classList.remove('text-gray-400');
        label.classList.add('text-teal-400');
    } else {
        label.classList.remove('text-teal-400');
        label.classList.add('text-gray-400');
    }
    
    // Instantly redraw the frames with the updated quality path parameters
    renderCctvFrames();
}


// ==========================================
// CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
// ==========================================
let cctvTimeoutTimer = null;

function destroyAllCctvStreams() {
    if (typeof cctvTimeoutTimer !== 'undefined' && cctvTimeoutTimer) {
        clearTimeout(cctvTimeoutTimer);
        cctvTimeoutTimer = null;
    }
    const gridContainer = document.getElementById('dynamic-cctv-grid');
    if (gridContainer) {
        gridContainer.querySelectorAll('video').forEach(v => {
            try {
                if (window.cctvPlayer && window.cctvPlayer.destroyTile) {
                    window.cctvPlayer.destroyTile(v);
                    return;
                }
                if (v._hls) {
                    v._hls.destroy();
                    v._hls = null;
                }
                v.pause();
                v.removeAttribute('src');
                v.load();
            } catch (e) {}
        });
        gridContainer.innerHTML = '';
    }
}
window.addEventListener('pagehide', destroyAllCctvStreams);

// Pause (keep the grid warm for a quick reopen); destroy only when asked, e.g. the 30-min timeout.
function parkCctvStreams(destroy) {
    if (destroy || !window.cctvPlayer) { destroyAllCctvStreams(); return; }
    if (cctvTimeoutTimer) { clearTimeout(cctvTimeoutTimer); cctvTimeoutTimer = null; }
    window.cctvPlayer.pauseAll();
}

function closeCctvModal(destroy) {
    pendingFocusCam = '';
    if (window.location.search.includes('cam=')) {
        history.replaceState(null, null, '/#member-panel-tab');
    }
    parkCctvStreams(destroy === true);
    if (typeof stopCctvAlarmPolling === 'function') stopCctvAlarmPolling();
    const cctvTab = document.getElementById('cctv-tab');
    if (cctvTab) cctvTab.classList.add('hidden');
    showTab('member-panel-tab');
}

// Intercept your automated launcher hook inside tabTriggers
function openCctvConsoleWithTimeout() {
    // Clear any lingering timeout states first
    if (cctvTimeoutTimer) clearTimeout(cctvTimeoutTimer);

    // 1. Resume the paused grid if it is still there, else render and map camera streams
    const resumed = !!(window.cctvPlayer && window.cctvPlayer.resumeGrid());
    if (!resumed) {
        loadAutomatedCctvGrid();
    } else if (pendingFocusCam) {
        const card = document.querySelector(`#dynamic-cctv-grid .cctv-card[data-cam-id="${pendingFocusCam}"]`);
        if (card && typeof card._enterFullscreen === 'function') {
            card._enterFullscreen();
            pendingFocusCam = '';
        }
    }
    if (typeof startCctvAlarmPolling === 'function') startCctvAlarmPolling();

    // 2. Enforce human tolerance safety watch: Auto-close after 30 minutes (1800000ms)
    cctvTimeoutTimer = setTimeout(() => {
        alert("⏱️ CCTV Session Timeout: Streams closed automatically after 30 minutes to preserve system resources.");
        closeCctvModal(true);
    }, 1800000); 
}

// Modify the DOMContentLoaded event listener section where tabTriggers are declared
// Locate your static click context bindings section and update the cctv-tab trigger:
const tabTriggers = {
    'unraid-tab': loadUnraidScripts,
    'backup-tab': updateBackupStatus,
    'mikrotik-tab': () => { loadMikroTikScripts(); updateMTInfo(); loadBackups(); },
    'solar-tab': () => { loadSolarGraph(); updateSolarDashboard(); },
    'member-panel-tab': updateSolarDashboard,
    'wifi-codes-tab': loadDashWifiCodes, 
    'cctv-tab': openCctvConsoleWithTimeout // <-- CHANGE THIS LINE TO USE THE TIMEOUT METHOD
};



// This function intercepts Google's automated cryptographic response packet
// Shows "Signing in…" while the panel checks the Google sign-in, blocks repeat
// taps, and turns every failure (refused, server error, timeout, offline) into a
// visible message, so a slow sign-in never just looks stuck.
const LOGIN_TIMEOUT_MS = 15000;
let loginInFlight = false;

function setLoginState(state, message) {
    const form = document.getElementById('login-form');
    const status = document.getElementById('login-status');
    const err = document.getElementById('error-message');
    const busy = state === 'busy';
    form.classList.toggle('login--busy', busy);
    status.classList.toggle('hidden', !busy);
    if (busy) document.getElementById('login-status-text').textContent = message || 'Signing in…';
    err.classList.toggle('hidden', state !== 'error');
    if (state === 'error') err.textContent = message;
}

async function handleGoogleAuthResponse(response) {
    if (loginInFlight) return;
    loginInFlight = true;
    setLoginState('busy', 'Signing in…');

    const ctrl = new AbortController();
    const slowTimer = setTimeout(() => setLoginState('busy', 'Still signing in… the panel is slow to answer.'), 5000);
    const killTimer = setTimeout(() => ctrl.abort(), LOGIN_TIMEOUT_MS);
    const t0 = performance.now();
    try {
        const res = await fetch('/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ credential: response.credential }),
            signal: ctrl.signal
        });
        let data = {};
        try { data = await res.json(); } catch (e) { /* non-JSON error page */ }
        console.log(`[login] /login answered ${res.status} in ${Math.round(performance.now() - t0)} ms`);

        if (res.ok && data.success) {
            localStorage.setItem('loggedIn', 'true');
            localStorage.setItem('userRole', data.role);
            if (data.email) localStorage.setItem('userEmail', data.email.toLowerCase());
            // Show the panel now; settings and live data fill in as they arrive.
            setLoginState('idle');
            document.getElementById('login-form').style.display = 'none';
            document.getElementById('control-panel').style.display = 'block';
            runDashboardInitialization();
            return;
        }
        if (res.status === 403) {
            setLoginState('error', "This Google account isn't on the list. Ask the owner to add it.");
        } else if (res.status === 401 || res.status === 400) {
            setLoginState('error', "Google's sign-in couldn't be checked. Tap the button to try again.");
        } else {
            setLoginState('error', `The panel had a problem signing you in (error ${res.status}). Try again in a moment.`);
        }
    } catch (err) {
        console.warn('[login] request failed:', err);
        setLoginState('error', err.name === 'AbortError'
            ? `No answer from the panel after ${LOGIN_TIMEOUT_MS / 1000} seconds. Check your Wi-Fi or data, then try again.`
            : "Can't reach the panel. Check your Wi-Fi or data, then try again.");
    } finally {
        clearTimeout(slowTimer);
        clearTimeout(killTimer);
        loginInFlight = false;
    }
}


function loadEarthquakeSettings() {
    // Populate sounds dropdown
    fetch('/api/list_sfx')
    .then(r => r.json())
    .then(data => {
        const select = document.getElementById('eq-sound-select');
        if (select && data.status === 'success') {
            select.innerHTML = '';
            data.sounds.forEach(sound => {
                select.innerHTML += `<option value="${sound}">${sound.replace(/[_-]/g, ' ').toUpperCase()}</option>`;
            });
            // Fetch and set stored settings
            return fetch('/api/earthquake/settings');
        }
    })
    .then(r => r ? r.json() : null)
    .then(cfg => {
        if (!cfg) return;
        document.getElementById('eq-sound-select').value = cfg.sound || 'earthquake_siren';
        document.getElementById('eq-duration').value = cfg.duration || 30;
        document.getElementById('eq-volume').value = cfg.volume || 100;
        document.getElementById('eq-vol-display').innerText = (cfg.volume || 100) + '%';
    })
    .catch(err => console.error("Error loading EQ settings:", err));
}

function saveEarthquakeSettings() {
    const payload = {
        sound: document.getElementById('eq-sound-select').value,
        duration: parseInt(document.getElementById('eq-duration').value) || 30,
        volume: parseInt(document.getElementById('eq-volume').value) || 100
    };

    fetch('/api/earthquake/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(data => alert(data.status === 'success' ? '✅ Earthquake Settings Saved' : '❌ Error: ' + data.message))
    .catch(() => alert('❌ Network Error'));
}

function stopEarthquakeAlarm() {
    fetch('/api/stop_earthquake', { method: 'POST' })
    .then(r => r.json())
    .then(data => alert(data.message))
    .catch(() => alert('Network Error'));
}

function testEarthquakeTrigger() {
    fetch('/api/webhook/earthquake', { method: 'POST' })
    .then(r => r.json())
    .then(data => console.log("Test trigger response:", data));
}

function testFireTrigger() {
    if (!confirm('Play the real fire siren now? It lasts about a minute. Use Stop to end it early.')) return;
    fetch('/api/webhook/smoke_alarm', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ room: 'Console UI' })
    })
    .then(r => r.json())
    .then(data => { if (data.status !== 'processing') alert('Siren test did not start: ' + data.message); })
    .catch(() => alert('Network Error'));
}

function pollEmergencyStatus() {
    if (!isTabVisible('alerts-tab')) return;

    fetch('/api/emergency_status')
    .then(r => r.json())
    .then(data => {
        const led = document.getElementById('emergency-led');
        const text = document.getElementById('emergency-text');
        if (data.running) {
            led.className = "w-4 h-4 rounded-full bg-green-500 shadow-[0_0_10px_#22c55e] animate-pulse";
            text.innerText = "ACTIVE / BLARING";
            text.className = "text-xs font-bold text-green-400 uppercase tracking-widest";
        } else {
            led.className = "w-4 h-4 rounded-full bg-red-600 shadow-none";
            text.innerText = "IDLE / STANDBY";
            text.className = "text-xs font-bold text-red-500 uppercase tracking-widest";
        }
    }).catch(err => console.log("Emergency Status Error:", err));
}

// ==========================================
// 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
// ==========================================
const HOTLINE_DATA = {
  police: {
    title: "👮 Police & Security Services",
    subtitle: "GSCPO Headquarters, Citywide Police Stations 1 to 6, & Task Force",
    items: [
        {
        name: "Police Station 4",
        sub: "City Heights / Morales / San Isidro Area",
        numbers: [
          { type: "mobile", raw: "09985987214", label: "0998-598-7214 (Primary Mobile)" },
          { type: "landline", raw: "0835525646", label: "(083) 552-5646 (Direct Desk)" }
        ]
      },
      {
        name: "GSCPO Headquarters",
        sub: "Camp Fermin G. Lira Jr. Main Command (Central HQ)",
        numbers: [
          { type: "mobile", raw: "09985987207", label: "0998-598-7207 (Smart / Tactical)" },
          { type: "mobile", raw: "09277667822", label: "0927-766-7822 (Globe / Admin)" },
          { type: "landline", raw: "0835525573", label: "(083) 552-5573 (Camp Desk Line)" }
        ]
      },
      {
        name: "Police Station 1",
        sub: "Dadiangas Proper / Downtown Commercial Area",
        numbers: [
          { type: "mobile", raw: "09985987211", label: "0998-598-7211 (Station Mobile)" },
          { type: "landline", raw: "0835523521", label: "(083) 552-3521 (Station Landline)" }
        ]
      },
      {
        name: "Police Station 2",
        sub: "Apopong / Baluan / Buayan Area",
        numbers: [
          { type: "mobile", raw: "09985987212", label: "0998-598-7212 (Station Mobile)" },
          { type: "landline", raw: "0835532211", label: "(083) 553-2211 (Station Landline)" }
        ]
      },
      {
        name: "Police Station 3",
        sub: "Siguel / Labangal / Calumpang Area",
        numbers: [
          { type: "mobile", raw: "09985987213", label: "0998-598-7213 (Station Mobile)" },
          { type: "landline", raw: "0835524123", label: "(083) 552-4123 (Station Landline)" }
        ]
      },
      {
        name: "Police Station 5",
        sub: "Lagao / Conel / Buayan Airport Area",
        numbers: [
          { type: "mobile", raw: "09985987215", label: "0998-598-7215 (Station Mobile)" },
          { type: "landline", raw: "0835528234", label: "(083) 552-8234 (Station Landline)" }
        ]
      },
      {
        name: "Police Station 6",
        sub: "Tambler / Upper Labay / Boundary Area",
        numbers: [
          { type: "mobile", raw: "09985987216", label: "0998-598-7216 (Station Mobile)" }
        ]
      },
      {
        name: "Brgy. City Heights Hall",
        sub: "Barangay Desk / Tanod Headquarters",
        numbers: [
          { type: "landline", raw: "0838773807", label: "(083) 877-3807 (Direct Hall)" }
        ]
      },
      {
        name: "Mobile Patrol Unit",
        sub: "Direct Police Quick Response & Dispatch",
        numbers: [
          { type: "landline", raw: "0838220215", label: "(083) 822-0215 (Direct Patrol Desk)" }
        ]
      },
      {
        name: "Joint Task Force GenSan",
        sub: "City Security & Military Command Base",
        numbers: [
          { type: "mobile", raw: "09051443676", label: "0905-144-3676 (Hotline Mobile)" },
          { type: "landline", raw: "0838876018", label: "(083) 887-6018 (Direct Landline)" }
        ]
      }
    ]
  },
  fire: {
    title: "🚒 Fire & Disaster Rescue",
    subtitle: "BFP Main, CDRRMO Ambulance, Fil-Chinese, Delta 9, KCC",
    items: [
      {
        name: "BFP GenSan Main Station",
        sub: "Bureau of Fire Protection",
        numbers: [
          { type: "mobile", raw: "09433415561", label: "0943-341-5561 (Hotline Mobile)" },
          { type: "landline", raw: "0835521160", label: "(083) 552-1160 (Direct Station)" }
        ]
      },
      {
        name: "CDRRMO Rescue & Paramedics",
        sub: "City Disaster Risk Reduction & Ambulance",
        numbers: [
          { type: "mobile", raw: "09434614548", label: "0943-461-4548 (Ambulance Dispatch)" },
          { type: "landline", raw: "0835523939", label: "(083) 552-3939 (Line 1)" },
          { type: "landline", raw: "0835528861", label: "(083) 552-8861 (Line 2)" }
        ]
      },
      {
        name: "Fil-Chinese Volunteer Fire",
        sub: "Volunteer Fire Brigade Command",
        numbers: [
          { type: "landline", raw: "0833011111", label: "(083) 301-1111 (Direct Base)" }
        ]
      },
      {
        name: "Delta 9 Emergency Radio Base",
        sub: "City Radio Network & Incident Command",
        numbers: [
          { type: "mobile", raw: "09988481093", label: "0998-848-1093 (Direct Mobile)" },
          { type: "landline", raw: "0835540474", label: "(083) 554-0474 (Radio Command)" }
        ]
      },
      {
        name: "KCC Volunteer Fire & Rescue",
        sub: "Private Volunteer Fire Unit",
        numbers: [
          { type: "mobile", raw: "09175748410", label: "0917-574-8410 (Mobile Only)" }
        ]
      }
    ]
  },
  hospital: {
    title: "🏥 Hospitals & Medical Facilities",
    subtitle: "St. Elizabeth, Royeca, GenSan Doctors, MMC, Socsargen",
    items: [
        {
        name: "Mindanao Medical Center",
        sub: "Fernandez St., Lagao",
        numbers: [
          { type: "mobile", raw: "09177913052", label: "0917-791-3052 (Information Desk)" },
          { type: "landline", raw: "0835538207", label: "(083) 553-8207 (Trunkline 1)" },
          { type: "landline", raw: "0835549640", label: "(083) 554-9640 (Trunkline 2)" }
        ]
      },
      {
        name: "St. Elizabeth Hospital",
        sub: "National Highway / Corner Santiago Blvd.",
        numbers: [
          { type: "mobile", raw: "09190719004", label: "0919-071-9004 (Direct ER Mobile)" },
          { type: "landline", raw: "0835523162", label: "(083) 552-3162 (Emergency Room)" },
          { type: "landline", raw: "0835526212", label: "(083) 552-6212 (Main Trunkline)" }
        ]
      },
      {
        name: "GenSan Doctors Hospital",
        sub: "W. Leyson St., Dadiangas West",
        numbers: [
          { type: "mobile", raw: "09338217257", label: "0933-821-7257 (Emergency Mobile)" },
          { type: "landline", raw: "0832502777", label: "(083) 250-2777 (Main Trunkline)" },
          { type: "landline", raw: "0835524777", label: "(083) 552-4777 (Alternate Desk)" }
        ]
      },
      {
        name: "Dr. Jorge P. Royeca Hospital",
        sub: "City Public Hospital, Lagao",
        numbers: [
          { type: "mobile", raw: "09123762331", label: "0912-376-2331 (ER Hotline Mobile)" },
          { type: "landline", raw: "0835522811", label: "(083) 552-2811 (Emergency Desk)" },
          { type: "landline", raw: "0835524808", label: "(083) 552-4808 (Hospital Trunk)" }
        ]
      },
      {
        name: "Socsargen County Hospital",
        sub: "Bulaong Extension, Dadiangas North",
        numbers: [
          { type: "mobile", raw: "09326924708", label: "0932-692-4708 (Information Mobile)" },
          { type: "landline", raw: "0835538906", label: "(083) 553-8906 (Direct Line)" }
        ]
      },
      {
        name: "GenSan Medical Center",
        sub: "National Highway, Calumpang",
        numbers: [
          { type: "landline", raw: "0838879898", label: "(083) 887-9898 (Emergency Room)" },
          { type: "landline", raw: "0835528989", label: "(083) 552-8989 (Main Trunkline)" }
        ]
      }
    ]
  },
  utilities: {
    title: "⚡ Utilities & Public Units",
    subtitle: "SOCOTECO II, Water District, Traffic TMU, Coast Guard",
    items: [
      {
        name: "SOCOTECO II",
        sub: "Power Outages, Sparking Lines & Transformer Trouble",
        numbers: [
          { type: "mobile", raw: "09177205365", label: "0917-720-5365 (Globe Trouble Desk)" },
          { type: "mobile", raw: "09124094971", label: "0912-409-4971 (Smart Trouble Desk)" },
          { type: "landline", raw: "0835535848", label: "(083) 553-5848 (Hunting Line 1)" },
          { type: "landline", raw: "0835535849", label: "(083) 553-5849 (Hunting Line 2)" },
          { type: "landline", raw: "0835535850", label: "(083) 553-5850 (Hunting Line 3)" },
          { type: "landline", raw: "0835524322", label: "(083) 552-4322 (Alternate Direct)" }
        ]
      },
      {
        name: "GenSan Water District (GSCWD)",
        sub: "Main Leaks, Low Pressure & Water Interruption",
        numbers: [
          { type: "mobile", raw: "09985307893", label: "0998-530-7893 (Smart Support)" },
          { type: "mobile", raw: "09177049979", label: "0917-704-9979 (Globe Support)" },
          { type: "mobile", raw: "09988485714", label: "0998-848-5714 (Trouble Desk Mobile)" },
          { type: "landline", raw: "0835523824", label: "(083) 552-3824 (Commercial Office)" },
          { type: "landline", raw: "0835534960", label: "(083) 553-4960 (Maintenance Dispatch)" },
          { type: "landline", raw: "0835547231", label: "(083) 554-7231 (Customer Service Trunk)" }
        ]
      },
      {
        name: "Traffic Enforcement Unit (TMU)",
        sub: "Road Accidents, Vehicular Stalls & Towing Operations",
        numbers: [
          { type: "mobile", raw: "09757490019", label: "0975-749-0019 (Traffic Ops Mobile)" },
          { type: "landline", raw: "0838253894", label: "(083) 825-3894 (Direct TMU Base)" }
        ]
      },
      {
        name: "Philippine Coast Guard",
        sub: "Makar Wharf Station / Maritime Rescue Operations",
        numbers: [
          { type: "mobile", raw: "09361461609", label: "0936-146-1609 (Makar Station Primary)" },
          { type: "mobile", raw: "09278228366", label: "0927-822-8366 (Auxiliary Search & Rescue)" }
        ]
      }
    ]
  }
};

function showHotlineDetails(catKey) {
  const data = HOTLINE_DATA[catKey];
  if (!data) return;

  document.getElementById('hotline-detail-title').innerText = data.title;
  document.getElementById('hotline-detail-subtitle').innerText = data.subtitle;
  const listContainer = document.getElementById('hotline-detail-list');
  listContainer.innerHTML = '';

  data.items.forEach((agency, index) => {
    const card = document.createElement('div');
    // Added heavy margin-top divider effect for items after the first one, plus a distinct left border accent
    const topSpacing = index > 0 ? "mt-8 pt-6 border-t-2 border-gray-700/80" : "";
    card.className = `bg-slate-800 p-5 rounded-2xl border border-gray-700 shadow-2xl space-y-4 ${topSpacing} relative overflow-hidden`;

    let numbersHtml = '<div class="space-y-3 mt-3">';
    agency.numbers.forEach(num => {
      const isMobile = num.type === 'mobile';
      const badgeBg = isMobile ? 'bg-amber-500/20 text-amber-300 border-amber-500/40' : 'bg-blue-500/20 text-blue-300 border-blue-500/40';
      const cardBg = isMobile ? 'bg-gray-900 hover:bg-amber-950/40 border-gray-700 hover:border-amber-500/50' : 'bg-gray-900 hover:bg-teal-950/40 border-gray-700 hover:border-teal-500/50';

      let cleanNumber = num.label;
      let descText = agency.sub;

      const parenIndex = num.label.indexOf('(');
      if (parenIndex > 0) {
        cleanNumber = num.label.substring(0, parenIndex).trim();
        descText = num.label.substring(parenIndex).replace(/[()]/g, '').trim();
      } else if (parenIndex === 0) {
        const secondParen = num.label.indexOf('(', 1);
        if (secondParen !== -1) {
          cleanNumber = num.label.substring(0, secondParen).trim();
          descText = num.label.substring(secondParen).replace(/[()]/g, '').trim();
        }
      }

      numbersHtml += `
        <div onclick="confirmDial('${num.raw}', '${agency.name} - ${cleanNumber}')" class="flex flex-col gap-1.5 ${cardBg} p-4 rounded-xl border cursor-pointer active:scale-[0.98] transition-all shadow-md select-none">
          <div class="flex items-center gap-2">
            <span class="text-[9px] font-bold px-2 py-0.5 rounded border uppercase ${badgeBg}">${isMobile ? 'Mobile' : 'Landline'}</span>
            <span class="text-xs font-bold text-gray-300 uppercase tracking-wide truncate">${agency.name}</span>
          </div>
          <div class="text-xs text-teal-300 font-medium pl-0.5 truncate">
            ${descText}
          </div>
          <div class="font-mono text-lg font-bold text-white tracking-wider pl-0.5 mt-0.5">
            ${cleanNumber}
          </div>
        </div>
      `;
    });
    numbersHtml += '</div>';

    card.innerHTML = `
      <div class="absolute top-0 left-0 bottom-0 w-2 bg-teal-500"></div>
      <div class="flex flex-col border-b border-gray-700 pb-3 pl-1">
        <h4 class="font-black text-white text-lg tracking-wide">${agency.name}</h4>
        <span class="text-xs font-semibold text-teal-300 mt-0.5">${agency.sub}</span>
      </div>
      <div class="pl-1">
        ${numbersHtml}
      </div>
    `;
    listContainer.appendChild(card);
  });

  const mainHeader = document.getElementById('hotline-main-header');
  if (mainHeader) mainHeader.classList.add('hidden');

  document.getElementById('hotline-categories-view').classList.add('hidden');
  document.getElementById('hotline-detail-view').classList.remove('hidden');
  
  // Instant top alignment inside the card without disorienting smooth-scroll lag
  window.scrollTo({ top: 0, behavior: 'instant' });
}

function backToHotlineCategories() {
  const mainHeader = document.getElementById('hotline-main-header');
  if (mainHeader) mainHeader.classList.remove('hidden');

  document.getElementById('hotline-detail-view').classList.add('hidden');
  document.getElementById('hotline-categories-view').classList.remove('hidden');
}

function confirmDial(rawNumber, agencyName) {
  if (confirm(`Do you want to call ${agencyName}?\n\nNumber: ${rawNumber}`)) {
    window.location.href = `tel:${rawNumber}`;
  }
}

function triggerMenuNudge() {
    const cue = document.querySelector('.menu-nudge-cue');
    if (!cue) return;
    cue.style.animation = 'none';
    cue.offsetHeight; /* Trigger DOM reflow */
    cue.style.animation = 'menuNudgeHint 1.2s cubic-bezier(0.25, 1, 0.5, 1) 1 normal forwards';
}

function setupMenuNudgeCancellation() {
  const scrollContainer = document.querySelector('#control-panel .overflow-x-auto');
  const animatedElement = document.querySelector('.menu-nudge-cue');

  if (!scrollContainer || !animatedElement) return;

  const killAnimation = () => {
    animatedElement.classList.add('stopped');

    // Clean up event listeners after it has been stopped once
    ['touchstart', 'touchmove', 'scroll', 'pointerdown', 'mousedown', 'wheel'].forEach(evt => {
      scrollContainer.removeEventListener(evt, killAnimation);
    });
  };

  // Listen to all touch, drag, and native scroll movements
  ['touchstart', 'touchmove', 'scroll', 'pointerdown', 'mousedown', 'wheel'].forEach(evt => {
    scrollContainer.addEventListener(evt, killAnimation, { passive: true });
  });
}

function setupSwipeTabNavigation() {
  window.navigateTabs = navigateTabs;
  let touchStartX = 0;
  let touchStartY = 0;
  let touchEndX = 0;
  let touchEndY = 0;

  const minSwipeDistance = 60;
  const maxPerpendicularDistance = 80;

  function navigateTabs(direction) {
    const visibleButtons = Array.from(document.querySelectorAll('.tab-link'))
      .filter(btn => btn.style.display !== 'none' && !btn.classList.contains('hidden'));

    if (visibleButtons.length <= 1) return;

    const cctvModal = document.getElementById('cctv-tab');
    const isCctvOpen = cctvModal && !cctvModal.classList.contains('hidden');

    let activeIndex = visibleButtons.findIndex(btn => btn.classList.contains('active') || btn.classList.contains('bg-teal-500'));

    // If currently inside full-screen CCTV, anchor index to the CCTV tab button
    if (isCctvOpen) {
      const cctvIndex = visibleButtons.findIndex(btn => (btn.getAttribute('onclick') || '').includes('cctv-tab'));
      if (cctvIndex !== -1) activeIndex = cctvIndex;
    }

    if (activeIndex === -1) return;

    const targetIndex = direction === 'next'
      ? (activeIndex + 1) % visibleButtons.length
      : (activeIndex - 1 + visibleButtons.length) % visibleButtons.length;

    const targetBtn = visibleButtons[targetIndex];
    const isTargetCctv = (targetBtn.getAttribute('onclick') || '').includes('cctv-tab');

    // Cleanly tear down active CCTV stream if moving away from it
    if (isCctvOpen && !isTargetCctv && typeof closeCctvModal === 'function') {
      closeCctvModal();
    }

    targetBtn.click();
    targetBtn.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });

    // Directional slide animation
    const activeTab = document.querySelector('.tab:not(.hidden)');
    if (activeTab) {
      activeTab.classList.remove('slide-in-right', 'slide-in-left');
      void activeTab.offsetWidth; // Force reflow
      activeTab.classList.add(direction === 'next' ? 'slide-in-right' : 'slide-in-left');
    }
  }

  // Touch Swipe Handlers (Huawei/EMUI edge-safe with live touchmove tracking)
  let touchMoved = false;

  // Sideways drags look around the picture, not between tabs, when the page is
  // pinch-zoomed or a single camera is open.
  const isZoomed = () => !!window.visualViewport && window.visualViewport.scale > 1.05;
  const swipeBlocked = () => isZoomed()
    || !!document.querySelector('#cctv-tab:not(.hidden) .cctv-card.is-fullscreen');

  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', () => {
      document.documentElement.classList.toggle('is-zoomed', isZoomed());
    });
  }

  window.addEventListener('touchstart', (e) => {
    // A second finger makes it a pinch: forget the swipe the first finger started.
    if (!e.touches || e.touches.length !== 1 || swipeBlocked()) {
      touchStartX = 0;
      return;
    }
    // The tab strip (.lines) scrolls sideways itself; a swipe there must not switch tabs.
    if (e.target.closest('.lines, .overflow-x-auto, input, textarea, select, canvas, iframe, #nav-arrow-left, #nav-arrow-right')) return;

    const t = e.touches[0];
    const screenW = window.innerWidth;
    // Exclude outer 20px edge margins to avoid OS back/switch gestures
    if (t.clientX < 20 || t.clientX > screenW - 20) {
      touchStartX = 0;
      return;
    }

    touchStartX = t.clientX;
    touchStartY = t.clientY;
    touchEndX = t.clientX;
    touchEndY = t.clientY;
    touchMoved = false;
  }, { passive: true });

  window.addEventListener('touchmove', (e) => {
    if (!touchStartX || !e.touches || e.touches.length !== 1) return;
    const t = e.touches[0];
    touchEndX = t.clientX;
    touchEndY = t.clientY;
    touchMoved = true;
  }, { passive: true });

  window.addEventListener('touchend', (e) => {
    if (!touchStartX || !touchMoved || swipeBlocked()) {
      touchStartX = 0;
      return;
    }

    const diffX = touchEndX - touchStartX;
    const diffY = touchEndY - touchStartY;
    const absX = Math.abs(diffX);
    const absY = Math.abs(diffY);

    touchStartX = 0;
    touchMoved = false;

    // Trigger if horizontal movement is at least 35px and dominates vertical movement
    if (absX >= 35 && absX > absY * 1.1) {
      navigateTabs(diffX < 0 ? 'next' : 'prev');
    }
  }, { passive: true });

  // Arrow Key Left / Right Support
  document.addEventListener('keydown', (e) => {
    if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
    if (e.key === 'ArrowRight') navigateTabs('next');
    if (e.key === 'ArrowLeft') navigateTabs('prev');
  });
}

// Jellyfin Quick Connect (the app setup window lives in app_setup.js)
function submitTvQuickConnect() {
  const input = document.getElementById('tv-quick-code');
  const statusEl = document.getElementById('tv-connect-status');
  const code = (input.value || '').trim().toUpperCase();
  const email = (localStorage.getItem('userEmail') || '').toLowerCase().trim();

  if (code.length !== 6) {
    statusEl.className = "text-xs mt-2 text-center font-semibold text-amber-400";
    statusEl.innerText = "Please enter the full 6-character code from your TV.";
    statusEl.classList.remove('hidden');
    return;
  }

  statusEl.className = "text-xs mt-2 text-center font-semibold text-gray-400 animate-pulse";
  statusEl.innerText = "Authorizing TV device...";
  statusEl.classList.remove('hidden');

  fetch('/api/jellyfin/quick_connect', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code: code, email: email })
  })
  .then(r => r.json())
  .then(data => {
    if (data.status === 'success') {
      statusEl.className = "text-xs mt-2 text-center font-bold text-green-400";
      statusEl.innerText = `✅ ${data.message}`;
      input.value = '';
    } else {
      statusEl.className = "text-xs mt-2 text-center font-bold text-red-400";
      statusEl.innerText = `❌ ${data.message}`;
    }
  })
  .catch(() => {
    statusEl.className = "text-xs mt-2 text-center font-bold text-red-400";
    statusEl.innerText = "❌ Network error connecting to server.";
  });
}

function initSwipeHint() {
  const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) || window.innerWidth < 640;
  if (!isMobile) return;

  const hint = document.getElementById('swipe-hint-overlay');
  if (!hint) return;

  // Show immediately on every page refresh after brief 300ms render window
  setTimeout(() => {
    hint.classList.remove('hidden');
    requestAnimationFrame(() => {
      hint.classList.remove('opacity-0', '-translate-y-2');
      hint.classList.add('opacity-100', 'translate-y-0');
    });
  }, 300);

  // Auto-dismiss smoothly after 4 seconds
  setTimeout(() => {
    dismissSwipeHint();
  }, 4000);
}

function dismissSwipeHint() {
  const hint = document.getElementById('swipe-hint-overlay');
  if (!hint || hint.classList.contains('hidden')) return;

  hint.classList.remove('opacity-100', 'translate-y-0');
  hint.classList.add('opacity-0', '-translate-y-2');

  setTimeout(() => {
    hint.classList.add('hidden');
  }, 500);
}

// Fire on document ready
document.addEventListener('DOMContentLoaded', () => {
  initSwipeHint();
});


// ==============================================================================
// 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
// ==============================================================================

let cam3dPollInterval = null;

function initCam3dTab() {
    const streamImg = document.getElementById('cam3d-live-stream');
    const placeholder = document.getElementById('cam3d-stream-placeholder');
    
    if (streamImg) {
        streamImg.src = '/api/camera/stream';
        streamImg.onload = () => {
            if (placeholder) placeholder.classList.add('hidden');
            const dot = document.getElementById('cam3d-rec-dot');
            const text = document.getElementById('cam3d-rec-text');
            if (dot && text && !text.innerText.includes('RECORDING')) {
                dot.className = "w-3 h-3 rounded-full bg-emerald-500";
                text.innerText = "LIVE / IDLE";
                text.className = "text-xs font-mono font-bold text-emerald-400 tracking-wider";
            }
        };
        streamImg.onerror = () => { if (placeholder) placeholder.classList.remove('hidden'); };
    }

    checkCam3dStatus();
    if (!cam3dPollInterval) {
        cam3dPollInterval = setInterval(checkCam3dStatus, 4000);
    }
}

function teardownCam3dTab() {
    const streamImg = document.getElementById('cam3d-live-stream');
    const placeholder = document.getElementById('cam3d-stream-placeholder');
    if (streamImg) {
        streamImg.src = '';
    }
    if (placeholder) placeholder.classList.remove('hidden');
    if (cam3dPollInterval) {
        clearInterval(cam3dPollInterval);
        cam3dPollInterval = null;
    }
}

async function checkCam3dStatus() {
    if (!isTabVisible('printers-tab') && !isTabVisible('cam3d-tab')) return;
    try {
        const res = await fetch('/api/camera/timelapse_status');
        const data = await res.json();
        
        const dot = document.getElementById('cam3d-rec-dot');
        const text = document.getElementById('cam3d-rec-text');
        const frameSpan = document.getElementById('cam3d-frame-count');
        const btnStart = document.getElementById('btn-cam3d-start');
        const btnStop = document.getElementById('btn-cam3d-stop');
        const timerBadge = document.getElementById('cam3d-timer-badge');
        const countdownSpan = document.getElementById('cam3d-countdown-display');

        if (data.recording) {
            dot.className = "w-3 h-3 rounded-full bg-red-500 animate-ping";
            text.innerText = "RECORDING (1080P)";
            text.className = "text-xs font-mono font-bold text-red-400 tracking-wider";
            frameSpan.classList.remove('hidden');
            frameSpan.innerText = `(${data.frames_captured} frames)`;
            if (btnStart) btnStart.disabled = true;
            if (btnStop) btnStop.disabled = false;

            if (data.remaining_seconds > 0) {
                const hrs = Math.floor(data.remaining_seconds / 3600);
                const mins = Math.floor((data.remaining_seconds % 3600) / 60);
                const secs = data.remaining_seconds % 60;
                countdownSpan.innerText = `${hrs}h ${mins}m ${secs}s`;
                timerBadge.classList.remove('hidden');
            } else {
                timerBadge.classList.add('hidden');
            }
        } else {
            dot.className = "w-3 h-3 rounded-full bg-emerald-500";
            text.innerText = "LIVE / IDLE";
            text.className = "text-xs font-mono font-bold text-emerald-400 tracking-wider";
            frameSpan.classList.add('hidden');
            timerBadge.classList.add('hidden');
            if (btnStart) btnStart.disabled = false;
            if (btnStop) btnStop.disabled = true;
        }

        renderVideoList(data.videos || []);
    } catch (e) {
        console.error("Camera status check failed", e);
    }
}

async function triggerCam3dTimelapse(action) {
    const btn = document.getElementById(`btn-cam3d-${action}`);
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerText = "Processing...";

    let durationSec = 0;
    if (action === 'start') {
        const hrs = parseInt(document.getElementById('cam3d-input-hours').value || 0);
        const mins = parseInt(document.getElementById('cam3d-input-mins').value || 0);
        durationSec = (hrs * 3600) + (mins * 60);
    }

    try {
        const res = await fetch('/api/camera/timelapse', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: action, duration: durationSec })
        });
        const data = await res.json();
        alert(data.message || 'Command sent');
        setTimeout(checkCam3dStatus, 1500);
    } catch (err) {
        alert("Action failed: " + err);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function renderVideoList(videos) {
    const tbody = document.getElementById('cam3d-video-list');
    if (!tbody) return;

    if (videos.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" class="p-4 text-center text-gray-500 italic">No timelapses rendered yet.</td></tr>`;
        return;
    }

    tbody.innerHTML = videos.map(v => `
        <tr class="hover:bg-gray-800/50 transition-colors">
            <td class="p-2 text-center">
                <input type="checkbox" value="${v.name}" class="video-checkbox accent-indigo-500">
            </td>
            <td class="p-2 font-bold text-indigo-300 truncate max-w-xs">${v.name}</td>
            <td class="p-2 text-gray-400">${v.date}</td>
            <td class="p-2 text-gray-300">${v.size}</td>
            <td class="p-2 text-center">
                <a href="/api/camera/download/${v.name}" download class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-[11px] px-3 py-1 rounded transition-colors inline-block">
                    ⬇️ Download
                </a>
            </td>
        </tr>
    `).join('');
}

function toggleSelectAllVideos(checked) {
    document.querySelectorAll('.video-checkbox').forEach(cb => cb.checked = checked);
}

async function deleteSelectedVideos() {
    const selected = Array.from(document.querySelectorAll('.video-checkbox:checked')).map(cb => cb.value);
    if (selected.length === 0) {
        alert("Please select at least one video to delete.");
        return;
    }

    if (!confirm(`Permanently delete ${selected.length} video(s)?`)) return;

    try {
        const res = await fetch('/api/camera/delete', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ files: selected })
        });
        const data = await res.json();
        alert(data.message || "Done");
        checkCam3dStatus();
    } catch (e) {
        alert("Delete failed: " + e);
    }
}



// =====================================================================
// 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
// =====================================================================
let printerPollInterval = null;

function initPrinterTelemetry() {
  fetchPrinterStatus();
  if (!printerPollInterval) {
    printerPollInterval = setInterval(fetchPrinterStatus, 3500);
  }
}

async function togglePrinterMonitoring() {
  const masterToggle = document.getElementById('master-printer-monitor-toggle');
  try {
    const res = await fetch('/api/printers/toggle-monitoring', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enable: masterToggle.checked })
    });
    fetchPrinterStatus();
  } catch (err) {
    console.error('[PrinterTelemetry] Toggle error:', err);
  }
}

async function powerOffPrinter(printerKey) {
    const pId = printerKey.replace('_', '-');
    const btn = document.getElementById(`btn-poweroff-${pId}`);
    if (!btn || btn.disabled) return;
    const label = printerKey === 'snapmaker_u1' ? 'Snapmaker U1' : 'Elegoo CC2';
    if (!confirm(`Turn OFF power switch for ${label}?`)) return;
    btn.disabled = true;
    btn.dataset.turningOffUntil = String(Date.now() + 15000);
    btn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-700 text-gray-300 border border-gray-600 cursor-not-allowed opacity-70 animate-pulse";
    btn.textContent = "⏳ Turning Off...";
    fetch('/api/printers/power-off', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ printer_key: printerKey })
    })
    .then(r => r.json())
    .then(res => {
        if (!res.success) {
            btn.dataset.turningOffUntil = '0';
            alert(res.error || "Failed to turn off printer switch.");
        }
        setTimeout(fetchPrinterStatus, 1000);
    })
    .catch(() => {
        btn.dataset.turningOffUntil = '0';
        alert("Network error sending power-off command.");
    });
}

async function powerOnPrinter(printerKey) {
    const pId = printerKey.replace('_', '-');
    const btn = document.getElementById(`btn-poweron-${pId}`);
    if (btn) {
        btn.disabled = true;
        btn.dataset.bootingUntil = String(Date.now() + 90000);
        btn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-700 text-gray-300 border border-gray-600 cursor-not-allowed opacity-70 animate-pulse";
        btn.textContent = "⏳ Turning On...";
    }
    fetch('/api/printers/power-on', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ printer_key: printerKey })
    })
    .then(r => r.json())
    .then(res => {
        if (!res.success) {
            if (btn) {
                btn.dataset.bootingUntil = '0';
                btn.disabled = false;
                btn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-red-600 text-white transition-all cursor-pointer";
                btn.textContent = "❌ Failed";
            }
            alert(res.error || "Failed to turn on printer switch.");
        } else if (btn) {
            btn.textContent = "⏳ Booting...";
        }
    })
    .catch(err => {
        if (btn) {
            btn.dataset.bootingUntil = '0';
            btn.disabled = false;
            btn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-emerald-600 hover:bg-emerald-500 text-white transition-all cursor-pointer";
            btn.textContent = "⚡ Turn On";
        }
        console.error("Power-on error:", err);
    });
}


// ==========================================
// 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
// ==========================================
function populatePrinterDropdownsFromCctvCache() {
    ['snapmaker-u1', 'elegoo-cc2'].forEach(pId => {
        const el = document.getElementById(`rule-tuya-${pId}`);
        if (!el) return;
        const curVal = el.value;

        if (typeof cachedTuyaOptionsHtml !== 'undefined' && cachedTuyaOptionsHtml.length > 50) {
            el.innerHTML = cachedTuyaOptionsHtml;
            if (curVal) el.value = curVal;
        } else {
            getTuyaDevices()
                .then(devices => {
                    let options = '<option value="">-- Choose Mapped Switch --</option>';
                    const activeDevices = devices.filter(d => d.ip && d.ip.trim() !== '');
                    activeDevices.forEach(d => {
                        if (d.mapping && typeof d.mapping === 'object') {
                            Object.entries(d.mapping).forEach(([dp, info]) => {
                                if (info && info.type === 'Boolean') {
                                    const combinedKey = `${d.id}_${dp}`;
                                    options += `<option value="${combinedKey}">${d.name} (Switch ${dp})</option>`;
                                }
                            });
                        }
                    });
                    cachedTuyaOptionsHtml = options;
                    el.innerHTML = options;
                    if (curVal) el.value = curVal;
                    fetchPrinterStatus();
                })
                .catch(err => console.error("Printers Tuya fetch error:", err));
        }
    });
}

function fetchPrinterStatus() {
    if (!isTabVisible('printers-tab')) return;

    fetch('/api/printers/status')
        .then(res => res.json())
        .then(data => {
            const printers = data.printers || {};
            const rules = data.shutdown_rules || data.rules || {};
            window.renderObicoPower?.(data.obico);

            // Snapmaker U1
            const u1 = printers.snapmaker_u1 || {};
            const bU1 = document.getElementById('badge-snapmaker-u1');
            if (bU1) {
                bU1.innerText = u1.online ? (u1.state || 'Online') : 'Offline';
                bU1.className = `px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${u1.online ? 'bg-emerald-600 text-white' : 'bg-gray-700 text-gray-300'}`;
            }
            if (document.getElementById('state-snapmaker-u1')) document.getElementById('state-snapmaker-u1').innerText = u1.state || '--';
            if (document.getElementById('temp-ext-snapmaker-u1')) document.getElementById('temp-ext-snapmaker-u1').innerText = (u1.extruder_temp ?? '--') + '°C';
            if (document.getElementById('temp-bed-snapmaker-u1')) document.getElementById('temp-bed-snapmaker-u1').innerText = (u1.bed_temp ?? '--') + '°C';
            if (document.getElementById('prog-snapmaker-u1')) document.getElementById('prog-snapmaker-u1').innerText = (u1.progress ?? 0) + '%';
            if (document.getElementById('progbar-snapmaker-u1')) document.getElementById('progbar-snapmaker-u1').style.width = (u1.progress ?? 0) + '%';

            const th = u1.toolheads || {};
            ['0', '1', '2', '3'].forEach(idx => {
                const el = document.getElementById(`temp-t${idx}-snapmaker-u1`);
                if (el) {
                    const item = th[`T${idx}`] || th[`extruder${idx}`] || th[idx];
                    const val = typeof item === 'object' && item !== null ? item.temp : item;
                    el.innerText = (val !== undefined && val !== null && !isNaN(val)) ? `${parseFloat(val).toFixed(0)}°C` : '--°C';
                }
            });

            // Elegoo CC2
            const cc2 = printers.elegoo_cc2 || {};
            const bCc2 = document.getElementById('badge-elegoo-cc2');
            if (bCc2) {
                bCc2.innerText = cc2.online ? (cc2.state || 'Online') : 'Offline';
                bCc2.className = `px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${cc2.online ? 'bg-emerald-600 text-white' : 'bg-gray-700 text-gray-300'}`;
            }
            if (document.getElementById('state-elegoo-cc2')) document.getElementById('state-elegoo-cc2').innerText = cc2.state || '--';
            if (document.getElementById('temp-ext-elegoo-cc2')) document.getElementById('temp-ext-elegoo-cc2').innerText = (cc2.extruder_temp ?? '--') + '°C';
            if (document.getElementById('temp-bed-elegoo-cc2')) document.getElementById('temp-bed-elegoo-cc2').innerText = (cc2.bed_temp ?? '--') + '°C';
            if (document.getElementById('prog-elegoo-cc2')) document.getElementById('prog-elegoo-cc2').innerText = (cc2.progress ?? 0) + '%';
            if (document.getElementById('progbar-elegoo-cc2')) document.getElementById('progbar-elegoo-cc2').style.width = (cc2.progress ?? 0) + '%';
            if (document.getElementById('ptime-elegoo-cc2')) document.getElementById('ptime-elegoo-cc2').innerText = cc2.print_time || '--';
            if (document.getElementById('tleft-elegoo-cc2')) document.getElementById('tleft-elegoo-cc2').innerText = cc2.time_left || '--';
            if (document.getElementById('estfin-elegoo-cc2')) document.getElementById('estfin-elegoo-cc2').innerText = cc2.est_finish || '--';
            if (document.getElementById('ptime-snapmaker-u1')) document.getElementById('ptime-snapmaker-u1').innerText = u1.print_time || '--';
            if (document.getElementById('tleft-snapmaker-u1')) document.getElementById('tleft-snapmaker-u1').innerText = u1.time_left || '--';
            if (document.getElementById('estfin-snapmaker-u1')) document.getElementById('estfin-snapmaker-u1').innerText = u1.est_finish || '--';

            ['snapmaker_u1', 'elegoo_cc2'].forEach(key => {
                const pId = key.replace('_', '-');
                const pObj = printers[key] || {};
                const rObj = rules[key] || {};
                const btnOn = document.getElementById(`btn-poweron-${pId}`);
                if (!btnOn) return;
                const hasDevice = !!(rObj.tuya_device_id || rObj.device_id);
                const bootingUntil = Number(btnOn.dataset.bootingUntil || 0);
                if (pObj.online) {
                    btnOn.dataset.bootingUntil = '0';
                    btnOn.disabled = true;
                    btnOn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-700 text-gray-400 border border-gray-600 cursor-not-allowed opacity-60";
                    btnOn.textContent = "⚡ Powered On";
                } else if (Date.now() < bootingUntil) {
                    btnOn.disabled = true;
                    btnOn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-700 text-gray-300 border border-gray-600 cursor-not-allowed opacity-70 animate-pulse";
                    btnOn.textContent = "⏳ Booting...";
                } else if (!hasDevice) {
                    btnOn.disabled = true;
                    btnOn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-800 text-gray-500 border border-gray-700 cursor-not-allowed opacity-60";
                    btnOn.textContent = "⚡ No Switch";
                } else {
                    btnOn.disabled = false;
                    btnOn.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-emerald-600 hover:bg-emerald-500 active:bg-emerald-700 text-white shadow transition-all cursor-pointer";
                    btnOn.textContent = "⚡ Turn On";
                }

                const btnOff = document.getElementById(`btn-poweroff-${pId}`);
                if (btnOff) {
                    const stLower = String(pObj.state || '').toLowerCase();
                    const thObj = pObj.toolheads || {};
                    const thList = Object.values(thObj);
                    const maxExt = thList.length
                        ? Math.max(...thList.map(t => Number(t.temp || 0)), 0)
                        : Number(pObj.extruder_temp || 0);
                    const maxTarget = thList.length
                        ? Math.max(...thList.map(t => Number(t.target || 0)), 0)
                        : Number(pObj.extruder_target || 0);
                    const isBusyOrHot = ['printing', 'paused', 'busy'].includes(stLower) || maxTarget > 0 || maxExt > 65;
                    const turningOffUntil = Number(btnOff.dataset.turningOffUntil || 0);

                    if (!hasDevice) {
                        btnOff.disabled = true;
                        btnOff.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-800 text-gray-500 border border-gray-700 cursor-not-allowed opacity-60";
                        btnOff.textContent = "⏻ No Switch";
                    } else if (!pObj.online) {
                        btnOff.dataset.turningOffUntil = '0';
                        btnOff.disabled = true;
                        btnOff.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-800 text-gray-500 border border-gray-700 cursor-not-allowed opacity-60";
                        btnOff.textContent = "⏻ Off";
                    } else if (Date.now() < turningOffUntil) {
                        btnOff.disabled = true;
                        btnOff.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-700 text-gray-300 border border-gray-600 cursor-not-allowed opacity-70 animate-pulse";
                        btnOff.textContent = "⏳ Turning Off...";
                    } else if (isBusyOrHot) {
                        btnOff.disabled = true;
                        btnOff.title = `Locked while ${stLower || 'busy'} (${Math.round(maxExt)}°C)`;
                        btnOff.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-gray-800 text-amber-400/70 border border-amber-500/30 cursor-not-allowed opacity-70";
                        btnOff.textContent = "🔒 Busy";
                    } else {
                        btnOff.disabled = false;
                        btnOff.title = "Safely turn off printer power switch";
                        btnOff.className = "px-2.5 py-1 rounded-md text-[11px] font-bold bg-red-600 hover:bg-red-500 active:bg-red-700 text-white shadow transition-all cursor-pointer";
                        btnOff.textContent = "⏻ Turn Off";
                    }
                }
            });

            const u1Sel = document.getElementById('rule-tuya-snapmaker-u1');
            if (u1Sel && u1Sel.options.length <= 1) {
                populatePrinterDropdownsFromCctvCache();
            }

            // Sync saved rules to inputs without stealing user focus
            ['snapmaker_u1', 'elegoo_cc2'].forEach(key => {
                const r = rules[key];
                if (!r) return;
                const pId = key.replace('_', '-');
                const enEl = document.getElementById(`rule-enable-${pId}`);
                const devEl = document.getElementById(`rule-tuya-${pId}`);
                const tempEl = document.getElementById(`rule-temp-${pId}`);
                const delEl = document.getElementById(`rule-delay-${pId}`);

                if (enEl && !enEl.matches(':focus')) enEl.checked = !!r.enabled;
                if (devEl && !devEl.matches(':focus') && devEl.options.length > 1 && r.device_id) devEl.value = r.device_id;
                if (tempEl && !tempEl.matches(':focus')) tempEl.value = r.temp_threshold ?? 50;
                if (delEl && !delEl.matches(':focus')) delEl.value = r.offset_minutes ?? r.delay_minutes ?? 5;

                const statusEl = document.getElementById(`rule-status-${pId}`);
                if (statusEl) {
                    const pObj = (data.printers || {})[key] || {};
                    const stLow = String(pObj.state || '').toLowerCase();
                    if (!r.enabled || !r.tuya_device_id) {
                        statusEl.className = "mt-2 p-2 rounded-lg bg-gray-900/90 border border-gray-700 text-center text-[11px] font-mono text-gray-500";
                        statusEl.textContent = "⚪ Interlock Off";
                    } else if (r.shutdown_scheduled_at) {
                        const remSec = Math.max(0, Math.floor(Number(r.shutdown_scheduled_at) - (Date.now() / 1000)));
                        const mm = String(Math.floor(remSec / 60)).padStart(2, '0');
                        const ss = String(remSec % 60).padStart(2, '0');
                        statusEl.className = "mt-2 p-2 rounded-lg bg-amber-950/80 border border-amber-500/60 text-center text-[11px] font-mono font-bold text-amber-300 animate-pulse";
                        statusEl.textContent = `⏳ Shutdown Armed: ${mm}:${ss} remaining`;
                    } else if (['printing', 'paused', 'busy'].includes(stLow)) {
                        statusEl.className = "mt-2 p-2 rounded-lg bg-emerald-950/70 border border-emerald-500/40 text-center text-[11px] font-mono text-emerald-300";
                        statusEl.textContent = `🖨️ Printing — Will auto-off after cooldown (≤${r.temp_threshold ?? 45}°C)`;
                    } else if (r.saw_active_print) {
                        statusEl.className = "mt-2 p-2 rounded-lg bg-sky-950/70 border border-sky-500/40 text-center text-[11px] font-mono text-sky-300";
                        statusEl.textContent = `🌡️ Print Finished — Cooling to ≤${r.temp_threshold ?? 45}°C before timer starts`;
                    } else {
                        statusEl.className = "mt-2 p-2 rounded-lg bg-gray-900/90 border border-teal-500/30 text-center text-[11px] font-mono text-teal-300";
                        statusEl.textContent = "🛡️ Armed — Waiting for active print session";
                    }
                }
            });
        })
        .catch(err => {
            console.error("Printer poll error:", err);
            window.renderObicoPower?.(null);
        });
}

function savePrinterRule(printerKey) {
    const pId = printerKey.replace('_', '-');
    const btn = document.getElementById(`btn-save-${pId}`);
    const originalText = btn ? btn.innerHTML : '';
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span>⏳ Saving...</span>';
    }

    const enabled = document.getElementById(`rule-enable-${pId}`)?.checked || false;
    const device_id = document.getElementById(`rule-tuya-${pId}`)?.value || '';
    const temp_threshold = parseFloat(document.getElementById(`rule-temp-${pId}`)?.value || '50');
    const delay_minutes = parseInt(document.getElementById(`rule-delay-${pId}`)?.value || '5', 10);

    fetch('/api/printers/rules', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            printer_key: printerKey,
            rule: { enabled, device_id, temp_threshold, delay_minutes }
        })
    })
    .then(r => r.json())
    .then(res => {
        if (btn) {
            if (res.success) {
                btn.classList.remove('bg-emerald-600', 'hover:bg-emerald-500');
                btn.classList.add('bg-teal-500');
                btn.innerHTML = '<span>✅ Saved!</span>';
                setTimeout(() => {
                    btn.classList.remove('bg-teal-500');
                    btn.classList.add('bg-emerald-600', 'hover:bg-emerald-500');
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2000);
            } else {
                btn.classList.add('bg-red-600');
                btn.innerHTML = '<span>❌ ' + (res.error || 'Failed') + '</span>';
                setTimeout(() => {
                    btn.classList.remove('bg-red-600');
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2500);
            }
        }
    })
    .catch(err => {
        console.error("Save printer rule error:", err);
        if (btn) {
            btn.innerHTML = '<span>❌ Error</span>';
            setTimeout(() => { btn.innerHTML = originalText; btn.disabled = false; }, 2000);
        }
    });
}

// Hook into showTab
if (typeof showTab === 'function') {
    const origShowTab = showTab;
    showTab = function(tabId) {
        if (tabId !== 'cctv-tab') {
            parkCctvStreams(false);
            if (typeof stopCctvAlarmPolling === 'function') stopCctvAlarmPolling();
            const cctvTab = document.getElementById('cctv-tab');
            if (cctvTab) cctvTab.classList.add('hidden');
        }
        origShowTab(tabId);
        if (tabId === 'printers-tab') {
            populatePrinterDropdownsFromCctvCache();
            initPrinterTelemetry();
        }
    };
}

// ==========================================
// URL Hash Tab Router & Refresh Persistence
// ==========================================
function initHashTabRouter() {
    const cp = document.getElementById('control-panel');
    if (!cp || window.getComputedStyle(cp).display === 'none') return;
    const role = localStorage.getItem('userRole') || 'member';
    const rawHash = getRequestedHashTab(role, currentAppSettings && currentAppSettings.member_tabs);
    if (rawHash && typeof showTab === 'function') {
        showTab(rawHash, false);
    }
}

window.addEventListener('hashchange', () => {
    const parsed = _parseHashAndCam();
    pendingHashTab = parsed.tab;
    if (parsed.cam) pendingFocusCam = parsed.cam;
    initHashTabRouter();
});


// ==========================================
// James Watt Ideal Diode Discharge Control
// ==========================================
function updateJwDischargeBadge(isDischarging) {
    const badge = document.getElementById('jw-discharge-badge');
    if (!badge) return;
    if (isDischarging) {
        badge.textContent = 'DISCHARGING (AC BREAKER OFF)';
        badge.className = 'px-2.5 py-1 rounded text-xs font-mono bg-amber-500/20 text-amber-300 border border-amber-500/40 animate-pulse';
    } else {
        badge.textContent = 'IDLE (AC BREAKER ON)';
        badge.className = 'px-2.5 py-1 rounded text-xs font-mono bg-gray-800 text-gray-400';
    }
}

function initJwDischargeUI() {
    const sel = document.getElementById('jw-discharge-switch');
    const socInp = document.getElementById('jw-discharge-soc');
    if (!sel) return;

    Promise.all([
        getTuyaDevices().catch(() => []),
        fetch('/jw/settings').then(r => r.json()).catch(() => ({}))
    ]).then(([devices, settings]) => {
        sel.innerHTML = '<option value="">-- Choose Tuya Smart Switch --</option>';
        devices.filter(d => d.ip && d.ip.trim() !== '').forEach(d => {
            Object.entries(d.mapping || {}).filter(([dp, info]) => info.type === 'Boolean').forEach(([dp, info]) => {
                const label = (info.code || dp).replace('switch_', '');
                sel.innerHTML += `<option value="${d.id}_${dp}">${d.name} — Switch ${label}</option>`;
            });
        });
        if (settings.discharge_switch) sel.value = settings.discharge_switch;
        if (socInp && settings.discharge_target_soc !== undefined) socInp.value = settings.discharge_target_soc;
        updateJwDischargeBadge(Boolean(settings.is_discharging));
    });
}

function saveJwDischargeConfig() {
    const sw = document.getElementById('jw-discharge-switch')?.value || '';
    const soc = parseInt(document.getElementById('jw-discharge-soc')?.value || '50', 10);
    fetch('/jw/discharge', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ action: 'save', discharge_switch: sw, discharge_target_soc: soc })
    }).catch(err => console.error('Discharge save error:', err));
}

function jwDischargeAction(act) {
    const sw = document.getElementById('jw-discharge-switch')?.value || '';
    const soc = parseInt(document.getElementById('jw-discharge-soc')?.value || '50', 10);
    if (!sw) {
        alert('Please select a Tuya smart switch first.');
        return;
    }
    fetch('/jw/discharge', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ action: act, discharge_switch: sw, discharge_target_soc: soc })
    })
    .then(r => r.json())
    .then(data => {
        if (data.status === 'success') {
            updateJwDischargeBadge(Boolean(data.is_discharging));
        } else {
            alert(data.message || 'Failed to toggle discharge switch.');
        }
    })
    .catch(() => alert('Could not reach the server.'));
}

window.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        if (!isTabVisible('cctv-tab')) initJwDischargeUI();
    }, 600);
    setInterval(() => {
        const jwTab = document.getElementById('james-watt-tab');
        if (jwTab && !jwTab.classList.contains('hidden') && !document.hidden) {
            fetch('/jw/settings').then(r => r.json()).then(d => updateJwDischargeBadge(Boolean(d.is_discharging))).catch(() => {});
        }
    }, 5000);
});


function changeCctvStreamMode(mode) {
    localStorage.setItem('cctvStreamMode_v7', mode);
    renderCctvFrames();
    document.querySelectorAll('#dynamic-cctv-grid video').forEach(v => {
        v.muted = true;
        v.play().catch(() => {});
    });
}


function forceAutoplayCctvIframe(iframe) {
    try {
        const doc = iframe.contentDocument || iframe.contentWindow.document;
        if (!doc) return;
        const kickVideo = (v) => {
            if (!v) return;
            v.muted = true;
            v.defaultMuted = true;
            v.setAttribute('muted', '');
            v.setAttribute('playsinline', '');
            v.setAttribute('webkit-playsinline', '');
            v.playsInline = true;
            v.controls = false;
            v.play().catch(() => {});
        };
        doc.querySelectorAll('video').forEach(kickVideo);
        const obs = new MutationObserver(() => {
            doc.querySelectorAll('video').forEach(kickVideo);
        });
        obs.observe(doc.body, { childList: true, subtree: true });
        setTimeout(() => obs.disconnect(), 10000);
    } catch (e) {}
}


// attachCctvHls lives in static/js/cctv-player.js (per-tile watchdog + retries).


// =====================================================================
// 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER
// =====================================================================
const printerCamTimers = {};

function togglePrinterCamera(pId) {
  const toggle = document.getElementById(`cam-toggle-${pId}`);
  const box = document.getElementById(`cam-box-${pId}`);
  const img = document.getElementById(`cam-img-${pId}`);
  const badge = document.getElementById(`cam-status-${pId}`);
  if (!toggle || !box || !img) return;

  if (printerCamTimers[pId]) {
    clearTimeout(printerCamTimers[pId]);
    delete printerCamTimers[pId];
  }

  if (!toggle.checked) {
    box.classList.add('hidden');
    img.removeAttribute('src');
    if (badge) badge.textContent = 'OFF';
    return;
  }

  box.classList.remove('hidden');
  if (badge) badge.textContent = 'CONNECTING...';

  const pKey = pId.replace('-', '_');
  const pullFrame = () => {
    if (!toggle.checked || document.hidden) {
      if (toggle.checked && document.hidden) {
        printerCamTimers[pId] = setTimeout(pullFrame, 1500);
      }
      return;
    }
    const srcSel = document.getElementById(`cam-source-${pId}`);
    const source = srcSel ? srcSel.value : 'builtin';
    const nextUrl = `/api/printers/camera/${pKey}?source=${encodeURIComponent(source)}&t=${Date.now()}`;

    const loader = new Image();
    loader.onload = () => {
      if (!toggle.checked) return;
      img.src = nextUrl;
      if (badge) badge.textContent = source === 'tapo' ? 'TAPO LIVE' : 'LIVE';
      printerCamTimers[pId] = setTimeout(pullFrame, 750);
    };
    loader.onerror = () => {
      if (!toggle.checked) return;
      if (badge) badge.textContent = 'RETRYING...';
      printerCamTimers[pId] = setTimeout(pullFrame, 2000);
    };
    loader.src = nextUrl;
  };

  pullFrame();
}

function switchElegooCamSource() {
  const toggle = document.getElementById('cam-toggle-elegoo-cc2');
  if (toggle && toggle.checked) {
    togglePrinterCamera('elegoo-cc2');
  }
}


