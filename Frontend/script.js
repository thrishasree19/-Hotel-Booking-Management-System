// API Connection configuration
const API_BASE_URL = "http://127.0.0.1:8001";

// Helper: Escape HTML strings to prevent XSS
function escapeHTML(str) {
  if (typeof str !== 'string') return str;
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

// Helper: Toast Notifications
function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type === 'error' ? 'badge-danger' : 'badge-primary'}`;
  toast.style.color = '#fff';
  toast.innerHTML = `
    <span>${type === 'error' ? '❌' : '✓'}</span>
    <span>${escapeHTML(message)}</span>
  `;

  container.appendChild(toast);

  // Fade out and remove
  setTimeout(() => {
    toast.style.animation = 'none';
    toast.style.transition = 'opacity 0.5s ease';
    toast.style.opacity = '0';
    setTimeout(() => {
      toast.remove();
    }, 500);
  }, 3000);
}

// =====================================================================
// ADMIN DASHBOARD MODULE CONTROLLERS
// =====================================================================
let currentTab = 'hotels';
let activeEditId = null; // Stores currently edited item ID
let tabData = []; // Cache for current tab records

// Tab Schema Definitions
const schemas = {
  hotels: {
    title: 'Hotel',
    idField: 'hotel_id',
    fields: [
      { name: 'hotel_id', label: 'Hotel ID', type: 'number', required: true, readonlyOnEdit: true },
      { name: 'hotel_name', label: 'Hotel Name', type: 'text', required: true },
      { name: 'location', label: 'Location Address', type: 'text', required: true },
      { name: 'city', label: 'City', type: 'text', required: true },
      { name: 'rating', label: 'Rating (0 - 5)', type: 'number', step: '0.1', min: '0', max: '5', required: true },
      { name: 'contact', label: 'Contact Phone', type: 'text', required: true },
      { name: 'email', label: 'Email Address', type: 'email', required: true }
    ],
    endpoints: {
      read: '/hotels/',
      add: '/hotels/add/',
      update: (id) => `/hotels/update/${id}/`,
      delete: (id) => `/hotels/delete/${id}/`
    }
  },
  rooms: {
    title: 'Room',
    idField: 'room_id',
    fields: [
      { name: 'room_id', label: 'Room ID', type: 'number', required: true, readonlyOnEdit: true },
      { name: 'hotel_name', label: 'Hotel Name', type: 'text', required: true },
      { name: 'room_number', label: 'Room Number', type: 'number', required: true },
      { name: 'room_type', label: 'Room Type', type: 'select', options: ['Standard', 'Deluxe', 'Suite', 'Super Deluxe'], required: true },
      { name: 'price', label: 'Price per Night (INR)', type: 'number', required: true },
      { name: 'capacity', label: 'Guest Capacity', type: 'number', min: '1', required: true },
      { name: 'status', label: 'Status', type: 'select', options: ['Available', 'Booked'], required: true }
    ],
    endpoints: {
      read: '/rooms/',
      add: '/rooms/add/',
      update: (id) => `/rooms/update/${id}/`,
      delete: (id) => `/rooms/delete/${id}/`
    }
  },
  customers: {
    title: 'Customer',
    idField: 'customer_id',
    fields: [
      { name: 'customer_id', label: 'Customer ID', type: 'number', required: true, readonlyOnEdit: true },
      { name: 'full_name', label: 'Full Name', type: 'text', required: true },
      { name: 'email', label: 'Email Address', type: 'email', required: true },
      { name: 'phone', label: 'Phone Number', type: 'text', required: true },
      { name: 'city', label: 'City', type: 'text', required: true },
      { name: 'address', label: 'Billing Address', type: 'textarea', required: true }
    ],
    endpoints: {
      read: '/customers/',
      add: '/customers/add/',
      update: (id) => `/customers/update/${id}/`,
      delete: (id) => `/customers/delete/${id}/`
    }
  },
  bookings: {
    title: 'Booking',
    idField: 'booking_id',
    fields: [
      { name: 'booking_id', label: 'Booking ID', type: 'number', required: true, readonlyOnEdit: true },
      { name: 'customer_name', label: 'Customer Name', type: 'text', required: true },
      { name: 'hotel_name', label: 'Hotel Name', type: 'text', required: true },
      { name: 'room_number', label: 'Room Number', type: 'number', required: true },
      { name: 'check_in', label: 'Check-In Date', type: 'date', required: true },
      { name: 'check_out', label: 'Check-Out Date', type: 'date', required: true },
      { name: 'total_amount', label: 'Total Price (INR)', type: 'number', required: true },
      { name: 'booking_status', label: 'Booking Status', type: 'select', options: ['Confirmed', 'Pending', 'Cancelled'], required: true }
    ],
    endpoints: {
      read: '/bookings/',
      add: '/bookings/add/',
      update: (id) => `/bookings/update/${id}/`,
      delete: (id) => `/bookings/delete/${id}/`
    }
  },
  payments: {
    title: 'Payment',
    idField: 'payment_id',
    fields: [
      { name: 'payment_id', label: 'Payment ID', type: 'number', required: true, readonlyOnEdit: true },
      { name: 'booking_id', label: 'Booking ID', type: 'number', required: true },
      { name: 'customer_name', label: 'Customer Name', type: 'text', required: true },
      { name: 'amount', label: 'Paid Amount (INR)', type: 'number', required: true },
      { name: 'payment_method', label: 'Payment Method', type: 'select', options: ['UPI', 'Credit Card', 'Debit Card', 'Net Banking', 'Cash'], required: true },
      { name: 'payment_status', label: 'Payment Status', type: 'select', options: ['Success', 'Pending', 'Failed'], required: true }
    ],
    endpoints: {
      read: '/payments/',
      add: '/payments/add/',
      update: (id) => `/payments/update/${id}/`,
      delete: (id) => `/payments/delete/${id}/`
    }
  }
};

// Switch Sidebar tabs in dashboard
async function switchTab(tabName) {
  currentTab = tabName;
  
  // Set active class on sidebar items
  const menuButtons = document.querySelectorAll('.sidebar-item button');
  menuButtons.forEach(btn => {
    btn.classList.remove('active');
    if (btn.id === `menu-${tabName}`) {
      btn.classList.add('active');
    }
  });

  const workspace = document.getElementById('dashboard-workspace');
  workspace.innerHTML = `<div style="text-align: center; padding: 5rem; color: var(--text-muted);">Fetching directory records...</div>`;

  try {
    const response = await fetch(`${API_BASE_URL}${schemas[tabName].endpoints.read}`);
    if (!response.ok) throw new Error('API server returned error');
    tabData = await response.json();
    
    renderWorkspace();
  } catch (err) {
    workspace.innerHTML = `
      <div style="text-align: center; padding: 4rem; color: var(--danger); background: var(--card); border-radius: var(--radius-lg); border: 1px solid var(--border);">
        <h3>Connection Failure</h3>
        <p style="margin: 1rem 0; color: var(--text-muted);">${err.message}</p>
        <button onclick="switchTab('${tabName}')" class="btn btn-outline">Retry Connection</button>
      </div>
    `;
  }
}

// Render dynamic tables
function renderWorkspace() {
  const schema = schemas[currentTab];
  const workspace = document.getElementById('dashboard-workspace');
  
  let headerHtml = `
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
      <h2>Database: ${schema.title}s</h2>
      <button onclick="openCrudModal('add')" class="btn btn-primary">+ Add ${schema.title}</button>
    </div>
  `;

  if (tabData.length === 0) {
    workspace.innerHTML = headerHtml + `
      <div style="text-align: center; padding: 5rem; background: var(--card); border-radius: var(--radius-lg); border: 1px solid var(--border);">
        <p style="font-size: 1.1rem; color: var(--text-muted);">No records found in collection: <strong>${currentTab}</strong></p>
      </div>
    `;
    return;
  }

  // Generate table columns based on schema fields
  let tableHeaders = schema.fields.map(f => `<th>${escapeHTML(f.label)}</th>`).join('');
  tableHeaders += `<th>Actions</th>`;

  let tableRows = tabData.map(record => {
    let rowData = schema.fields.map(f => {
      const val = record[f.name];
      // Format badges for status
      if (f.name === 'status' || f.name === 'booking_status' || f.name === 'payment_status') {
        let badgeClass = 'badge-primary';
        if (['Available', 'Confirmed', 'Success'].includes(val)) badgeClass = 'badge-success';
        if (['Booked', 'Cancelled', 'Failed'].includes(val)) badgeClass = 'badge-danger';
        if (['Pending'].includes(val)) badgeClass = 'badge-warning';
        return `<td><span class="badge ${badgeClass}">${escapeHTML(val)}</span></td>`;
      }
      if (f.name === 'rating') {
        return `<td><strong>★ ${val}</strong></td>`;
      }
      if (f.name === 'price' || f.name === 'total_amount' || f.name === 'amount') {
        return `<td>₹${val}</td>`;
      }
      return `<td>${escapeHTML(val)}</td>`;
    }).join('');

    const recordId = record[schema.idField];
    rowData += `
      <td>
        <div style="display: flex; gap: 0.5rem;">
          <button onclick="openCrudModal('edit', ${recordId})" class="btn btn-outline btn-sm">Edit</button>
          <button onclick="deleteRecord(${recordId})" class="btn btn-danger btn-sm">Delete</button>
        </div>
      </td>
    `;
    return `<tr>${rowData}</tr>`;
  }).join('');

  workspace.innerHTML = headerHtml + `
    <div class="table-container">
      <table>
        <thead>
          <tr>${tableHeaders}</tr>
        </thead>
        <tbody>
          ${tableRows}
        </tbody>
      </table>
    </div>
  `;
}

// Modal handling
function openCrudModal(mode, id = null) {
  const schema = schemas[currentTab];
  const modal = document.getElementById('crud-modal');
  const title = document.getElementById('modal-title');
  const fieldsContainer = document.getElementById('modal-form-fields');
  
  activeEditId = id;
  
  if (mode === 'add') {
    title.innerText = `Add New ${schema.title}`;
    document.getElementById('modal-submit-btn').innerText = `Save Record`;
  } else {
    title.innerText = `Edit ${schema.title} #${id}`;
    document.getElementById('modal-submit-btn').innerText = `Update Record`;
  }

  // Populate dynamic form
  const record = mode === 'edit' ? tabData.find(item => item[schema.idField] === id) : {};
  
  fieldsContainer.innerHTML = schema.fields.map(f => {
    const val = record[f.name] !== undefined ? record[f.name] : '';
    const isReadonly = mode === 'edit' && f.readonlyOnEdit ? 'readonly style="background-color: var(--background);"' : '';
    
    let inputHtml = '';
    if (f.type === 'select') {
      inputHtml = `
        <select id="field-${f.name}" class="form-control" ${f.required ? 'required' : ''}>
          ${f.options.map(opt => `<option value="${opt}" ${val.toString() === opt ? 'selected' : ''}>${opt}</option>`).join('')}
        </select>
      `;
    } else if (f.type === 'textarea') {
      inputHtml = `
        <textarea id="field-${f.name}" class="form-control" rows="3" ${f.required ? 'required' : ''}>${escapeHTML(val)}</textarea>
      `;
    } else {
      inputHtml = `
        <input type="${f.type}" id="field-${f.name}" class="form-control" value="${escapeHTML(val)}" 
          ${isReadonly}
          ${f.step ? `step="${f.step}"` : ''} 
          ${f.min ? `min="${f.min}"` : ''} 
          ${f.max ? `max="${f.max}"` : ''} 
          ${f.required ? 'required' : ''}
        >
      `;
    }

    return `
      <div class="form-group">
        <label for="field-${f.name}">${f.label}</label>
        ${inputHtml}
      </div>
    `;
  }).join('');

  modal.classList.add('open');
}

