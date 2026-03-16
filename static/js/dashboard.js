// ==================== DASHBOARD ====================

async function loadDashboard() {
    try {
        const data = await apiCall('/api/dashboard');
        
        document.getElementById('total-products').textContent = data.total_products;
        document.getElementById('inventory-value').textContent = formatMoney(data.total_inventory_value);
        document.getElementById('today-sales').textContent = formatMoney(data.today_sales);
        document.getElementById('weekly-sales').textContent = formatMoney(data.weekly_sales);
        document.getElementById('monthly-sales').textContent = formatMoney(data.monthly_sales);
        document.getElementById('low-stock-count').textContent = data.low_stock_count;
        
        // Load low stock items
        const tbody = document.getElementById('low-stock-tbody');
        tbody.innerHTML = '';
        
        if (data.low_stock_items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="2" class="text-center">No low stock items</td></tr>';
        } else {
            data.low_stock_items.forEach(item => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${item.product_name}</td>
                    <td>${item.quantity}</td>
                `;
            });
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}
