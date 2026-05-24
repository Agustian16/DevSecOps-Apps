document.addEventListener('DOMContentLoaded', function() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (el) {
        return new bootstrap.Tooltip(el);
    });
    setTimeout(function() {
        document.querySelectorAll('.alert').forEach(function(el) {
            var bsAlert = new bootstrap.Alert(el);
            setTimeout(function() { bsAlert.close(); }, 5000);
        });
    }, 100);
});
