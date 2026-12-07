/* global $, document, window */
(function () {
  "use strict";

  $(document).on("click", ".dashboard-remove-zone", function (event) {
    event.preventDefault();
    var trigger = $(this);
    var domain = trigger.attr("data-domain") || "";
    var displayName = trigger.attr("data-display-name") || domain;

    $("#delete_zone_domain").val(domain);
    $("#delete_zone_name").text(displayName);
    $("#delete_zone_error").text("").addClass("d-none");
    $("#button_delete_zone_confirm").prop("disabled", false);
    window.pdaShowModal("#modal_delete_zone");
  });

  $(document).on("click", "#button_delete_zone_confirm", function () {
    var confirmBtn = $(this);
    var domain = $("#delete_zone_domain").val();
    var removeUrl = $("#delete_zone_url").val();
    var csrfToken = $("#delete_zone_csrf_token").val();
    var errorBox = $("#delete_zone_error");

    if (!domain || !removeUrl) {
      return;
    }

    confirmBtn.prop("disabled", true);
    errorBox.text("").addClass("d-none");

    $.ajax({
      type: "POST",
      url: removeUrl,
      headers: {
        Accept: "application/json",
      },
      data: {
        domainid: domain,
        _csrf_token: csrfToken,
      },
      dataType: "json",
    })
      .done(function () {
        window.pdaHideModal("#modal_delete_zone");
        window.location.reload();
      })
      .fail(function (jqXHR) {
        var message = "Could not delete the zone.";
        try {
          var payload = JSON.parse(jqXHR.responseText);
          if (payload && payload.msg) {
            message = payload.msg;
          }
        } catch (_ignore) {
          /* Response may be empty or non-JSON */
        }
        errorBox.text(message).removeClass("d-none");
        confirmBtn.prop("disabled", false);
      });
  });
})();
