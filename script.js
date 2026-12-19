// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5000/api';

// --- AUTH & NAV ---

function toggleAuth(mode) {
    document.getElementById('login-form').classList.toggle('hidden', mode !== 'login');
    document.getElementById('signup-form').classList.toggle('hidden', mode !== 'signup');
    document.getElementById('login-tab').classList.toggle('active-tab', mode === 'login');
    document.getElementById('signup-tab').classList.toggle('active-tab', mode === 'signup');
}

async function unlockDex() {
    const isLogin = !document.getElementById('login-form').classList.contains('hidden');
    const endpoint = isLogin ? '/auth/login' : '/auth/signup';
    
    // FIXED: Selecting by ID is safer than querySelectorAll
    let payload = {};
    
    if (isLogin) {
        const u = document.getElementById('login-user').value;
        const p = document.getElementById('login-pass').value;
        if(!u || !p) return alert("Please enter username and password");
        payload = { username: u, password: p };
    } else {
        const n = document.getElementById('sign-name').value;
        const u = document.getElementById('sign-user').value;
        const p = document.getElementById('sign-pass').value;
        if(!n || !u || !p) return alert("All fields required");
        payload = { fullname: n, username: u, password: p };
    }

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        // Safety check if server crashes and returns HTML instead of JSON
        const contentType = response.headers.get("content-type");
        if (!contentType || !contentType.includes("application/json")) {
            throw new Error("Server Error (Check Python Console)");
        }

        const data = await response.json();
        
        if (data.success) {
            if (!isLogin) { alert("Registered! Please Login."); toggleAuth('login'); return; }
            animateUnlock();
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) { 
        console.error(error); 
        alert("Connection failed: " + error.message); 
    }
}

function animateUnlock() {
    document.querySelector('.pokeball-top').style.transform = "translateY(-100%)";
    document.querySelector('.pokeball-bottom').style.transform = "translateY(100%)";
    document.querySelector('.auth-card').style.opacity = "0";
    setTimeout(() => {
        document.getElementById('auth-page').classList.add('hidden');
        document.getElementById('main-app').classList.remove('hidden');
        loadDashboard();
    }, 600);
}

// Forgot Password Logic (Fixed)
async function recoverPassword() {
    const user = document.getElementById('rec-user').value;
    const region = document.getElementById('rec-region').value;
    const newPass = document.getElementById('rec-new-pass').value;

    if(!user || !region || !newPass) return alert("Please fill in Username, Region ID, and New Password");

    try {
        const res = await fetch(`${API_BASE_URL}/auth/recover`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                username: user, 
                region_id: parseInt(region),
                new_password: newPass
            })
        });
        
        const data = await res.json();
        if (data.success) {
            alert("SUCCESS: Password Updated! Please Login with new password.");
            toggleModal('forgot-modal', false);
        } else {
            alert("FAILED: " + data.error);
        }
    } catch (e) {
        alert("Error connecting to server.");
    }
}

// Navigation
function nav(pageId) {
    document.querySelectorAll('.screen').forEach(s => s.classList.add('hidden'));
    document.getElementById('page-' + pageId).classList.remove('hidden');
    document.querySelectorAll('.menu-item').forEach(i => i.classList.remove('active-nav'));
    event.currentTarget.classList.add('active-nav');
    if(pageId === 'editor') loadEditorTable();
    if(pageId === 'pokedex') loadPokedexData();
    if(pageId === 'trans') loadCaptureOptions();
}

// --- DATA LOADING ---

async function loadDashboard() {
    try {
        const res = await fetch(`${API_BASE_URL}/dashboard/stats`);
        const stats = await res.json();
        const cards = document.querySelectorAll('.stat-card h2');
        if(cards.length) {
            cards[0].textContent = stats.total_pokemon || 0;
            cards[1].textContent = stats.total_tables || 0;
            cards[2].textContent = stats.gym_count || 0;
        }
    } catch(e) {}
}

