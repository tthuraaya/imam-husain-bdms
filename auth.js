// ============================================================
// Al Husain BDMS — Shared Authentication Helper
// Loaded on every page (after lang.js). Handles JWT storage,
// role-based route guarding, and injecting the login/dashboard/
// logout controls into the header nav.
// ============================================================

// Change this if the API is deployed somewhere other than localhost.
const API_BASE = window.location.protocol === "file:"
    ? "http://127.0.0.1:8000"
    : `${window.location.protocol}//${window.location.hostname}:8000`;

function bdmsGetToken() { return localStorage.getItem("bdms_token"); }
function bdmsGetRole() { return localStorage.getItem("bdms_role"); }
function bdmsGetName() { return localStorage.getItem("bdms_name"); }
function bdmsIsLoggedIn() { return !!bdmsGetToken(); }

function bdmsSaveSession(token, role, name) {
    localStorage.setItem("bdms_token", token);
    localStorage.setItem("bdms_role", role);
    localStorage.setItem("bdms_name", name);
}

function bdmsClearSession() {
    localStorage.removeItem("bdms_token");
    localStorage.removeItem("bdms_role");
    localStorage.removeItem("bdms_name");
}

function bdmsAuthHeaders() {
    const token = bdmsGetToken();
    return token ? { "Authorization": `Bearer ${token}` } : {};
}

function bdmsLogout() {
    bdmsClearSession();
    window.location.href = "./login.html";
}

function bdmsDashboardUrlForRole(role) {
    switch (role) {
        case "donor": return "./donor.html";
        case "doctor": return "./doctor.html";
        case "volunteer":
        case "admin": return "./volunteer.html";
        default: return "./login.html";
    }
}

/** Call at the top of a protected page. Redirects to login if not authorized. */
function bdmsRequireRole(allowedRoles) {
    if (!bdmsIsLoggedIn() || !allowedRoles.includes(bdmsGetRole())) {
        window.location.href = "./login.html";
    }
}

/** Wraps fetch() and automatically handles 401s by logging the user out. */
async function bdmsAuthFetch(url, options = {}) {
    const headers = { ...(options.headers || {}), ...bdmsAuthHeaders() };
    const response = await fetch(url, { ...options, headers });
    if (response.status === 401) {
        bdmsClearSession();
        window.location.href = "./login.html";
        throw new Error("Session expired");
    }
    return response;
}

const BDMS_NAV_TEXT = {
    en: { dashboard: "My Dashboard", logout: "Log Out", login: "Log In", register: "Register" },
    ar: { dashboard: "لوحتي", logout: "تسجيل الخروج", login: "تسجيل الدخول", register: "التسجيل" },
};

/** Injects Login/Register or Dashboard/Logout controls into the page header. */
function bdmsInjectAuthNav() {
    const header = document.querySelector("header");
    if (!header) return;

    const lang = localStorage.getItem("preferredLang") || "en";
    const t = BDMS_NAV_TEXT[lang] || BDMS_NAV_TEXT.en;

    const existing = header.querySelector(".auth-nav");
    if (existing) existing.remove();

    const navWrap = document.createElement("div");
    navWrap.className = "auth-nav";

    if (bdmsIsLoggedIn()) {
        const namePill = document.createElement("span");
        namePill.className = "nav-user-pill";
        namePill.textContent = bdmsGetName() || "";

        const dashLink = document.createElement("a");
        dashLink.href = bdmsDashboardUrlForRole(bdmsGetRole());
        dashLink.className = "nav-link";
        dashLink.textContent = t.dashboard;

        const logoutBtn = document.createElement("button");
        logoutBtn.type = "button";
        logoutBtn.className = "nav-logout-btn";
        logoutBtn.textContent = t.logout;
        logoutBtn.addEventListener("click", bdmsLogout);

        navWrap.appendChild(namePill);
        navWrap.appendChild(dashLink);
        navWrap.appendChild(logoutBtn);
    } else {
        const loginLink = document.createElement("a");
        loginLink.href = "./login.html";
        loginLink.className = "nav-link";
        loginLink.textContent = t.login;

        const registerLink = document.createElement("a");
        registerLink.href = "./register.html";
        registerLink.className = "nav-link nav-link-primary";
        registerLink.textContent = t.register;

        navWrap.appendChild(loginLink);
        navWrap.appendChild(registerLink);
    }

    const langDropdown = header.querySelector(".lang-dropdown");
    if (langDropdown && langDropdown.parentElement === header) {
        header.insertBefore(navWrap, langDropdown);
    } else {
        header.appendChild(navWrap);
    }
}

// Re-render the nav whenever the language is switched, by wrapping the
// existing changeLanguage() function defined in lang.js.
document.addEventListener("DOMContentLoaded", () => {
    bdmsInjectAuthNav();
    if (typeof window.changeLanguage === "function" && !window.__bdmsLangWrapped) {
        const originalChangeLanguage = window.changeLanguage;
        window.changeLanguage = function (lang) {
            originalChangeLanguage(lang);
            bdmsInjectAuthNav();
        };
        window.__bdmsLangWrapped = true;
    }
});
