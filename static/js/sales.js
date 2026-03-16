// ==================== SALES PAGE ====================

let currentSalePage = 1;
let cartItems = [];

document.addEventListener('DOMContentLoaded', () => {
    // New sale button
    const newSaleBtn = document.getElementById('new-sale-btn');
    if (newSaleBtn) {
        newSaleBtn.addEventListener('click', openSaleModal);
    }

    // Save sale button
    const saveSaleBtn = document.getElementById('save-sale-btn');
    if (saveSaleBtn) {
        saveSaleBtn.addEventListener('click', completeSale);
    }

    // Add item to cart
    const addItemBtn = document.getElementById('add-sale-item-btn');
    if (addItemBtn) {
        addItemBtn.addEventListener('click', addSaleItem);
    }

    // Filter sales
    const filterBtn = document.getElementById('filter-sales-btn');
    if (filterBtn) {
        filterBtn.addEventListener('click', () => {
            currentSalePage = 1;
            loadSales();
        });
    }

    // Product select change
    const productSelect = document.getElementById('sale-product-select');
    if (productSelect) {
        productSelect.addEventListener('change', updateSaleItemPrice);
    }
});

async function loadSales(page = 1) {
    try {
        currentSalePage = page;
        
        const startDate = document.getElementById('sale-start-date').value;
        const endDate = document.getElementById('sale-end-date').value;
        
        const params = new URLSearchParams({
            page: page,
            start_date: startDate,
            end_date: endDate
        });

        const data = await apiCall(`/api/sales?${params}`);
        
        const tbody = document.getElementById('sales-tbody');
        tbody.innerHTML = '';

        if (data.items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">No sales found</td></tr>';
        } else {
            data.items.forEach(sale => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${sale.invoice_number}</td>
                    <td>${formatDate(sale.sale_date)}</td>
                    <td>${sale.customer_name}</td>
                    <td>${sale.items_count}</td>
                    <td>${formatMoney(sale.total_amount)}</td>
                    <td>
                        <button class="btn btn-secondary btn-small" onclick="viewInvoice(${sale.id})">View</button>
                        <button class="btn btn-primary btn-small" onclick="downloadInvoice(${sale.id})">PDF</button>
                    </td>
                `;
            });
        }

        // Update pagination
        updatePagination('sales-pagination', data.pages, page, (p) => loadSales(p));

    } catch (error) {
        console.error('Error loading sales:', error);
    }
}

async function loadProductsForSale() {
    try {
        const data = await apiCall('/api/products?page=1&search=');
        const select = document.getElementById('sale-product-select');
        
        // Clear existing options except the first one
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }

        // Add products with available stock only
        data.items.forEach(product => {
            if (product.quantity > 0) {
                const option = document.createElement('option');
                option.value = product.id;
                option.textContent = `${product.product_name} (${product.quantity} in stock)`;
                option.dataset.price = product.selling_price;
                select.appendChild(option);
            }
        });
    } catch (error) {
        console.error('Error loading products for sale:', error);
    }
}

async function openSaleModal() {
    cartItems = [];
    document.getElementById('sale-form').reset();
    document.getElementById('customer-name').focus();
    document.getElementById('sale-items-table').innerHTML = '';
    updateSaleTotal();
    await loadProductsForSale();
    showModal('sale-modal');
}

function updateSaleItemPrice() {
    const select = document.getElementById('sale-product-select');
    const selectedOption = select.options[select.selectedIndex];
    const price = selectedOption.dataset.price;
    
    if (price) {
        document.getElementById('sale-unit-price').value = price;
    }
}

function addSaleItem() {
    const productSelect = document.getElementById('sale-product-select');
    const productId = productSelect.value;
    const productName = productSelect.options[productSelect.selectedIndex].textContent;
    const quantity = parseInt(document.getElementById('sale-quantity').value);
    const unitPrice = parseFloat(document.getElementById('sale-unit-price').value);

    if (!productId) {
        showAlert('Please select a product', 'error');
        return;
    }

    if (quantity <= 0) {
        showAlert('Quantity must be greater than 0', 'error');
        return;
    }

    // Check if product already in cart
    const existingItem = cartItems.find(item => item.product_id == productId);
    if (existingItem) {
        existingItem.quantity += quantity;
    } else {
        cartItems.push({
            product_id: productId,
            product_name: productName.split('(')[0].trim(),
            quantity: quantity,
            unit_price: unitPrice
        });
    }

    renderSaleItems();
    document.getElementById('sale-quantity').value = '1';
    productSelect.value = '';
    document.getElementById('sale-unit-price').value = '';
}

function removeSaleItem(index) {
    cartItems.splice(index, 1);
    renderSaleItems();
}

function renderSaleItems() {
    const tbody = document.getElementById('sale-items-table');
    tbody.innerHTML = '';

    cartItems.forEach((item, index) => {
        const total = item.quantity * item.unit_price;
        const row = tbody.insertRow();
        row.innerHTML = `
            <td>${item.product_name}</td>
            <td>${item.quantity}</td>
            <td>${formatMoney(item.unit_price)}</td>
            <td>${formatMoney(total)}</td>
            <td><button type="button" class="btn btn-danger btn-small" onclick="removeSaleItem(${index})">Remove</button></td>
        `;
    });

    updateSaleTotal();
}

function updateSaleTotal() {
    const total = cartItems.reduce((sum, item) => sum + (item.quantity * item.unit_price), 0);
    document.getElementById('sale-total').textContent = total.toFixed(2);
}

async function completeSale() {
    const customerName = document.getElementById('customer-name').value;

    if (!customerName) {
        showAlert('Please enter customer name', 'error');
        return;
    }

    if (cartItems.length === 0) {
        showAlert('Please add at least one item', 'error');
        return;
    }

    const data = {
        customer_name: customerName,
        items: cartItems.map(item => ({
            product_id: item.product_id,
            quantity: item.quantity,
            unit_price: item.unit_price
        }))
    };

    try {
        const result = await apiCall('/api/sales', 'POST', data);
        showAlert('Sale completed successfully', 'success');
        closeSaleModal();
        loadSales(currentSalePage);
    } catch (error) {
        console.error('Error completing sale:', error);
    }
}

function closeSaleModal() {
    closeModal('sale-modal');
}

async function viewInvoice(saleId) {
    try {
        const sale = await apiCall(`/api/sales/${saleId}`);
        console.log('Invoice:', sale);
        showAlert('Invoice details loaded in console', 'success');
    } catch (error) {
        console.error('Error viewing invoice:', error);
    }
}

function downloadInvoice(saleId) {
    window.location.href = `/api/invoices/${saleId}/pdf`;
}
