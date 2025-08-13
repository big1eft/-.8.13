// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 初始化工具提示
    initTooltips();

    // 初始化确认对话框
    initConfirmDialogs();

    // 初始化表格排序
    initTableSorting();
});

// 初始化工具提示
function initTooltips() {
    // Bootstrap 4 使用jQuery初始化tooltip
    $(function () {
        $('[data-toggle="tooltip"]').tooltip()
    })
}

// 初始化确认对话框
function initConfirmDialogs() {
    // 批量删除确认
    const batchDeleteBtn = document.getElementById('batchDeleteBtn');
    if (batchDeleteBtn) {
        batchDeleteBtn.addEventListener('click', function() {
            if (!hasSelectedRecords()) {
                alert('请先选择要删除的记录');
                return false;
            }
            return confirm('确定要删除选中的记录吗？');
        });
    }
}

// 检查是否有选中的记录
function hasSelectedRecords() {
    const checkboxes = document.querySelectorAll('input[name="record_ids"]:checked');
    return checkboxes.length > 0;
}

// 初始化表格排序
function initTableSorting() {
    const sortableTables = document.querySelectorAll('.sortable-table');
    sortableTables.forEach(function(table) {
        const headers = table.querySelectorAll('th[data-sort]');
        headers.forEach(function(header) {
            header.addEventListener('click', function() {
                const column = this.getAttribute('data-sort');
                const direction = this.getAttribute('data-direction') === 'asc' ? 'desc' : 'asc';
                sortTable(table, column, direction);
                // 更新所有表头的排序方向
                headers.forEach(function(h) {
                    h.removeAttribute('data-direction');
                });
                // 设置当前表头的排序方向
                this.setAttribute('data-direction', direction);
            });
        });
    });
}

// 表格排序功能
function sortTable(table, column, direction) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));

    // 排序行
    rows.sort(function(a, b) {
        const aValue = a.querySelector(`td:nth-child(${getColumnIndex(table, column)})`).textContent.trim();
        const bValue = b.querySelector(`td:nth-child(${getColumnIndex(table, column)})`).textContent.trim();

        // 数字比较
        if (!isNaN(aValue) && !isNaN(bValue)) {
            return direction === 'asc' ? parseFloat(aValue) - parseFloat(bValue) : parseFloat(bValue) - parseFloat(aValue);
        }
        // 日期比较
        if (isValidDate(aValue) && isValidDate(bValue)) {
            return direction === 'asc' ? new Date(aValue) - new Date(bValue) : new Date(bValue) - new Date(aValue);
        }
        // 字符串比较
        return direction === 'asc' ? aValue.localeCompare(bValue) : bValue.localeCompare(aValue);
    });

    // 清空表格
    while (tbody.firstChild) {
        tbody.removeChild(tbody.firstChild);
    }

    // 添加排序后的行
    rows.forEach(function(row) {
        tbody.appendChild(row);
    });
}

// 获取列索引
function getColumnIndex(table, columnName) {
    const headers = table.querySelectorAll('th');
    for (let i = 0; i < headers.length; i++) {
        if (headers[i].getAttribute('data-sort') === columnName) {
            return i + 1; // 列索引从1开始
        }
    }
    return 1;
}

// 检查是否为有效日期
function isValidDate(dateString) {
    const regEx = /^\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?$/;
    if (!dateString.match(regEx)) return false;
    const d = new Date(dateString);
    return !isNaN(d.getTime());
}

// 显示通知
function showNotification(message, type = 'info') {
    const notificationContainer = document.createElement('div');
    notificationContainer.className = `alert alert-${type} notification`;
    notificationContainer.style.position = 'fixed';
    notificationContainer.style.top = '20px';
    notificationContainer.style.right = '20px';
    notificationContainer.style.zIndex = '1000';
    notificationContainer.style.padding = '15px 20px';
    notificationContainer.style.boxShadow = '0 4px 6px rgba(0,0,0,0.1)';
    notificationContainer.style.transition = 'all 0.3s ease';
    notificationContainer.style.opacity = '0';
    notificationContainer.style.transform = 'translateY(-20px)';
    notificationContainer.textContent = message;

    document.body.appendChild(notificationContainer);

    // 显示通知
    setTimeout(function() {
        notificationContainer.style.opacity = '1';
        notificationContainer.style.transform = 'translateY(0)';
    }, 100);

    // 自动关闭通知
    setTimeout(function() {
        notificationContainer.style.opacity = '0';
        notificationContainer.style.transform = 'translateY(-20px)';
        setTimeout(function() {
            document.body.removeChild(notificationContainer);
        }, 300);
    }, 3000);
}