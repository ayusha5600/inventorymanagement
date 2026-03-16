// ==================== REPORTS PAGE ====================

function generateInventoryReport() {
    window.location.href = '/api/reports/inventory';
}

function generateSalesReport(period) {
    window.location.href = `/api/reports/sales?period=${period}`;
}

function exportInventoryCSV() {
    window.location.href = '/api/export/inventory';
}

function exportSalesCSV() {
    window.location.href = '/api/export/sales';
}
