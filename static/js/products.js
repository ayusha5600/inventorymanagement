// ==================== PRODUCTS PAGE ====================

let currentProductPage = 1;
let currentProductId = null;

document.addEventListener('DOMContentLoaded', () => {
    // Add product button
    const addBtn = document.getElementById('add-product-btn');
    if (addBtn) {
        addBtn.addEventListener('click', openProductModal);
    }

    // Save product button
    const saveBtn = document.getElementById('save-product-btn');
    if (saveBtn) {
        saveBtn.addEventListener('click', saveProduct);
    }

    // Search and filter
    const searchInput = document.getElementById('search-product');
    if (searchInput) {
        searchInput.addEventListener('keyup', debounce(() => {
            currentProductPage = 1;
            loadProducts();
        }, 300));
    }

    const categoryFilter = document.getElementById('filter-category');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', () => {
            currentProductPage = 1;
            loadProducts();
        });
    }
});

async function loadProducts(page = 1) {
    try {
        currentProductPage = page;
        
        const search = document.getElementById('search-product').value;
        const category = document.getElementById('filter-category').value;
        
        const params = new URLSearchParams({
            page: page,
            search: search,
            category: category
        });

        const data = await apiCall(`/api/products?${params}`);
        
        const tbody = document.getElementById('products-tbody');
        tbody.innerHTML = '';

        if (data.items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="text-center">No products found</td></tr>';
        } else {
            data.items.forEach(product => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${product.product_code}</td>
                    <td>${product.product_name}</td>
                    <td>${product.category}</td>
                    <td>${formatMoney(product.cost_price)}</td>
                    <td>${formatMoney(product.selling_price)}</td>
                    <td>${product.quantity}</td>
                    <td>${formatMoney(product.stock_value)}</td>
                    <td>${product.supplier || '-'}</td>
                    <td>
                        <button class="btn btn-secondary btn-small" onclick="editProduct(${product.id})">Edit</button>
                        <button class="btn btn-danger btn-small" onclick="deleteProduct(${product.id})">Delete</button>
                    </td>
                `;
            });
        }

        // Load categories for filter
        loadCategories();

        // Update pagination
        updatePagination('products-pagination', data.pages, page, (p) => loadProducts(p));

    } catch (error) {
        console.error('Error loading products:', error);
    }
}

async function loadCategories() {
    try {
        const categories = await apiCall('/api/categories');
        const select = document.getElementById('filter-category');
        const currentValue = select.value;
        
        // Clear existing options except the first one
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }

        // Add new options
        categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            select.appendChild(option);
        });

        select.value = currentValue;
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

function openProductModal() {
    currentProductId = null;
    document.getElementById('modal-title').textContent = 'Add Product';
    document.getElementById('product-form').reset();
    document.getElementById('product-name').focus();
    document.getElementById('product-code').disabled = false;
    showModal('product-modal');
}

async function editProduct(productId) {
    try {
        currentProductId = productId;
        const product = await apiCall(`/api/products/${productId}`);
        
        document.getElementById('modal-title').textContent = 'Edit Product';
        document.getElementById('product-name').value = product.product_name;
        document.getElementById('product-code').value = product.product_code;
        document.getElementById('product-code').disabled = true; // Don't allow changing code
        document.getElementById('product-category').value = product.category;
        document.getElementById('product-cost-price').value = product.cost_price;
        document.getElementById('product-selling-price').value = product.selling_price;
        document.getElementById('product-quantity').value = product.quantity;
        document.getElementById('product-supplier').value = product.supplier || '';
        
        showModal('product-modal');
    } catch (error) {
        console.error('Error loading product:', error);
    }
}

async function saveProduct() {
    if (!document.getElementById('product-form').checkValidity()) {
        showAlert('Please fill in all required fields', 'error');
        return;
    }

    const data = {
        product_name: document.getElementById('product-name').value,
        product_code: document.getElementById('product-code').value,
        category: document.getElementById('product-category').value,
        cost_price: document.getElementById('product-cost-price').value,
        selling_price: document.getElementById('product-selling-price').value,
        quantity: document.getElementById('product-quantity').value,
        supplier: document.getElementById('product-supplier').value
    };

    try {
        if (currentProductId) {
            // Update
            await apiCall(`/api/products/${currentProductId}`, 'PUT', data);
            showAlert('Product updated successfully', 'success');
        } else {
            // Create
            await apiCall('/api/products', 'POST', data);
            showAlert('Product added successfully', 'success');
        }
        
        closeProductModal();
        loadProducts(currentProductPage);
    } catch (error) {
        console.error('Error saving product:', error);
    }
}

async function deleteProduct(productId) {
    if (!confirm('Are you sure you want to delete this product?')) {
        return;
    }

    try {
        await apiCall(`/api/products/${productId}`, 'DELETE');
        showAlert('Product deleted successfully', 'success');
        loadProducts(currentProductPage);
    } catch (error) {
        console.error('Error deleting product:', error);
    }
}

function closeProductModal() {
    closeModal('product-modal');
}

// ==================== PAGINATION ====================

function updatePagination(paginationId, pages, currentPage, onPageChange) {
    const pagination = document.getElementById(paginationId);
    pagination.innerHTML = '';

    if (pages <= 1) return;

    // Previous button
    const prevBtn = document.createElement('button');
    prevBtn.textContent = 'Previous';
    prevBtn.disabled = currentPage === 1;
    prevBtn.addEventListener('click', () => onPageChange(currentPage - 1));
    pagination.appendChild(prevBtn);

    // Page numbers
    for (let i = 1; i <= pages; i++) {
        if (i === 1 || i === pages || (i >= currentPage - 1 && i <= currentPage + 1)) {
            const pageBtn = document.createElement('button');
            pageBtn.textContent = i;
            if (i === currentPage) {
                pageBtn.classList.add('active');
            }
            pageBtn.addEventListener('click', () => onPageChange(i));
            pagination.appendChild(pageBtn);
        } else if (i === currentPage - 2 || i === currentPage + 2) {
            const dots = document.createElement('span');
            dots.textContent = '...';
            dots.style.padding = '8px 5px';
            pagination.appendChild(dots);
        }
    }

    // Next button
    const nextBtn = document.createElement('button');
    nextBtn.textContent = 'Next';
    nextBtn.disabled = currentPage === pages;
    nextBtn.addEventListener('click', () => onPageChange(currentPage + 1));
    pagination.appendChild(nextBtn);
}

// ==================== DEBOUNCE ====================

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}
