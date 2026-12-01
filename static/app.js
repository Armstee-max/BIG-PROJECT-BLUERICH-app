
document.documentElement.dataset.theme = localStorage.getItem('bl_theme') || 'dark';

const I = {
    dashboard: '<rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/>',
    products: '<path d="M21 8v8l-9 5-9-5V8l9-5z"/><path d="M3.3 7 12 12l8.7-5M12 22V12"/>',
    staff: '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-7 7-7s7 3 7 7M17 4a4 4 0 0 1 0 8M22 21c0-3-2-5.5-5-6.5"/>',
    sales: '<path d="M4 3h16v18l-3-2-2 2-3-2-3 2-2-2-3 2z"/><path d="M8 8h8M8 12h8"/>',
    expenses: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    verify: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    reports: '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
    accounts: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="11" r="2.5"/><path d="M5 17c.5-2 2-3 4-3s3.5 1 4 3M15 9h3M15 13h3"/>',
    profile: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="10" r="3"/><path d="M6.5 18c1-2 3-3 5.5-3s4.5 1 5.5 3"/>',
    settings: '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    newadmin: '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-7 7-7s7 3 7 7M19 8v6M16 11h6"/>',
    eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    eyeoff: '<path d="M17.9 17.9A10.1 10.1 0 0 1 12 19c-6.5 0-10-7-10-7a18 18 0 0 1 5.1-5.9M9.9 5.2A9.7 9.7 0 0 1 12 5c6.5 0 10 7 10 7a18 18 0 0 1-2.2 3.2M1 1l22 22M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
    chevron: '<path d="m6 9 6 6 6-6"/>',
    attendance: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4m-8 9 2 2 4-4"/>',
    sell: '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.5 12H19l2-8H6"/>',
    handover: '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
    notifications: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 21a2 2 0 0 0 4 0"/>',
    moon: '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    signout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>',
    alert: '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>'
};

I.inventory = I.stock = I.baked = I.products;