function closeModal() {
  document.getElementById('crud-modal').classList.remove('open');
}

// Create/Update submissions
async function handleCrudSubmit(e) {
  e.preventDefault();
  const schema = schemas[currentTab];
  
  const payload = {};
  schema.fields.forEach(f => {
    const el = document.getElementById(`field-${f.name}`);
    let val = el.value;
    if (f.type === 'number') {
      val = f.step ? parseFloat(val) : parseInt(val);
    }
    payload[f.name] = val;
  });

  const isEdit = activeEditId !== null;
  const endpoint = isEdit 
    ? `${API_BASE_URL}${schema.endpoints.update(activeEditId)}`
    : `${API_BASE_URL}${schema.endpoints.add}`;
    
  const method = isEdit ? 'PUT' : 'POST';

  try {
    const res = await fetch(endpoint, {
      method: method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.error || 'Server rejected request');
    }

    showToast(isEdit ? 'Record updated successfully!' : 'Record added successfully!', 'success');
    closeModal();
    switchTab(currentTab);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

// Delete submission
async function deleteRecord(id) {
  if (!confirm(`Are you sure you want to delete this record?`)) return;
  
  const schema = schemas[currentTab];
  const endpoint = `${API_BASE_URL}${schema.endpoints.delete(id)}`;

  try {
    const res = await fetch(endpoint, {
      method: 'DELETE'
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.error || 'Failed to delete record');
    }

    showToast('Record deleted successfully!', 'success');
    switchTab(currentTab);
  } catch (err) {
    showToast(err.message, 'error');
  }
}