async function loadPokedexData() {
    const search = document.getElementById('pokedexSearch').value;
    const res = await fetch(`${API_BASE_URL}/pokemon?search=${search}`);
    const data = await res.json();
    document.getElementById('pokedex-body').innerHTML = data.map(p => 
        `<tr><td>#${p.npndex}</td><td>${p.name}</td><td>${p.height}</td><td>${p.weight}</td><td>${p.regionname}</td></tr>`
    ).join('');
}
function searchPokedex() { loadPokedexData(); }

async function loadEditorTable() {
    const table = document.getElementById('tableSelector').value;
    try {
        const res = await fetch(`${API_BASE_URL}/tables/${table}`);
        const data = await res.json();
        const body = document.getElementById('editor-body');
        const head = document.getElementById('editor-head');
        
        if(!data.length) {
            body.innerHTML = "<tr><td colspan='5'>Table is empty or not accessible</td></tr>";
            head.innerHTML = "";
            return;
        }
        
        const cols = Object.keys(data[0]);
        head.innerHTML = '<tr>' + cols.map(c => `<th>${c.toUpperCase()}</th>`).join('') + '</tr>';
        body.innerHTML = data.map(row => 
            '<tr>' + cols.map(c => `<td>${row[c]}</td>`).join('') + '</tr>'
        ).join('');
    } catch(e) { console.error(e); }
}

// --- CRUD MODALS ---

function toggleModal(modalId, show) {
    const modal = document.getElementById(modalId);
    show ? modal.classList.remove('hidden') : modal.classList.add('hidden');
}

async function submitNewTrainer() {
    const data = {
        trainer_id: document.getElementById('add-id').value,
        name: document.getElementById('add-name').value,
        username: document.getElementById('add-user').value,
        region_id: document.getElementById('add-region').value,
        password: document.getElementById('add-pass').value
    };
    if(!data.trainer_id) return alert("ID Required");

    const res = await fetch(`${API_BASE_URL}/trainers/add`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
    });
    const result = await res.json();
    if(result.success) { alert("Added!"); toggleModal('add-modal', false); loadEditorTable(); }
    else { alert("Error: " + result.error); }
}

async function submitUpdateTrainer() {
    const data = {
        trainer_id: document.getElementById('upd-id').value,
        name: document.getElementById('upd-name').value,
        username: document.getElementById('upd-user').value,
        region_id: document.getElementById('upd-region').value,
        password: document.getElementById('upd-pass').value
    };
    if(!data.trainer_id) return alert("ID Required");

    const res = await fetch(`${API_BASE_URL}/trainers/update`, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
    });
    const result = await res.json();
    if(result.success) { alert("Updated!"); toggleModal('update-modal', false); loadEditorTable(); }
    else { alert("Error: " + result.error); }
}

async function submitDeleteTrainer() {
    const id = document.getElementById('del-id').value;
    if(!id || !confirm("Permanently delete?")) return;

    const res = await fetch(`${API_BASE_URL}/trainers/delete`, {
        method: 'DELETE', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ trainer_id: id })
    });
    const result = await res.json();
    if(result.success) { alert("Deleted!"); toggleModal('delete-modal', false); loadEditorTable(); }
    else { alert("Error: " + result.error); }
}

// --- TRANSACTIONS ---

async function loadCaptureOptions() {
    // Populate Pokemon dropdown for transaction
    const res = await fetch(`${API_BASE_URL}/pokemon?search=`);
    const data = await res.json();
    const select = document.getElementById('trans-poke');
    if(select) {
        select.innerHTML = data.map(p => `<option value="${p.npndex}">${p.name}</option>`).join('');
    }
}

async function executeCaptureTransaction() {
    const pokeId = document.getElementById('trans-poke').value;
    // Try to get item ID if the dropdown exists, otherwise default to 1
    const itemEl = document.getElementById('trans-item');
    const itemId = itemEl ? itemEl.value : 1;

    const res = await fetch(`${API_BASE_URL}/transactions/capture`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ npndex: parseInt(pokeId), item_id: parseInt(itemId) })
    });
    const data = await res.json();
    
    const term = document.getElementById('trans-terminal');
    term.classList.remove('hidden');
    document.getElementById('terminal-body').innerHTML = data.output.map(l => 
        `<div style="color:${data.success ? '#0f0':'#f00'}">${l}</div>`
    ).join('');
}