const ic = k => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${I[k] || I.dashboard}</svg>`;

/* Eye button: show/hide any password field */
function addEyes(root = document) {
    root.querySelectorAll('input[type="password"]').forEach(inp => {
        if (inp.parentElement.classList.contains('pw')) return;

        const wrap = document.createElement('span');
        wrap.className = 'pw';
        inp.before(wrap);
        wrap.append(inp);

        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'eye';
        b.setAttribute('aria-label', 'Show password');
        b.innerHTML = ic('eye');

        b.onclick = () => {
            const show = inp.type === 'password';
            inp.type = show ? 'text' : 'password';
            b.innerHTML = ic(show ? 'eyeoff' : 'eye');
            b.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
        };

        wrap.append(b);
    });
}

/* Styled dropdowns: the real <select> stays hidden so forms and change events work as before */
function closeAllDd() {
    document.querySelectorAll('.dd.open').forEach(d => d._close && d._close());
}

document.addEventListener('click', e => { if (!e.target.closest('.dd, .dd-menu')) closeAllDd(); });
/* On scroll or resize (phones fire resize when the address bar hides) keep the open menu under its button instead of closing it */
const repositionDd = e => {
    if (e && e.target && e.target.closest && e.target.closest('.dd-menu')) return;

    document.querySelectorAll('.dd.open').forEach(d => {
        const r = d.firstElementChild.getBoundingClientRect();

        if (r.bottom < 0 || r.top > innerHeight) d._close();
        else d._place();
    });
};

addEventListener('resize', repositionDd);
addEventListener('scroll', repositionDd, true);

function addSelects(root = document) {
    /* Menus live on <body>, so clear any left over from a page that was just redrawn */
    document.querySelectorAll('body > .dd-menu').forEach(m => m.remove());

    root.querySelectorAll('select:not([data-dd])').forEach(sel => {
        if (sel.multiple) return;

        sel.dataset.dd = '1';

        const wrap = document.createElement('div');
        wrap.className = 'dd';
        sel.before(wrap);
        wrap.append(sel);
        sel.classList.add('dd-native');
        sel.tabIndex = -1;

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'dd-btn';
        btn.setAttribute('aria-haspopup', 'listbox');
        btn.setAttribute('aria-expanded', 'false');

        const menu = document.createElement('ul');
        menu.className = 'dd-menu';
        menu.setAttribute('role', 'listbox');
        menu.hidden = true;

        /* The button comes BEFORE the real select, so clicking a <label> opens the styled menu, never the native list */
        wrap.prepend(btn);

        let hv = 0;

        const label = () => {
            const o = sel.options[sel.selectedIndex];
            btn.innerHTML = '<span>' + (o ? esc(o.text) : 'Select…') + '</span>' + ic('chevron');
        };

        const mark = () => {
            [...menu.children].forEach((li, i) => li.classList.toggle('hv', i === hv));
            if (menu.children[hv]) menu.children[hv].scrollIntoView({ block: 'nearest' });
        };

        const place = () => {
            const r = btn.getBoundingClientRect();
            const h = Math.min(menu.scrollHeight, 260);
            const below = innerHeight - r.bottom;

            menu.style.minWidth = r.width + 'px';
            menu.style.left = Math.max(8, Math.min(r.left, innerWidth - Math.max(menu.offsetWidth, r.width) - 8)) + 'px';

            if (below < h + 12 && r.top > below) {
                menu.style.top = '';
                menu.style.bottom = (innerHeight - r.top + 6) + 'px';
            } else {
                menu.style.bottom = '';
                menu.style.top = (r.bottom + 6) + 'px';
            }
        };

        const close = () => {
            menu.hidden = true;
            menu.remove();
            wrap.classList.remove('open');
            btn.setAttribute('aria-expanded', 'false');
        };

        const open = () => {
            closeAllDd();

            menu.innerHTML = sel.options.length
                ? [...sel.options].map((o, i) =>
                    `<li role="option" data-i="${i}" class="${i === sel.selectedIndex ? 'on' : ''}">${esc(o.text)}</li>`
                ).join('')
                : '<li class="none">No options available</li>';

            hv = Math.max(0, sel.selectedIndex);
            document.body.append(menu);
            menu.hidden = false;
            place();
            wrap.classList.add('open');
            btn.setAttribute('aria-expanded', 'true');
            mark();
        };

        const choose = i => {
            if (sel.options[i]) {
                sel.selectedIndex = i;
                label();
                sel.dispatchEvent(new Event('change', { bubbles: true }));
            }

            close();
            btn.focus();
        };

        wrap._close = close;
        wrap._place = place;

        btn.onclick = () => (menu.hidden ? open() : close());

        btn.onkeydown = e => {
            const n = sel.options.length;

            if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
                e.preventDefault();

                if (!n) return;

                if (menu.hidden) return open();

                hv = (hv + (e.key === 'ArrowDown' ? 1 : -1) + n) % n;
                mark();
            } else if (e.key === 'Escape') {
                close();
            } else if ((e.key === 'Enter' || e.key === ' ') && !menu.hidden) {
                e.preventDefault();
                choose(hv);
            }
        };

        menu.onclick = e => {
            const li = e.target.closest('li');
            if (li) choose(+li.dataset.i);
        };

        menu.onmouseover = e => {
            const li = e.target.closest('li');

            if (li) {
                hv = +li.dataset.i;
                mark();
            }
        };

        sel.addEventListener('focus', () => btn.focus());

        label();
    });
}

addEventListener('load', () => setTimeout(() => {
    const l = document.getElementById('loader');
    if (l) {
        l.classList.add('hide');
        setTimeout(() => l.remove(), 500);
    }
}, 1000));

const $ = (s, r = document) => r.querySelector(s);

const db = {
    get: (k, d = []) => {
        try {
            return JSON.parse(localStorage.getItem('bl_' + k)) ?? d;
        } catch {
            return d;
        }
    },
    set: (k, v) => localStorage.setItem('bl_' + k, JSON.stringify(v))
};

const N = v => '₦' + (+v || 0).toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
});

const pad2 = n => String(n).padStart(2, '0');
const ymd = d => d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
const day = () => ymd(new Date());
/* Flask sends UTC times without a zone sometimes, so treat them as UTC */
const parseIso = v => new Date(/[zZ]$|[+-]\d\d:?\d\d$/.test(v) ? v : v + 'Z');
const tm = () => new Date().toLocaleTimeString();
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 5);

const esc = s => String(s).replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[c]));

const toast = m => {
    const t = document.createElement('div');
    t.className = 'toast';
    t.textContent = m;
    document.body.append(t);

    setTimeout(() => {
        t.classList.add('out');
        setTimeout(() => t.remove(), 200);
    }, 2400);
};

const hash = async s => [...new Uint8Array(
    await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))
)].map(b => b.toString(16).padStart(2, '0')).join('');

const me = () => db.get('session', null);

let USERS = [];

/* Products, sales and stock history come from Flask and live in memory only. */
let PRODS = [];
let SALES = [];
let HIST = [];

const api = async (url, opts) => {
    const r = await fetch(url, opts);
    const d = await r.json().catch(() => null);

    if (!d) throw Error('You are not allowed to do that');
    if (!r.ok || d.success === false) throw Error(d.message || 'Request failed');

    return d;
};

const post = (url, body) => api(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
});

const normP = p => ({ id: p.id, name: p.name, cat: p.cat, price: +p.price, qty: p.quantity });

const normS = x => {
    const d = parseIso(x.date);

    return {
        id: x.sale_id,
        no: 'R' + String(x.sale_id).padStart(4, '0'),
        byName: x.seller_name,
        total: +x.total_amount,
        pay: x.payment_method,
        date: ymd(d),
        time: d.toLocaleTimeString()
    };
};

const loadProducts = async () => { PRODS = (await api('/api/products')).products.map(normP); };
const loadSales = async () => { SALES = (await api('/api/sales')).sales.map(normS).sort((a, b) => a.id - b.id); };
const loadHistory = async () => { HIST = (await api('/api/products/stock-history')).history; };
let MP = {}; /* own profile from Flask (/api/profile), memory only */
const P = document.body.dataset.page;


if (P === 'signin' || P === 'signup') {

    fetch('/api/session')
        .then(response => response.json())
        .then(data => {
            if (data.authenticated) {
                const routes = {
                    admin: '/admin',
                    sales: '/sales_account',
                    manager: '/manager',
                    cashier: '/cashier',
                    kitchen: '/kitchen_account',
                    bakery: '/bakery_account'
                };

                window.location.href =
                    routes[data.user.role] || '/signin';
            }
        })
        .catch(() => { });

    addEyes();
    addSelects();

    const form = document.querySelector('form');

    if (form) {
        form.addEventListener('submit', async function (event) {
            event.preventDefault();

            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const endpoint = P === 'signup'
                ? '/api/signup'
                : '/api/signin';

            try {
                const response = await fetch(endpoint, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (!result.success) {
                    toast(result.message);
                    return;
                }

                toast(result.message);

                if (P === 'signup') {
                    setTimeout(() => {
                        window.location.href = result.redirect;
                    }, 1000);
                } else {
                    setTimeout(() => {
                        window.location.href = result.redirect;
                    }, 500);
                }

            } catch (error) {
                toast('Something went wrong. Please try again.');
            }
        });
    }
}


function app(s) {

    const R = s.role;
    const PR = () => PRODS;
    const SA = () => SALES;
    const EX = () => db.get('exp');
    /* Shift and excused date are not in Flask yet, so they live in memory only (lost on reload). */
    const XT = {};
    const setX = (email, o) => { XT[email] = { ...XT[email], ...o }; };

    const U = () => USERS.map(u => ({
        shift: 'Morning',
        excusedUntil: '',
        ...XT[u.email],
        ...(u.email === s.email ? {
            phone: MP.phone,
            address: MP.address,
            about: MP.about,
            pic: MP.profile_pic
        } : {}),
        ...u
    }));

    const mine = R === 'kitchen' ? 'Kitchen' :
        R === 'bakery' ? 'Bakery' : null;

    const own = () => mine ?
        PR().filter(p => p.cat === mine) : PR();

    const NAV = {
        admin: ['dashboard', 'products', 'staff', 'sales', 'expenses', 'verify', 'reports', 'accounts', 'newadmin', 'notifications', 'settings', 'profile'],
        manager: ['dashboard', 'inventory', 'verify', 'sales', 'notifications', 'profile'],
        sales: ['dashboard', 'sell', 'attendance', 'handover', 'notifications', 'profile'],
        kitchen: ['dashboard', 'stock', 'attendance', 'handover', 'notifications', 'profile'],
        bakery: ['dashboard', 'baked', 'notifications', 'profile'],
        cashier: ['dashboard', 'sell', 'sales', 'expenses', 'attendance', 'handover', 'notifications', 'profile']
    };

    const LBL = {
        dashboard: 'Dashboard',
        products: 'Products',
        staff: 'Staff & Shifts',
        sales: 'Sales Records',
        expenses: 'Expenses',
        verify: 'Stock Verification',
        reports: 'Reports',
        inventory: 'Inventory',
        attendance: 'Attendance',
        sell: 'Record Sale',
        handover: 'Handover',
        stock: 'Kitchen Stock',
        baked: 'Baked Products',
        accounts: 'Accounts',
        newadmin: 'Add Admin',
        settings: 'Settings',
        profile: 'My Profile',
        notifications: 'Notifications',
        receipt: 'Receipt'
    };

    const sum = a => a.reduce((t, x) => t + x.total, 0);

    const B = (c, t) => `<span class="badge ${c}">${t}</span>`;

    const tbl = (h, r) => `
        <div class="table-wrap">
            <table>
                <tr>${h.map(x => `<th>${x}</th>`).join('')}</tr>
                ${r.length
            ? r.map(x => `<tr>${x.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')
            : `<tr><td colspan="${h.length}" class="empty">Nothing recorded yet</td></tr>`
        }
            </table>
        </div>`;

    const panel = (t, b) => `<section class="panel"><h3>${t}</h3>${b}</section>`;

    const CI = {
        "Today's Sales": 'sales',
        'Orders Today': 'sell',
        'Low Stock': 'alert',
        'Pending Verification': 'verify',
        'My Sales Today': 'sales',
        'My Orders': 'sell',
        'Products': 'products',
        'Items in Stock': 'stock'
    };

    const card = (a, b) => `
        <div class="card">
            <div><p>${a}</p><h2>${b}</h2></div>
            <span class="tile">${ic(CI[a] || 'dashboard')}</span>
        </div>`;

    const opts = a => a.map(p =>
        `<option value="${p.id}">${esc(p.name)} (${p.qty} in stock)</option>`
    ).join('');

    const form = (a, f, b) =>
        `<form data-do="${a}">${f}<button class="btn">${b}</button></form>`;

    const inp = (n, l, t = 'text', x = '') =>
        `<label>${l}<input name="${n}" type="${t}" ${x} required></label>`;

    const sel = (n, l, o) =>
        `<label>${l}<select name="${n}" required>${o}</select></label>`;

    const prodTable = l => tbl(
        ['Product', 'Category', 'Price', 'In stock'],
        l.map(p => [esc(p.name), p.cat, N(p.price), p.qty])
    );

    const addV = t =>
        panel(t, form(
            'addStock',
            sel('pid', 'Product', opts(own())) +
            inp('qty', 'Quantity added', 'number', 'min="1"'),
            'Add to stock'
        )) +
        panel('My products', prodTable(own()));

    const V = {

        dashboard() {
            const sl = SA().filter(x => x.date === day());
            const my = sl.filter(x => x.byName === s.name);
            const low = own().filter(p => p.qty <= 5);
            const pend = db.get('verifs').filter(v => v.status === 'Discrepancy').length;

            const c = R === 'admin' || R === 'manager'
                ? [
                    card("Today's Sales", N(sum(sl))),
                    card('Orders Today', sl.length),
                    card('Low Stock', low.length),
                    card('Pending Verification', pend)
                ]
                : R === 'cashier'
                    ? [
                        card("Today's Sales", N(sum(sl))),
                        card('Orders Today', sl.length),
                        card('My Sales Today', N(sum(my))),
                        card('Low Stock', low.length)
                    ]
                    : R === 'sales'
                        ? [
                            card('My Sales Today', N(sum(my))),
                            card('My Orders', my.length),
                            card('Low Stock', low.length)
                        ]
                        : [
                            card('Products', own().length),
                            card('Low Stock', low.length),
                            card('Items in Stock', own().reduce((t, p) => t + p.qty, 0))
                        ];

            return `<section class="grid">${c.join('')}</section>` +
                panel(
                    'Low stock (5 or fewer)',
                    tbl(
                        ['Product', 'Category', 'In stock'],
                        low.map(p => [esc(p.name), p.cat, p.qty])
                    )
                );
        },

        products: () =>
            `<div class="two">` +
            panel(
                'Add product',
                form(
                    'addProduct',
                    inp('name', 'Product name') +
                    sel('cat', 'Category',
                        '<option>Kitchen</option><option>Bakery</option><option>Drinks</option>'
                    ) +
                    inp('price', 'Selling price (₦)', 'number', 'min="0" step="100"') +
                    inp('qty', 'Opening stock', 'number', 'min="0" step="5"'),
                    'Save product'
                )
            ) +
            panel(
                'Correct stock (logged)',
                form(
                    'adjust',
                    sel('pid', 'Product', opts(PR())) +
                    inp('qty', 'New quantity', 'number', 'min="0"') +
                    inp('reason', 'Reason'),
                    'Update stock'
                )
            ) +
            `</div>` +
            panel('All products', prodTable(PR())),

        inventory: () => panel('Inventory', prodTable(PR())),

        staff() {
            const at = db.get('att');

            return panel(
                'Staff, shifts & attendance',
                tbl(
                    ['Name', 'Role', 'Shift', 'Excused until', 'Today', 'Actions'],
                    U().filter(u => u.role !== 'admin').map(u => {
                        const sh = ['sales', 'kitchen', 'cashier'].includes(u.role);
                        const pr = at.some(a => a.email === u.email && a.date === day());

                        return [
                            esc(u.name),
                            u.role,
                            sh
                                ? `<select data-shift="${u.email}">${['Morning', 'Evening'].map(x =>
                                    `<option${u.shift === x ? ' selected' : ''}>${x}</option>`
                                ).join('')}</select>`
                                : '—',
                            u.excusedUntil || '—',
                            pr ? B('done', 'Present') : B('new', 'Absent'),
                            `<div class="row">
                                ${pr ? '' : `<button class="btn sm" data-act="mark" data-id="${u.email}">Mark present</button>`}
                                <input class="days" type="number" min="1" max="30" placeholder="days">
                                <button class="btn sm light" data-act="excuse" data-id="${u.email}">Excuse</button>
                            </div>`
                        ];
                    })
                )
            );
        },

        sales() {
            const all = SA().slice().reverse();
            const pages = Math.max(1, Math.ceil(all.length / pageSize));

            if (salesPage > pages) salesPage = pages;
            if (salesPage < 1) salesPage = 1;

            const rows = all.slice((salesPage - 1) * pageSize, salesPage * pageSize);

            return panel(
                'Sales records',
                tbl(
                    ['Date', 'Time', 'Receipt', 'Payment', 'Total', 'Sold by'].concat(rc ? [''] : []),
                    rows.map(x =>
                        [x.date, x.time, x.no, esc(x.pay), N(x.total), esc(x.byName)]
                            .concat(rc ? [
                                `<a class="btn sm light" href="#receipt/${x.id}">Receipt</a>`
                            ] : [])
                    )
                ) +
                pager(all.length, pages)
            );
        },

        receipt() {
            const c = RC[arg];
            const back = `<div class="rcpt-bar"><a class="btn sm light" href="#sales">Back to sales</a>${c && c.data ? '<button class="btn sm" data-act="print">Print receipt</button>' : ''}</div>`;

            if (!c || c.loading) return back + panel('Receipt', '<p class="muted">Loading receipt…</p>');
            if (c.error) return back + panel('Receipt', `<p class="muted">${esc(c.error)}</p>`);

            const r = c.data;
            const d = parseIso(r.date);
            const no = 'R' + String(r.sale_id).padStart(4, '0');
            const dd = pad2(d.getDate()) + '/' + pad2(d.getMonth() + 1) + '/' + d.getFullYear();
            const tt = pad2(d.getHours()) + ':' + pad2(d.getMinutes());
            const fmt = v => (+v || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

            const lines = r.items.map(i =>
                `<div class="rc-row"><span>${i.quantity}x ${esc(i.product_name)}</span><span>${fmt(i.subtotal)}</span></div>`
            ).join('');

            return back + `
                <div class="rc-paper" id="receipt">
                    <div class="rc-logo">
                        <div>
                            <img src="/static/images/bluerich_logo_bw.png" alt="Company logo">
                        </div>
                        <div class="rc-names">
                            <p class="rc-name">BLUERICH</p>
                            <div class="rc-reg">
                                <p class="rc-name">FOODS</p><span><p>R</p></span>
                            </div>
                            <p class="rc-slogan">everyone can't be wrong at the same time....</p>
                        </div>
                    </div>                    
                    <p class="rc-center">@bluerichfoods</p>
                    <p class="rc-center">www.bluerichfoods.com</p>
                    <div class="rc-center">---------------------</div>
                    <div class="rc-row rc-ul"><span>${dd}</span><span>${tt}</span></div>
                    <div class="rc-row rc-ul"><span>Sold by: ${esc(r.seller_name)}</span></div>
                    <div class="rc-row rc-ul"><span>Printed by: ${esc(r.printed_by)}</span></div>
                    <p class="rc-h">Your Bill</p>
                    ${lines}
                    <div class="rc-rule"></div>
                    <div class="rc-row rc-big"><span>Subtotal</span><span>${N(r.total_amount)}</span></div>
                    <div class="rc-row rc-big"><span>Total</span><span>${N(r.total_amount)}</span></div>
                    <div class="rc-row rc-pay"><span>Paid by</span><span>${esc(r.payment_method)}</span></div>
                    <div class="rc-rule"></div>
                    <p class="rc-no">Receipt Number ${no}</p>
                    ${barcode(no)}
                    <p class="rc-small">No. 1 Aba road</p>
                    <p class="rc-small">Thank you for your purchase</p>
                </div>`;
        },

        sell() {
            const l = SA().filter(x =>
                x.date === day() && x.byName === s.name
            ).reverse();

            const tot = cart.reduce((t, c) => t + c.qty * c.price, 0);
            const d = cart.length ? '' : ' disabled';

            return `<div class="two">` +
                panel(
                    'New sale (add one or more products)',
                    form(
                        'addItem',
                        sel('pid', 'Product', opts(PR().filter(p => p.qty > 0))) +
                        inp('qty', 'Quantity', 'number', 'min="1" value="1"'),
                        'Add item'
                    ) +
                    `<br><h3>Items in this sale</h3>` +
                    tbl(
                        ['Product', 'Qty', 'Price', 'Total', ''],
                        cart.map((c, n) => [
                            esc(c.name),
                            c.qty,
                            N(c.price),
                            N(c.qty * c.price),
                            `<button class="btn sm danger" data-act="rmItem" data-id="${n}">Remove</button>`
                        ])
                    ) +
                    `<p class="grand">Total: ${N(tot)}</p>
                    <label>Payment method<select id="pay">${['Cash', 'Transfer'].map(m => `<option${m === payMethod ? ' selected' : ''}>${m}</option>`).join('')}</select></label><br>
                    <div class="row">
                        <button class="btn" data-act="checkout"${d}>Complete sale</button>
                        <button class="btn light" data-act="clearCart"${d}>Clear</button>
                    </div>`
                ) +
                panel(
                    'My sales today',
                    tbl(
                        ['Time', 'Receipt', 'Payment', 'Total'],
                        l.map(x => [x.time, x.no, esc(x.pay), N(x.total)])
                    )
                ) +
                `</div>`;
        },

        expenses() {
            const l = EX().filter(x =>
                R === 'admin' || x.by === s.email
            ).reverse();
            const rec = ['sales', 'cashier'].includes(R);

            return (
                rec
                    ? panel(
                        'Record expense',
                        `<p class="muted">Pick a product the admin registered, or leave it on "Not a product" and type what the expense was for.</p><br>` +
                        form(
                            'expense',
                            `<label>Product<select name="pid"><option value="">Not a product</option>${opts(PR())}</select></label>` +
                            `<label>What was it for? (if not a product)<input name="item" type="text"></label>` +
                            `<label>Quantity (for a product)<input name="qty" type="number" min="1"></label>` +
                            inp('amount', 'Amount (₦)', 'number', 'min="1" step="0.01"'),
                            'Save expense'
                        )
                    )
                    : ''
            ) +
                panel(
                    'Expenses',
                    tbl(
                        ['Date', 'Item', 'Type', 'Amount', 'By'],
                        l.map(x => [
                            x.date,
                            esc(x.item) + (x.qty ? ' ×' + x.qty : ''),
                            x.type || 'General',
                            N(x.amount),
                            esc(x.byName)
                        ])
                    )
                );
        },

        verify() {
            const v = db.get('verifs').slice().reverse();
            const fx = HIST.filter(h => h.movement_type === 'correction').map(h => ({
                date: ymd(parseIso(h.date)),
                name: h.product_name,
                old: h.old_quantity,
                nw: h.new_quantity,
                reason: h.reason || '',
                byName: h.user_name
            }));
            const ad = R === 'admin';

            return (
                R === 'manager'
                    ? panel(
                        'Verify physical count',
                        form(
                            'verify',
                            sel('pid', 'Product', opts(PR())) +
                            inp('cnt', 'Physical count', 'number', 'min="0"'),
                            'Submit count'
                        )
                    )
                    : ''
            ) +
                panel(
                    'Verification records',
                    tbl(
                        ['Date', 'Product', 'Expected', 'Counted', 'Difference', 'Status', 'By'].concat(ad ? ['Action'] : []),
                        v.map(x =>
                            [
                                x.date,
                                esc(x.name),
                                x.exp,
                                x.cnt,
                                x.cnt - x.exp,
                                B(
                                    x.status === 'Discrepancy' ? 'progress' :
                                        x.status === 'Resolved' ? 'done' : 'new',
                                    x.status
                                ),
                                esc(x.byName)
                            ].concat(ad ? [
                                x.status === 'Discrepancy'
                                    ? `<button class="btn sm" data-act="resolve" data-id="${x.id}">Correct stock</button>`
                                    : '—'
                            ] : [])
                        )
                    )
                ) +
                (
                    ad
                        ? panel(
                            'Correction history',
                            tbl(
                                ['Date', 'Product', 'Old', 'New', 'Reason', 'By'],
                                fx.map(x => [
                                    x.date, esc(x.name), x.old, x.nw,
                                    esc(x.reason), esc(x.byName)
                                ])
                            )
                        )
                        : ''
                );
        },

        reports() {
            const d = {};
            const g = k => d[k] ??= { s: 0, n: 0, e: 0 };

            SA().forEach(x => {
                const r = g(x.date);
                r.s += x.total;
                r.n++;
            });

            EX().forEach(x => g(x.date).e += +x.amount);

            return panel(
                'Daily report',
                tbl(
                    ['Date', 'Orders', 'Sales', 'Expenses', 'Net'],
                    Object.keys(d).sort().reverse().map(k => [
                        k, d[k].n, N(d[k].s), N(d[k].e),
                        N(d[k].s - d[k].e)
                    ])
                )
            );
        },

        attendance() {
            const st = ['sales', 'kitchen', 'cashier'].includes(R);
            const u = U().find(x => x.email === s.email) || {};
            const a = db.get('att').filter(x => !st || x.email === s.email).reverse();

            return (
                st
                    ? panel(
                        'Mark attendance',
                        `<p class="muted">Shift: ${u.shift || '—'}. Your device location is checked. If it fails, ask the admin to mark you present.</p><br><button class="btn" data-act="here">I'm here</button>`
                    )
                    : ''
            ) +
                panel(
                    'Attendance records',
                    tbl(
                        ['Date', 'Time', 'Staff', 'Method'],
                        a.map(x => [x.date, x.time, esc(x.name), x.method])
                    )
                );
        },

        handover() {
            const h = db.get('hand').slice().reverse();

            return panel(
                'Hand over closing stock',
                form(
                    'hand',
                    sel('pid', 'Product', opts(own())) +
                    inp('cnt', 'Closing count', 'number', 'min="0"'),
                    'Submit handover'
                )
            ) +
                panel(
                    'Handovers',
                    tbl(
                        ['Date', 'Product', 'Expected', 'Counted', 'From', 'Status', ''],
                        h.map(x => [
                            x.date,
                            esc(x.name),
                            x.exp,
                            x.cnt,
                            esc(x.byName),
                            B(x.status === 'Accepted' ? 'done' : 'progress', x.status),
                            x.status === 'Pending' && x.by !== s.email
                                ? `<button class="btn sm" data-act="accept" data-id="${x.id}">Accept</button>`
                                : '—'
                        ])
                    )
                );
        },

        profile() {
            /* Admin viewing someone else: arg is that account's id (#profile/<id>) */
            const other = R === 'admin' && arg && arg !== String(s.id);
            const self = !other;
            const d = other ? VP[arg] : null;
            const p = d && d.profile;

            let u = self
                ? U().find(x => x.email === s.email)
                : U().find(x => String(x.id) === arg) ||
                (p ? { id: +arg, name: p.name, email: p.email, role: p.role, shift: 'Morning' } : null);

            if (u && other && p) {
                u = {
                    ...u,
                    name: p.name,
                    email: p.email,
                    role: p.role,
                    phone: p.phone,
                    address: p.address,
                    about: p.about,
                    pic: p.profile_pic
                };
            }

            if (!u) {
                return panel(
                    'Profile',
                    `<p class="muted">${d && d.error
                        ? esc(d.error)
                        : other && (!d || d.loading)
                            ? 'Loading profile…'
                            : 'Account not found.'}</p>`
                );
            }

            const track = ['sales', 'kitchen', 'cashier'].includes(u.role);
            const at = db.get('att').filter(a => a.email === u.email).reverse();

            const head = `
                <div class="prof">
                    <div class="avatar">
                        ${u.pic
                    ? `<img src="${u.pic}" alt="">`
                    : esc(u.name[0] || '?').toUpperCase()
                }
                    </div>
                    <div>
                        <h2>${esc(u.name)}</h2>
                        <p class="muted">${esc(u.email)} · ${u.role}${track ? ' · ' + u.shift + ' shift' : ''}</p>
                        <br>
                        <div class="row">
                            ${self
                    ? `
                                    <label class="btn sm light">
                                        Upload photo
                                        <input type="file" accept="image/*" data-pic hidden>
                                    </label>
                                    ${u.pic ? '<button class="btn sm danger" data-act="rmpic">Remove photo</button>' : ''}
                                `
                    : '<a class="btn sm light" href="#accounts">Back to accounts</a>'
                }
                        </div>
                    </div>
                </div>`;

            const info = self
                ? form(
                    'profile',
                    `
                        <label>Full name<input name="name" value="${esc(u.name)}" required></label>
                        <label>Phone<input name="phone" value="${esc(u.phone || '')}"></label>
                        <label>Address<input name="address" value="${esc(u.address || '')}"></label>
                        <label>About me<textarea name="about" rows="3">${esc(u.about || '')}</textarea></label>
                    `,
                    'Save profile'
                )
                : d && d.error
                    ? `<p class="muted">${esc(d.error)}</p>`
                    : !p
                        ? '<p class="muted">Loading profile…</p>'
                        : tbl(
                            ['Phone', 'Address', 'About'],
                            [[
                                esc(u.phone || '—'),
                                esc(u.address || '—'),
                                esc(u.about || '—')
                            ]]
                        );

            return panel('Profile', head) +
                panel(self ? 'My information' : 'Information', info) +
                (
                    track
                        ? panel(
                            'Attendance record (' + at.length + ' day' + (at.length === 1 ? '' : 's') + ')',
                            tbl(
                                ['Date', 'Time', 'Method'],
                                at.map(x => [x.date, x.time, x.method])
                            )
                        )
                        : ''
                );
        },

        notifications() {
            const l = NT().slice().reverse();

            return panel(
                'All notifications',
                `<button class="btn sm light" data-act="readall">Mark all as read</button><br><br>` +
                (
                    l.length
                        ? l.map(n => `
                            <${n.sale ? 'a' : 'div'} class="note${n.read ? '' : ' unread'}"
                                ${n.sale ? `href="#receipt/${n.sale}" data-act="openread"` : 'data-act="readone"'}
                                data-id="${n.id}">
                                <span class="nd"></span>
                                <div>
                                    <p>${esc(n.text)}</p>
                                    <small>${n.date} · ${n.time}</small>
                                    ${n.sale ? '<br><small class="lnk">View and print receipt →</small>' : ''}
                                </div>
                            </${n.sale ? 'a' : 'div'}>
                        `).join('')
                        : '<p class="empty">No notifications yet</p>'
                )
            );
        },

        accounts() {
            const at = db.get('att');
            const sa = SA();
            const l = U().filter(u => u.email !== s.email);

            return panel(
                'All accounts',
                `<label>Search<input data-filter placeholder="Name, email or role"></label><br>` +
                tbl(
                    ['Name', 'Email', 'Role', 'Shift', 'Status', 'Joined', 'Present today', 'Sales', 'Action'],
                    l.map(u => {
                        const m = sa.filter(x => x.byName === u.name);

                        return [
                            esc(u.name),
                            esc(u.email),
                            u.role,
                            ['sales', 'kitchen', 'cashier'].includes(u.role) ? u.shift : '—',
                            u.excusedUntil >= day()
                                ? B('progress', 'Excused to ' + u.excusedUntil)
                                : B('done', 'Active'),
                            u.joined || '—',
                            at.some(a => a.email === u.email && a.date === day())
                                ? B('done', 'Yes')
                                : B('new', 'No'),
                            ['sales', 'cashier'].includes(u.role)
                                ? m.length + ' · ' + N(sum(m))
                                : '—',
                            `<div class="row">
                                <a class="btn sm light" href="#profile/${encodeURIComponent(u.id)}">View</a>
                                <button class="btn sm danger" data-act="delUser" data-id="${u.email}">Delete</button>
                            </div>`
                        ];
                    })
                )
            );
        },

        newadmin() {
            const admins = U().filter(u => u.role === 'admin');

            return panel(
                'Create a new admin',
                `<p class="muted">The new admin gets full access, including staff, stock and account control.</p><br>` +
                form(
                    'createAdmin',
                    inp('name', 'Full name') +
                    inp('email', 'Email', 'email') +
                    inp('password', 'Password for the new admin', 'password', 'minlength="6"') +
                    inp('confirm', 'Confirm password', 'password') +
                    inp('admin_password', 'Your password (to confirm it is you)', 'password'),
                    'Create admin'
                )
            ) +
                panel(
                    'Current admins',
                    tbl(
                        ['Name', 'Email'],
                        admins.map(a => [esc(a.name), esc(a.email)])
                    )
                );
        },

        settings: () =>
            panel(
                'Account settings',
                `<p class="muted">Signed in as ${esc(s.name)} (${esc(s.email)}). Products, sales and other business records are kept when accounts are deleted.</p>`
            ) +
            panel(
                'Delete my account',
                `<p class="muted">Removes your admin account and signs you out. If no other admin exists, nobody can manage the app until a new admin signs up.</p>` +
                form(
                    'delMe',
                    inp('password', 'Confirm your password', 'password'),
                    'Delete my account'
                ).replace('class="btn"', 'class="btn danger"')
            ),

        stock: () => addV('Add kitchen stock'),
        baked: () => addV('Record baked products')
    };


    const log = (k, o) => db.set(k, [...db.get(k), o]);

    const by = {
        by: s.email,
        byName: s.name,
        date: day()
    };

    const NT = () => db.get('notes').filter(n =>
        n.to === R || n.to === s.email
    );

    const note = (to, t, sale) =>
        log('notes', {
            id: uid(),
            to,
            text: t,
            sale,
            date: day(),
            time: tm(),
            read: false
        });

    const SUB = {
        dashboard: "Today's overview",
        notifications: 'Alerts and updates for you',
        newadmin: 'Create another administrator account',
        profile: 'Your photo and personal details'
    };

    const prod = id => {
        const p = PR().find(x => String(x.id) === String(id));

        if (!p) throw Error('Choose a product');

        return [PRODS, p];
    };

    const markAtt = (email, method) => {
        const u = U().find(x => x.email === email);

        if (!u) throw Error('Staff account not found');

        if (u.excusedUntil >= day()) {
            throw Error('Excused until ' + u.excusedUntil);
        }

        if (db.get('att').some(a => a.email === email && a.date === day())) {
            throw Error('Already marked present today');
        }

        log('att', {
            email,
            name: u.name,
            date: day(),
            time: tm(),
            method
        });

        if (method === 'Admin') {
            note(email, 'The admin marked you present today');
        }

        return 'Attendance marked';
    };

    const pw = async f => {
        if (await hash(f.password) !== U().find(x =>
            x.email === s.email
        )?.pw) {
            throw Error('Wrong password');
        }
    };

    let arg = '';

    /* Profiles of other users, fetched by the admin from Flask. Memory only. */
    const VP = {};

    const loadUserProfile = async id => {
        const c = VP[id];

        if (c && (c.loading || Date.now() - c.at < 30000)) return;

        VP[id] = { loading: true, at: Date.now() };

        try {
            const response = await fetch('/api/users/' + encodeURIComponent(id) + '/profile');
            const data = await response.json().catch(() => ({}));

            VP[id] = (response.ok && data.success)
                ? { profile: data.profile, at: Date.now() }
                : { error: data.message || 'Could not load this profile', at: Date.now() };
        } catch (e) {
            VP[id] = { error: 'Could not load this profile', at: Date.now() };
        }

        if (arg === String(id)) render();
    };
    let cart = [];

    let payMethod = 'Cash';

    /* Sales records paging (kept in memory) */
    let salesPage = 1;
    let pageSize = 10;

    const pager = (total, pages) => {
        const from = total ? (salesPage - 1) * pageSize + 1 : 0;
        const to = Math.min(total, salesPage * pageSize);

        let nums = [];

        if (pages <= 7) {
            nums = Array.from({ length: pages }, (_, i) => i + 1);
        } else if (salesPage <= 4) {
            nums = [1, 2, 3, 4, 5, '…', pages];
        } else if (salesPage >= pages - 3) {
            nums = [1, '…', pages - 4, pages - 3, pages - 2, pages - 1, pages];
        } else {
            nums = [1, '…', salesPage - 1, salesPage, salesPage + 1, '…', pages];
        }

        const btns = nums.map(n =>
            n === '…'
                ? '<span class="pg-gap">…</span>'
                : `<button class="pg${n === salesPage ? ' on' : ''}" data-act="page" data-id="${n}" aria-label="Page ${n}"${n === salesPage ? ' aria-current="page"' : ''}>${n}</button>`
        ).join('');

        return `
            <div class="pager">
                <p class="muted">Showing ${from}–${to} of ${total}</p>
                <div class="pg-nav">
                    <button class="pg" data-act="page" data-id="${salesPage - 1}"${salesPage <= 1 ? ' disabled' : ''} aria-label="Previous page">‹ Prev</button>
                    ${btns}
                    <button class="pg" data-act="page" data-id="${salesPage + 1}"${salesPage >= pages ? ' disabled' : ''} aria-label="Next page">Next ›</button>
                </div>
                <label class="pg-size">Rows
                    <select id="psize">${[10, 25, 50].map(n => `<option${n === pageSize ? ' selected' : ''}>${n}</option>`).join('')}</select>
                </label>
            </div>`;
    };

    /* Receipts fetched from Flask (cashier only), memory only */
    const RC = {};

    const loadReceipt = async id => {
        const c = RC[id];

        if (c && (c.loading || c.data || Date.now() - c.at < 10000)) return;

        RC[id] = { loading: true };

        try {
            RC[id] = { data: await api('/api/sales/' + encodeURIComponent(id) + '/receipt') };
        } catch (e) {
            RC[id] = { error: e.message, at: Date.now() };
        }

        if (arg === String(id)) render();
    };

    /* Decorative bars made from the receipt number (not a scannable code) */
    const barcode = txt => {
        let x = 4;
        let out = '';

        (String(txt) + 'BLUERICH').split('').flatMap(ch => {
            const c = ch.charCodeAt(0);
            return [1 + (c & 3), 1 + ((c >> 2) & 3), 1 + ((c >> 4) & 1), 1 + ((c >> 5) & 1)];
        }).forEach((w, i) => {
            if (i % 2 === 0) out += `<rect x="${x}" y="0" width="${w}" height="46"/>`;
            x += w;
        });

        return `<svg class="rc-bars" viewBox="0 0 ${x + 4} 46" preserveAspectRatio="none" aria-hidden="true">${out}</svg>`;
    };

    const rc = R === 'cashier';

    const A = {

        async addProduct(f) {
            const d = await post('/api/products/add', {
                name: f.name.trim(),
                cat: f.cat,
                price: f.price,
                quantity: Number(f.qty)
            });

            await loadProducts();

            return d.message || 'Product saved';
        },

        async adjust(f) {
            const d = await post('/api/products/correct-stock', {
                product_id: Number(f.pid),
                new_quantity: Number(f.qty),
                reason: f.reason.trim()
            });

            await Promise.all([loadProducts(), loadHistory()]);

            return d.message || 'Stock updated and logged';
        },

        addItem(f) {
            const [, p] = prod(f.pid);
            const q = +f.qty;
            const c = cart.find(x => x.pid === p.id);
            const h = c ? c.qty : 0;

            if (q < 1 || h + q > p.qty) {
                throw Error('Only ' + (p.qty - h) + ' more in stock');
            }

            c ? c.qty += q : cart.push({
                pid: p.id,
                name: p.name,
                price: p.price,
                qty: q
            });

            return 'Item added';
        },

        expense(f) {
            const amount = +f.amount;

            if (!(amount > 0)) throw Error('Enter the amount');

            let rec = { ...by, amount };

            if (f.pid) {
                const [, p] = prod(f.pid);
                const q = Math.floor(+f.qty);

                if (!(q >= 1)) throw Error('Enter the quantity of this product');

                rec = { ...rec, item: p.name, type: 'Product', pid: p.id, qty: q };

            } else {
                const item = (f.item || '').trim();

                if (!item) throw Error('Pick a product or say what the expense was for');

                rec = { ...rec, item, type: 'General' };
            }

            log('exp', rec);

            return 'Expense saved';
        },

        async addStock(f) {
            const d = await post('/api/products/add-stock', {
                product_id: Number(f.pid),
                quantity: Number(f.qty)
            });

            await loadProducts();

            return d.message || 'Stock added';
        },

        verify(f) {
            const [, p] = prod(f.pid);
            const c = +f.cnt;

            log('verifs', {
                ...by,
                id: uid(),
                name: p.name,
                pid: p.id,
                exp: p.qty,
                cnt: c,
                status: c === p.qty ? 'Matched' : 'Discrepancy'
            });

            if (c !== p.qty) {
                note('admin', 'Stock discrepancy on ' + p.name +
                    ': expected ' + p.qty + ', counted ' + c);
            }

            return c === p.qty
                ? 'Counts match'
                : 'Discrepancy reported to admin';
        },

        async createAdmin(f) {
            if (f.password !== f.confirm) {
                throw Error("Passwords don't match");
            }

            const response = await fetch('/api/admins/create', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name: f.name.trim(),
                    email: f.email.trim(),
                    password: f.password,
                    confirm: f.confirm,
                    admin_password: f.admin_password
                })
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok || !data.success) {
                throw Error(data.message || 'Failed to create admin!');
            }

            /* Reload the account list from Flask (memory only) so the new admin shows up. */
            try {
                const r = await fetch('/api/users');
                const d = r.ok ? await r.json() : null;

                if (d && Array.isArray(d.users)) USERS = d.users;
            } catch (e) { }

            return data.message || 'Admin created';
        },

        async delMe(f) {
            const response = await fetch('/api/account/delete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    password: f.password
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw Error(data.message || 'Failed to delete account!')
            }

            window.location.href = '/signin';

            return data.message
        },

        async profile(f) {
            const name = f.name.trim();

            if (!name) throw Error('Name is required');

            const body = {
                name,
                phone: f.phone.trim(),
                address: f.address.trim(),
                about: f.about.trim()
            };

            const response = await fetch('/api/profile/update', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok || !data.success) {
                throw Error(data.message || 'Could not save profile');
            }

            Object.assign(MP, body);

            const me_ = USERS.find(x => x.email === s.email);
            if (me_) me_.name = name;

            s.name = by.byName = name;

            return data.message || 'Profile saved';
        },

        hand(f) {
            const [, p] = prod(f.pid);

            log('hand', {
                ...by,
                id: uid(),
                name: p.name,
                exp: p.qty,
                cnt: +f.cnt,
                status: 'Pending'
            });

            return 'Handover submitted';
        }
    };


    const C = {

        mark: b => markAtt(b.dataset.id, 'Admin'),

        here: () => new Promise((ok, no) => {
            if (!navigator.geolocation) {
                return no(Error('Location not supported. Ask the admin to mark you present.'));
            }

            navigator.geolocation.getCurrentPosition(
                () => {
                    try {
                        ok(markAtt(s.email, 'GPS'));
                    } catch (x) {
                        no(x);
                    }
                },
                () => no(Error('Location failed. Ask the admin to mark you present.')),
                { timeout: 8000 }
            );
        }),

        excuse(b) {
            const n = Math.floor(+b.previousElementSibling.value);

            if (!(n >= 1 && n <= 30)) {
                throw Error('Enter 1 to 30 days');
            }

            const d = new Date();
            d.setDate(d.getDate() + n);

            setX(b.dataset.id, { excusedUntil: d.toISOString().slice(0, 10) });

            note(b.dataset.id, 'You have been excused for ' + n + ' days');

            return 'Excused for ' + n + ' days';
        },

        async resolve(b) {
            const v = db.get('verifs');
            const x = v.find(i => i.id === b.dataset.id);
            const r = prompt('Reason for the correction?');

            if (!r) throw Error('A reason is required');

            await post('/api/products/correct-stock', {
                product_id: Number(x.pid),
                new_quantity: x.cnt,
                reason: r
            });

            x.status = 'Resolved';
            db.set('verifs', v);

            note('manager', 'Stock corrected for ' + x.name);

            await Promise.all([loadProducts(), loadHistory()]);

            return 'Stock corrected';
        },

        async delUser(b) {
            const email = b.dataset.id;

            const response = await fetch('/api/users/delete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email: email })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw Error(data.message || 'Failed to delete account!');
            }

            return data.message;
        },

        async rmpic() {
            const response = await fetch('/api/profile/remove-picture', {
                method: 'POST'
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok || !data.success) {
                throw Error(data.message || 'Could not remove photo');
            }

            MP.profile_pic = null;

            return data.message || 'Photo removed';
        },

        readall() {
            const a = db.get('notes');

            a.forEach(n => {
                if (n.to === R || n.to === s.email) {
                    n.read = true;
                }
            });

            db.set('notes', a);

            return 'All marked as read';
        },

        readone(b) {
            const a = db.get('notes');
            const n = a.find(i => i.id === b.dataset.id);

            n.read = !n.read;
            db.set('notes', a);
        },

        page(b) {
            salesPage = Math.max(1, +b.dataset.id || 1);
        },

        rmItem(b) {
            cart.splice(+b.dataset.id, 1);
        },

        clearCart() {
            cart = [];
        },

        print() {
            window.print();
        },

        openread(b) {
            const a = db.get('notes');
            a.find(i => i.id === b.dataset.id).read = true;
            db.set('notes', a);
        },

        async checkout() {
            if (!cart.length) {
                throw Error('Add at least one item');
            }

            const d = await post('/api/sales/create', {
                payment_method: payMethod,
                items: cart.map(c => ({
                    product_id: Number(c.pid),
                    quantity: c.qty
                }))
            });

            cart = [];

            await Promise.all([loadProducts(), loadSales()].map(p => p.catch(() => { })));

            if (R === 'cashier') {
                location.hash = 'receipt/' + d.sale_id;
            }

            return 'Sale R' + String(d.sale_id).padStart(4, '0') + ' saved: ' + N(d.total_amount);
        },

        accept(b) {
            const h = db.get('hand');
            const x = h.find(i => i.id === b.dataset.id);

            x.status = 'Accepted';

            note(x.by, s.name + ' accepted your handover of ' + x.name);

            db.set('hand', h);

            return 'Handover accepted';
        }
    };


    const nav = NAV[R];

    const sb = $('.sidebar');
    const mb = $('#menu');
    const sc = $('#scrim');

    const tg = o => {
        sb.classList.toggle('open', o);
        sc.classList.toggle('show', o);
        mb.classList.toggle('on', o);
        mb.setAttribute('aria-expanded', o);
    };

    mb.onclick = () => tg(!sb.classList.contains('open'));
    sc.onclick = () => tg(false);

    $('#nav').addEventListener('click', e => {
        if (e.target.closest('a')) tg(false);
    });

    addEventListener('keydown', e => e.key === 'Escape' && tg(false));
    addEventListener('resize', () => innerWidth > 820 && tg(false));

    $('.side-foot').addEventListener('click', e => {
        if (e.target.closest('a')) tg(false);
    });

    $('#bell').onclick = () => {
        location.hash = 'notifications';
        tg(false);
    };

    $('#bi').innerHTML = ic('notifications');
    $('#logout').innerHTML = ic('signout') + '<span>Sign out</span>';
    $('#mail').textContent = s.email;
    $('#portal').textContent = R[0].toUpperCase() + R.slice(1) + ' Portal';

    const setTh = t => {
        localStorage.setItem('bl_theme', t);
        document.documentElement.dataset.theme = t;
        $('#theme').innerHTML = ic(t === 'light' ? 'sun' : 'moon');
    };

    $('#theme').onclick = () =>
        setTh(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light');

    setTh(document.documentElement.dataset.theme);

    let gearAng = 0;

    if (R === 'admin') {
        const gear = document.createElement('button');

        gear.className = 'icon-btn';
        gear.id = 'gear';
        gear.setAttribute('aria-label', 'Settings');
        gear.innerHTML = ic('settings');

        gear.onclick = () => {
            gearAng += 360;
            gear.firstElementChild.style.transform = 'rotate(' + gearAng + 'deg)';
            location.hash = 'settings';
            tg(false);
        };

        $('#theme').before(gear);
    }


    const bell = () => {
        const un = NT().filter(n => !n.read).length;
        const dt = $('#dot');

        dt.textContent = un > 9 ? '9+' : un;
        dt.hidden = !un;
    };

    /* Cashiers: look for new sales by other staff every 20 seconds and notify */
    const pollSales = async () => {
        try {
            await loadSales();
        } catch (e) {
            return;
        }

        const key = 'seen_sale_' + s.id;
        const max = SALES.reduce((m, x) => Math.max(m, x.id), 0);
        const seen = db.get(key, null);

        db.set(key, max);

        if (seen === null) return;

        const fresh = SALES.filter(x => x.id > seen && x.byName !== s.name);

        if (!fresh.length) return;

        fresh.forEach(x => note('cashier', 'New sale ' + x.no + ' by ' + x.byName + ' (' + N(x.total) + ')', x.id));

        toast(fresh.length === 1 ? 'New sale to print a receipt for' : fresh.length + ' new sales to print receipts for');
        bell();

        if (['notifications', 'sales', 'dashboard'].includes(location.hash.slice(1).split('/')[0] || 'dashboard')) {
            render();
        }
    };

    function render(anim) {
        const [v0, a0] = location.hash.slice(1).split('/');

        const v = nav.includes(v0) || (v0 === 'receipt' && rc)
            ? v0
            : 'dashboard';

        const el = $('#view');
        const cu = U().find(x => x.email === s.email) || {};

        const on = v === 'profile' && a0 && R === 'admin'
            ? 'accounts'
            : v === 'receipt'
                ? 'sales'
                : v;

        arg = a0 || '';

        $('#nav').innerHTML = nav
            .filter(k => k !== 'profile' && k !== 'settings')
            .map(k => `
                <a href="#${k}" class="${k === on ? 'active' : ''}">
                    ${ic(k)}
                    <span>${LBL[k]}</span>
                </a>
            `).join('');

        $('#prof').className =
            v === 'profile' && on === 'profile' ? 'active' : '';

        $('#prof').innerHTML = ic('profile') + '<span>Profile</span>';

        const gb = $('#gear');
        if (gb) gb.classList.toggle('active', v === 'settings');

        $('#sub').textContent = SUB[v] || '';

        bell();

        $('#title').textContent =
            on === 'accounts' && v === 'profile'
                ? 'Staff Profile'
                : LBL[v];

        $('#who').innerHTML =
            (cu.pic ? `<img class="av" src="${cu.pic}" alt="">` : '') +
            esc(s.name) + ' · ' + R;

        el.innerHTML = V[v]();
        addEyes(el);
        addSelects(el);

        if (v === 'receipt' && arg) loadReceipt(arg);

        if (v === 'profile' && R === 'admin' && arg && arg !== String(s.id)) {
            loadUserProfile(arg);
        }

        if (anim) {
            el.classList.remove('fade');
            void el.offsetWidth;
            el.classList.add('fade');
        }
    }


    document.addEventListener('submit', async e => {
        const a = e.target.dataset.do;

        if (!a) return;

        e.preventDefault();

        try {
            toast(await A[a](Object.fromEntries(new FormData(e.target))));
            render();
        } catch (x) {
            toast(x.message);
        }
    });


    document.addEventListener('click', async e => {
        const b = e.target.closest('[data-act]');

        if (!b) return;

        try {
            const m = await C[b.dataset.act](b);

            if (m) toast(m);
        } catch (x) {
            toast(x.message);
        }

        render();
    });


    document.addEventListener('change', e => {
        if (e.target.id === 'pay') payMethod = e.target.value;

        if (e.target.id === 'psize') {
            pageSize = +e.target.value;
            salesPage = 1;
            render();
        }

        const m = e.target.dataset.shift;

        if (m) {
            setX(m, { shift: e.target.value });

            note(m, 'Your shift is now ' + e.target.value);

            toast('Shift updated');
        }
    });


    document.addEventListener('input', e => {
        const f = e.target.closest('[data-do=sell]');

        if (f) {
            const p = PR().find(x => x.id === f.pid.value);

            $('#tot').textContent = p
                ? 'Total: ' + N(p.price * (+f.qty.value || 0))
                : '';
        }
    });


    document.addEventListener('input', e => {
        if (e.target.dataset.filter === undefined) return;

        const q = e.target.value.toLowerCase();

        document.querySelectorAll('#view tr').forEach(r => {
            if (!r.querySelector('th')) {
                r.hidden = !r.textContent.toLowerCase().includes(q);
            }
        });
    });


    document.addEventListener('change', e => {
        const f = e.target.files && e.target.files[0];

        if (e.target.dataset.pic === undefined || !f) return;

        if (!f.type.startsWith('image/')) {
            return toast('Choose an image file');
        }

        const img = new Image();

        img.onload = () => {
            const c = document.createElement('canvas');
            const z = Math.min(img.width, img.height);

            c.width = c.height = 400;

            c.getContext('2d').drawImage(
                img, (img.width - z) / 2, (img.height - z) / 2, z, z, 0, 0, 400, 400
            );

            c.toBlob(async blob => {
                try {
                    const fd = new FormData();
                    fd.append('profile_pic', blob, 'profile.jpg');

                    const response = await fetch('/api/profile/upload-picture', {
                        method: 'POST',
                        body: fd
                    });

                    const data = await response.json().catch(() => ({}));

                    if (!response.ok || !data.success) {
                        throw Error(data.message || 'Could not upload photo');
                    }

                    MP.profile_pic = '/uploads/' + data.profile_pic;

                    toast(data.message || 'Photo updated');
                    render();
                } catch (x) {
                    toast(x.message);
                }
            }, 'image/jpeg', 0.85);
        };

        img.onerror = () => toast('Could not read that image');
        img.src = URL.createObjectURL(f);
    });


    /* LOGOUT */

    $('#logout').onclick = async () => {
        try {
            const response = await fetch('/api/logout', {
                method: 'POST'
            });

            const result = await response.json();

            localStorage.removeItem('bl_session');

            window.location.href = result.redirect || '/signin';

        } catch (error) {
            toast('Could not sign out. Please try again.');
        }
    };


    window.addEventListener('hashchange', render);

    render(1);

    if (R === 'cashier') {
        pollSales();
        setInterval(pollSales, 20000);
    }
}


if (P !== 'signin' && P !== 'signup') {

    fetch('/api/session')
        .then(response => response.json())
        .then(data => {

            if (!data.authenticated) {
                window.location.href = '/signin';
                return;
            }

            const user = data.user;

            const routes = {
                admin: '/admin',
                sales: '/sales_account',
                manager: '/manager',
                cashier: '/cashier',
                kitchen: '/kitchen_account',
                bakery: '/bakery_account'
            };

            const currentRoute = routes[user.role];

            if (!currentRoute || currentRoute !== window.location.pathname) {
                window.location.href = currentRoute || '/signin';
                return;
            }

            localStorage.removeItem('bl_users');
            localStorage.removeItem('bl_profiles');
            ['bl_products', 'bl_sales', 'bl_fixes', 'bl_adds'].forEach(k => localStorage.removeItem(k));

            USERS = [user];


            const loadProfile = fetch('/api/profile')
                .then(r => (r.ok ? r.json() : null))
                .then(d => {
                    if (d && d.profile) MP = d.profile;
                })
                .catch(() => { });

            const loadUsers = fetch('/api/users')
                .then(r => (r.ok ? r.json() : null))
                .then(d => {
                    if (d && Array.isArray(d.users)) USERS = d.users;
                })
                .catch(() => { });

            const loads = [loadProfile, loadUsers, loadProducts().catch(() => { })];

            if (['admin', 'manager', 'cashier', 'sales'].includes(user.role)) {
                loads.push(loadSales().catch(() => { }));
            }

            if (user.role === 'admin') {
                loads.push(loadHistory().catch(() => { }));
            }

            Promise.all(loads).finally(() => app(user));

            return;

        })
        .catch(() => {
            window.location.href = '/signin';
        });
}
