/* global window, document, URLSearchParams */
(function () {
  "use strict";

  if (typeof window.jQuery === "undefined") {
    return;
  }

  var $ = window.jQuery;
  var STORAGE_KEY = "pda_adminlte_prefs_v1";
  var NAVBAR_SKIN_CLASSES = [
    "navbar-white",
    "navbar-light",
    "navbar-dark",
    "navbar-primary",
    "navbar-navy",
    "navbar-indigo",
    "navbar-teal",
    "navbar-info",
    "navbar-gray-dark",
    "navbar-warning",
  ];
  var SIDEBAR_SKIN_CLASSES = [
    "sidebar-dark-primary",
    "sidebar-dark-navy",
    "sidebar-dark-indigo",
    "sidebar-dark-teal",
    "sidebar-dark-info",
    "sidebar-light-primary",
    "sidebar-light-indigo",
    "sidebar-light-teal",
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
    var $body = $("body");
    var $navbar = $(".main-header");
    var $sidebar = $(".main-sidebar");
    var $navMenu = $(".nav-sidebar");

    $body.toggleClass("dark-mode", Boolean(prefs.darkMode));
    $body.toggleClass("layout-navbar-fixed", Boolean(prefs.headerFixed));
    $body.toggleClass("layout-fixed", Boolean(prefs.sidebarFixed));
    $body.toggleClass("layout-footer-fixed", Boolean(prefs.footerFixed));
    $body.toggleClass("sidebar-collapse", Boolean(prefs.sidebarCollapse));
    $body.toggleClass("text-sm", Boolean(prefs.textSm));

    $sidebar.toggleClass("sidebar-no-expand", Boolean(prefs.sidebarNoExpand));
    $navMenu.toggleClass("nav-child-indent", Boolean(prefs.navIndent));
    $navMenu.toggleClass("nav-compact", Boolean(prefs.navCompact));
    $navMenu.toggleClass("nav-flat", Boolean(prefs.navFlat));

    $navbar.removeClass(NAVBAR_SKIN_CLASSES.join(" "));
    if (prefs.darkMode && prefs.navbarSkin === DEFAULTS.navbarSkin) {
      $navbar.addClass("navbar-dark navbar-gray-dark");
    } else if (prefs.navbarSkin) {
      $navbar.addClass(prefs.navbarSkin);
    }

    $sidebar.removeClass(SIDEBAR_SKIN_CLASSES.join(" "));
    if (prefs.sidebarSkin) {
      $sidebar.addClass(prefs.sidebarSkin);
    }

    $body.removeClass(ACCENT_CLASSES.join(" "));
    if (prefs.accentSkin) {
      $body.addClass(prefs.accentSkin);
    }

    var $toggleBtn = $("#pda-dark-mode-toggle");
    if ($toggleBtn.length) {
      $toggleBtn.attr("aria-pressed", prefs.darkMode ? "true" : "false");
      $toggleBtn
        .find("i")
        .toggleClass("fa-moon", !prefs.darkMode)
        .toggleClass("fa-sun", Boolean(prefs.darkMode));
    }

    $("#pda-opt-dark-mode").prop("checked", Boolean(prefs.darkMode));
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

  window.pdaToast = function (options) {
    var opts = Object.assign(
      {
        title: "PowerDNS-Admin",
        body: "",
        class: "bg-info",
        autohide: true,
        delay: 4000,
        position: "topRight",
      },
      options || {},
    );
    if (typeof $(document).Toasts === "function") {
      $(document).Toasts("create", opts);
    }
  };

  $(function () {
    var prefs = readPrefs();
    applyPrefs(prefs);

    // Preloader fadeout safety in case window load already fired
    var $preloader = $(".preloader");
    if ($preloader.length) {
      window.setTimeout(function () {
        $preloader.css("height", 0);
        $preloader.children().hide();
      }, 150);
    }

    // Scroll-to-top button visibility and action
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
        $("html, body").animate({ scrollTop: 0 }, 250);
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

    // Navbar search filter when targeting Dashboard without dedicated q handler
    if (
      window.location.search &&
      window.location.pathname.indexOf("/dashboard") === 0
    ) {
      var qParam = new URLSearchParams(window.location.search).get("q");
      if (qParam) {
        window.setTimeout(function () {
          var $dtSearch = $("div.dataTables_filter input");
          if ($dtSearch.length) {
            $dtSearch.val(qParam).trigger("keyup").trigger("input");
          }
        }, 150);
      }
    }
  });
})();
