/* global window, document, URLSearchParams, bootstrap */
(function () {
  "use strict";

  if (typeof window.jQuery === "undefined") {
    return;
  }

  var $ = window.jQuery;
  var STORAGE_KEY = "pda_adminlte_prefs_v1";

  var NAVBAR_SKIN_MAP = {
    "navbar-white navbar-light": { theme: "light", cls: "bg-body" },
    "navbar-dark navbar-gray-dark": { theme: "dark", cls: "bg-dark" },
    "navbar-primary": { theme: "dark", cls: "bg-primary" },
    "navbar-indigo": { theme: "dark", cls: "pda-bg-indigo" },
    "navbar-navy": { theme: "dark", cls: "pda-bg-navy" },
    "navbar-teal": { theme: "dark", cls: "pda-bg-teal" },
    "navbar-info": { theme: "light", cls: "bg-info" },
    "navbar-warning": { theme: "light", cls: "bg-warning" },
    "bg-body": { theme: "light", cls: "bg-body" },
    "bg-dark": { theme: "dark", cls: "bg-dark" },
    "bg-primary": { theme: "dark", cls: "bg-primary" },
    "bg-indigo": { theme: "dark", cls: "pda-bg-indigo" },
    "bg-navy": { theme: "dark", cls: "pda-bg-navy" },
    "bg-teal": { theme: "dark", cls: "pda-bg-teal" },
    "bg-info": { theme: "light", cls: "bg-info" },
    "bg-warning": { theme: "light", cls: "bg-warning" },
  };

  var NAVBAR_ALL_CLASSES = [
    "bg-body",
    "bg-body-tertiary",
    "bg-dark",
    "bg-primary",
    "bg-info",
    "bg-warning",
    "pda-bg-indigo",
    "pda-bg-navy",
    "pda-bg-teal",
  ];

  var SIDEBAR_SKIN_MAP = {
    "sidebar-dark-primary": { theme: "dark", cls: "bg-body-secondary" },
    "sidebar-dark-navy": { theme: "dark", cls: "pda-bg-navy" },
    "sidebar-dark-indigo": { theme: "dark", cls: "pda-bg-indigo" },
    "sidebar-dark-teal": { theme: "dark", cls: "pda-bg-teal" },
    "sidebar-dark-info": { theme: "dark", cls: "pda-bg-slate-info" },
    "sidebar-light-primary": { theme: "light", cls: "bg-body-secondary" },
    "sidebar-light-indigo": { theme: "light", cls: "bg-body-tertiary" },
    "sidebar-light-teal": { theme: "light", cls: "bg-body-tertiary" },
  };

  var SIDEBAR_ALL_CLASSES = [
    "bg-body-secondary",
    "bg-body-tertiary",
    "bg-dark",
    "pda-bg-navy",
    "pda-bg-indigo",
    "pda-bg-teal",
    "pda-bg-slate-info",
  ];

  var ACCENT_CLASSES = [
    "accent-primary",
    "accent-indigo",
    "accent-navy",
    "accent-teal",
    "accent-info",
    "accent-success",
    "accent-warning",
    "accent-danger",
  ];

  var DEFAULTS = {
    darkMode: false,
    headerFixed: false,
    sidebarFixed: false,
    footerFixed: false,
    sidebarCollapse: false,
    sidebarNoExpand: false,
    navIndent: false,
    navCompact: false,
    navFlat: false,
    textSm: false,
    navbarSkin: "navbar-white navbar-light",
    sidebarSkin: "sidebar-dark-primary",
    accentSkin: "",
  };

  function readPrefs() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        return Object.assign({}, DEFAULTS);
      }
      var parsed = JSON.parse(raw);
      return Object.assign({}, DEFAULTS, parsed || {});
    } catch (_err) {
      return Object.assign({}, DEFAULTS);
    }
  }

  function savePrefs(prefs) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs));
    } catch (_err) {
      /* Storage may be unavailable in private browsing */
    }
  }

  function applyPrefs(prefs) {
    var dark = Boolean(prefs.darkMode);
    var $body = $("body");
    var $navbar = $(".app-header");
    var $sidebar = $(".app-sidebar");
    var $navMenu = $(".sidebar-menu, .nav-sidebar");

    document.documentElement.setAttribute(
      "data-bs-theme",
      dark ? "dark" : "light",
    );

    $body.toggleClass("dark-mode", dark);
    $body.toggleClass("fixed-header", Boolean(prefs.headerFixed));
    $body.toggleClass("layout-fixed", Boolean(prefs.sidebarFixed));
    $body.toggleClass("fixed-footer", Boolean(prefs.footerFixed));
    $body.toggleClass("sidebar-collapse", Boolean(prefs.sidebarCollapse));
    $body.toggleClass("sidebar-without-hover", Boolean(prefs.sidebarNoExpand));
    $body.toggleClass("nav-indent", Boolean(prefs.navIndent));
    $body.toggleClass("nav-compact", Boolean(prefs.navCompact));
    $body.toggleClass("nav-flat", Boolean(prefs.navFlat));
    $body.toggleClass("text-sm", Boolean(prefs.textSm));

    $navMenu.toggleClass("nav-child-indent", Boolean(prefs.navIndent));
    $navMenu.toggleClass("nav-compact", Boolean(prefs.navCompact));
    $navMenu.toggleClass("nav-flat", Boolean(prefs.navFlat));

    if ($navbar.length) {
      $navbar.removeClass(NAVBAR_ALL_CLASSES.join(" "));
      var navSpec =
        NAVBAR_SKIN_MAP[prefs.navbarSkin] ||
        NAVBAR_SKIN_MAP[DEFAULTS.navbarSkin];
      if (dark && prefs.navbarSkin === DEFAULTS.navbarSkin) {
        navSpec = { theme: "dark", cls: "bg-body-tertiary" };
      }
      $navbar.attr("data-bs-theme", navSpec.theme).addClass(navSpec.cls);
    }

    if ($sidebar.length) {
      $sidebar.removeClass(SIDEBAR_ALL_CLASSES.join(" "));
      var sideSpec =
        SIDEBAR_SKIN_MAP[prefs.sidebarSkin] ||
        SIDEBAR_SKIN_MAP[DEFAULTS.sidebarSkin];
      $sidebar.attr("data-bs-theme", sideSpec.theme).addClass(sideSpec.cls);
    }

    $body.removeClass(ACCENT_CLASSES.join(" "));
    if (prefs.accentSkin) {
      $body.addClass(prefs.accentSkin);
    }

    var $toggleBtn = $("#pda-dark-mode-toggle");
    if ($toggleBtn.length) {
      $toggleBtn.attr("aria-pressed", dark ? "true" : "false");
      $toggleBtn
        .find("i")
        .toggleClass("fa-moon", !dark)
        .toggleClass("fa-sun", dark);
    }

    $("#pda-opt-dark-mode").prop("checked", dark);
    $("#pda-opt-header-fixed").prop("checked", Boolean(prefs.headerFixed));
    $("#pda-opt-sidebar-fixed").prop("checked", Boolean(prefs.sidebarFixed));
    $("#pda-opt-footer-fixed").prop("checked", Boolean(prefs.footerFixed));
    $("#pda-opt-sidebar-collapse").prop(
      "checked",
      Boolean(prefs.sidebarCollapse),
    );
    $("#pda-opt-sidebar-no-expand").prop(
      "checked",
      Boolean(prefs.sidebarNoExpand),
    );
    $("#pda-opt-nav-indent").prop("checked", Boolean(prefs.navIndent));
    $("#pda-opt-nav-compact").prop("checked", Boolean(prefs.navCompact));
    $("#pda-opt-nav-flat").prop("checked", Boolean(prefs.navFlat));
    $("#pda-opt-text-sm").prop("checked", Boolean(prefs.textSm));
    $("#pda-opt-navbar-skin").val(prefs.navbarSkin || DEFAULTS.navbarSkin);
    $("#pda-opt-sidebar-skin").val(prefs.sidebarSkin || DEFAULTS.sidebarSkin);
    $("#pda-opt-accent-skin").val(prefs.accentSkin || "");
  }

  function _getToastContainer(position) {
    var posClasses = {
      topRight: "top-0 end-0",
      topLeft: "top-0 start-0",
      bottomRight: "bottom-0 end-0",
      bottomLeft: "bottom-0 start-0",
    };
    var posCls = posClasses[position] || posClasses.topRight;
    var container = document.getElementById("pda-toast-container");
    if (!container) {
      container = document.createElement("div");
      container.id = "pda-toast-container";
      container.style.zIndex = "1090";
      document.body.appendChild(container);
    }
    container.className = "toast-container position-fixed p-3 " + posCls;
    return container;
  }

  window.pdaToast = function (options) {
    var opts = Object.assign(
      {
        title: "PowerDNS-Admin",
        body: "",
        class: "text-bg-info",
        autohide: true,
        delay: 4000,
        position: "topRight",
      },
      options || {},
    );

    if (typeof bootstrap === "undefined" || !bootstrap.Toast) {
      return;
    }

    var container = _getToastContainer(opts.position);
    var toastEl = document.createElement("div");
    var variant = String(opts.class || "text-bg-info").replace(
      /\bbg-(info|success|warning|danger|primary|secondary|dark)\b/g,
      "text-bg-$1",
    );
    toastEl.className = "toast border-0 " + variant;
    toastEl.setAttribute("role", "alert");
    toastEl.setAttribute("aria-live", "assertive");
    toastEl.setAttribute("aria-atomic", "true");

    var header = document.createElement("div");
    header.className = "toast-header";
    var strong = document.createElement("strong");
    strong.className = "me-auto";
    strong.textContent = String(opts.title || "PowerDNS-Admin");
    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn-close";
    closeBtn.setAttribute("data-bs-dismiss", "toast");
    closeBtn.setAttribute("aria-label", "Close");
    header.appendChild(strong);
    header.appendChild(closeBtn);

    var body = document.createElement("div");
    body.className = "toast-body";
    body.textContent = String(opts.body || "");

    toastEl.appendChild(header);
    toastEl.appendChild(body);
    container.appendChild(toastEl);

    toastEl.addEventListener("hidden.bs.toast", function () {
      toastEl.remove();
    });

    bootstrap.Toast.getOrCreateInstance(toastEl, {
      autohide: Boolean(opts.autohide),
      delay: Number(opts.delay) || 4000,
    }).show();
  };

  $(function () {
    var prefs = readPrefs();
    applyPrefs(prefs);

    var $preloader = $(".preloader");
    if ($preloader.length) {
      window.setTimeout(function () {
        $preloader.css("height", 0);
        $preloader.children().hide();
      }, 150);
    }

    var $backToTop = $("#pda-back-to-top");
    if ($backToTop.length) {
      $(window).on("scroll.pdaBackToTop", function () {
        if ($(this).scrollTop() > 240) {
          $backToTop.removeClass("d-none");
        } else {
          $backToTop.addClass("d-none");
        }
      });
      $backToTop.on("click", function (event) {
        event.preventDefault();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    $(document).on("click", "#pda-dark-mode-toggle", function () {
      prefs.darkMode = !prefs.darkMode;
      savePrefs(prefs);
      applyPrefs(prefs);
    });

    var booleanMappings = {
      "#pda-opt-dark-mode": "darkMode",
      "#pda-opt-header-fixed": "headerFixed",
      "#pda-opt-sidebar-fixed": "sidebarFixed",
      "#pda-opt-footer-fixed": "footerFixed",
      "#pda-opt-sidebar-collapse": "sidebarCollapse",
      "#pda-opt-sidebar-no-expand": "sidebarNoExpand",
      "#pda-opt-nav-indent": "navIndent",
      "#pda-opt-nav-compact": "navCompact",
      "#pda-opt-nav-flat": "navFlat",
      "#pda-opt-text-sm": "textSm",
    };

    Object.keys(booleanMappings).forEach(function (selector) {
      $(document).on("change", selector, function () {
        var key = booleanMappings[selector];
        prefs[key] = $(this).is(":checked");
        savePrefs(prefs);
        applyPrefs(prefs);
      });
    });

    var selectMappings = {
      "#pda-opt-navbar-skin": "navbarSkin",
      "#pda-opt-sidebar-skin": "sidebarSkin",
      "#pda-opt-accent-skin": "accentSkin",
    };

    Object.keys(selectMappings).forEach(function (selector) {
      $(document).on("change", selector, function () {
        var key = selectMappings[selector];
        prefs[key] = $(this).val();
        savePrefs(prefs);
        applyPrefs(prefs);
      });
    });

    $(document).on("click", "#pda-customizer-reset", function () {
      prefs = Object.assign({}, DEFAULTS);
      savePrefs(prefs);
      applyPrefs(prefs);
    });

    // Navbar search filter when targeting Dashboard
    if (
      window.location.search &&
      window.location.pathname.indexOf("/dashboard") === 0
    ) {
      var qParam = new URLSearchParams(window.location.search).get("q");
      if (qParam) {
        window.setTimeout(function () {
          var $dtSearch = $("div.dataTables_filter input, div.dt-search input");
          if ($dtSearch.length) {
            $dtSearch.val(qParam).trigger("keyup").trigger("input");
          }
        }, 150);
      }
    }
  });
})();
