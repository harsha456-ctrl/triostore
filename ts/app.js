const API_URL = 'http://127.0.0.1:8000';

// Product Database (will be loaded dynamically from the backend)
let products = [];

// Shopping Cart State
let cart = JSON.parse(localStorage.getItem('ts_cart')) || [];
let selectedPaymentMethod = 'upi';
const ADMIN_NUMBERS = ['8309907643', '9441800728'];

document.addEventListener('DOMContentLoaded', () => {
  updateCartBadge();
  if (document.getElementById('ts-cart-items')) renderCart();
  showView('home');
  initSpinWheel();
  fetchProducts();
});

// Fetch products from FastAPI backend
async function fetchProducts() {
  try {
    const response = await fetch(`${API_URL}/products`);
    if (!response.ok) throw new Error('Failed to fetch products');
    const data = await response.json();
    
    // Map backend fields to frontend expectations
    products = data.map(p => {
      const catName = p.category ? p.category.name : 'all';
      const oldPrice = Math.round(p.price * 1.6);
      
      let badge = "";
      if (p.name.includes("Linen") || p.name.includes("Tee") || p.name.includes("Chinos")) badge = "NEW";
      else if (p.name.includes("Denim") || p.name.includes("Polo") || p.name.includes("Check")) badge = "HOT";
      else if (p.name.includes("Blazer") || p.name.includes("Hoodie") || p.name.includes("Bomber")) badge = "LIMITED";

      return {
        id: p.id,
        name: p.name,
        category: catName,
        price: p.price,
        oldPrice: oldPrice,
        img: p.image_url || 'assets/logo.png',
        badge: badge
      };
    });
    
    // Render the initial products
    filterProducts('all');
  } catch (err) {
    console.error('Error fetching products from backend:', err);
    showToast("Failed to load products from server");
  }
}

// Map product images correctly
function getProductImage(img) {
  if (!img) return 'assets/logo.png';
  if (img.startsWith('/uploads/') || img.startsWith('uploads/')) {
    const path = img.startsWith('/') ? img : `/${img}`;
    return `${API_URL}${path}`;
  }
  return img;
}

// View switching logic
function showView(viewId) {
  const homeView = document.getElementById('ts-home-view');
  const productsView = document.getElementById('ts-products-view');
  const searchInput = document.getElementById('ts-nav-search');

  if (viewId === 'home') {
    homeView.style.display = 'block';
    productsView.style.display = 'none';
    if (searchInput) searchInput.value = '';
    document.querySelectorAll('.ts-nav-links a').forEach(a => a.classList.remove('active'));
    window.scrollTo(0, 0);
  } else if (viewId === 'products') {
    homeView.style.display = 'none';
    productsView.style.display = 'grid';
    window.scrollTo(0, 0);
  }
}

// Update shopping bag count
function updateCartBadge() {
  const count = cart.reduce((sum, item) => sum + item.quantity, 0);
  document.querySelectorAll('.ts-cart-badge').forEach(badge => badge.innerText = count);
}

// Save back to storage
function saveCart() {
  localStorage.setItem('ts_cart', JSON.stringify(cart));
}

// Add Item
function addToCart(productId, quantity = 1, showNotification = true) {
  const p = products.find(item => item.id === productId);
  if (!p) return;

  const existing = cart.find(item => item.id === productId);
  if (existing) {
    existing.quantity += quantity;
  } else {
    cart.push({ id: p.id, name: p.name, price: p.price, img: p.img, quantity: quantity });
  }

  saveCart();
  updateCartBadge();
  renderCart();
  if (showNotification) showToast(`Added ${p.name} to Cart`);
}

function buyNow(productId) {
  addToCart(productId, 1, false);
  openCheckout();
}

function removeFromCart(index) {
  cart.splice(index, 1);
  saveCart();
  updateCartBadge();
  renderCart();
}

// Render Cart items list inside modal
function renderCart() {
  const container = document.getElementById('ts-cart-items');
  const emptyMsg = document.getElementById('ts-cart-empty');
  const summary = document.getElementById('ts-cart-summary');
  const totalEl = document.getElementById('ts-cart-total');

  if (!container) return;

  if (cart.length === 0) {
    container.innerHTML = '';
    emptyMsg.style.display = 'block';
    summary.style.display = 'none';
    if (totalEl) totalEl.innerText = '₹0';
    return;
  }

  emptyMsg.style.display = 'none';
  summary.style.display = 'block';

  let total = 0;
  container.innerHTML = cart.map((item, idx) => {
    const itemTotal = item.price * item.quantity;
    total += itemTotal;
    return `
      <div class="ts-cart-item">
        <div class="ts-cart-item-info">
          <span class="ts-cart-item-name">${item.name} (x${item.quantity})</span>
          <span class="ts-cart-item-price">₹${itemTotal.toLocaleString('en-IN')}</span>
        </div>
        <span class="ts-cart-item-remove" onclick="removeFromCart(${idx})">Remove</span>
      </div>
    `;
  }).join('');

  if (totalEl) totalEl.innerText = `₹${total.toLocaleString('en-IN')}`;
  updateCheckoutSummary(total);
}

function updateCheckoutSummary(subtotal) {
  const summaryBox = document.getElementById('ts-checkout-summary');
  if (!summaryBox) return;

  let gift = "None";
  let giftValue = 0;
  if (subtotal >= 3000) { gift = "Free Premium T-Shirt / Shirt"; giftValue = 999; }
  else if (subtotal >= 2000) { gift = "Free Branded Cap"; giftValue = 699; }
  else if (subtotal >= 1500) { gift = "Free Premium Sunglasses"; giftValue = 499; }

  summaryBox.innerHTML = `
    <div class="ts-order-row"><span>Items Subtotal</span><span>₹${subtotal.toLocaleString('en-IN')}</span></div>
    <div class="ts-order-row"><span>Delivery Charge</span><span style="color: #27ae60;">FREE</span></div>
    ${gift !== "None" ? `<div class="ts-order-row"><span style="color: var(--gold);">Reward: ${gift}</span><span style="text-decoration: line-through; color: #666;">₹${giftValue}</span></div>` : ''}
    <div class="ts-order-row total"><span>Total Amount</span><span>₹${subtotal.toLocaleString('en-IN')}</span></div>
  `;
}

// Modal actions
function openCart() {
  document.getElementById('ts-cart-modal').classList.add('active');
  renderCart();
}

function closeCart() {
  document.getElementById('ts-cart-modal').classList.remove('active');
}

function openCheckout() {
  closeCart();
  if (cart.length === 0) {
    showToast("Please add items to your cart first!");
    return;
  }
  document.getElementById('ts-checkout-modal').classList.add('active');
  const subtotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
  updateCheckoutSummary(subtotal);
}

function closeCheckout() {
  document.getElementById('ts-checkout-modal').classList.remove('active');
}

function selectPayment(method) {
  selectedPaymentMethod = method;
  document.querySelectorAll('.ts-pay-opt').forEach(opt => opt.classList.remove('active'));
  document.getElementById(`ts-pay-${method}`).classList.add('active');

  document.getElementById('ts-pay-fields-upi').style.display = method === 'upi' ? 'block' : 'none';
  document.getElementById('ts-pay-fields-card').style.display = method === 'card' ? 'block' : 'none';
  document.getElementById('ts-pay-fields-cod').style.display = method === 'cod' ? 'block' : 'none';
}

function placeOrder() {
  const errorEl = document.getElementById('ts-checkout-error');
  errorEl.style.display = 'none';

  const name = document.getElementById('ts-addr-name').value.trim();
  const email = document.getElementById('ts-addr-email').value.trim();
  const phone = document.getElementById('ts-addr-phone').value.trim();
  const line = document.getElementById('ts-addr-line').value.trim();
  const city = document.getElementById('ts-addr-city').value.trim();
  const state = document.getElementById('ts-addr-state').value.trim();
  const pincode = document.getElementById('ts-addr-pincode').value.trim();

  if (!name || !email || !phone || !line || !city || !state || !pincode) {
    errorEl.innerText = "Please fill in all shipping fields.";
    errorEl.style.display = 'block';
    return;
  }

  if (!email.includes('@')) {
    errorEl.innerText = "Please enter a valid email address.";
    errorEl.style.display = 'block';
    return;
  }

  if (selectedPaymentMethod === 'upi') {
    const upiId = document.getElementById('ts-upi-id').value.trim();
    if (!upiId || !upiId.includes('@')) {
      errorEl.innerText = "Please enter a valid UPI ID (e.g. name@upi).";
      errorEl.style.display = 'block';
      return;
    }
  } else if (selectedPaymentMethod === 'card') {
    const cardNum = document.getElementById('ts-card-number').value.trim();
    const cardExpiry = document.getElementById('ts-card-expiry').value.trim();
    const cardCvv = document.getElementById('ts-card-cvv').value.trim();
    const cardName = document.getElementById('ts-card-name').value.trim();

    if (!cardNum || !cardExpiry || !cardCvv || !cardName) {
      errorEl.innerText = "Please enter all Credit/Debit Card details.";
      errorEl.style.display = 'block';
      return;
    }
  }

  const address = `${line}, ${city}, ${state} - ${pincode}`;

  submitOrderToBackend({
    customer_name: name,
    customer_email: email,
    customer_phone: phone,
    shipping_address: address,
    items: cart.map(item => ({
      product_id: item.id,
      quantity: item.quantity
    }))
  });
}

async function submitOrderToBackend(payload) {
  const errorEl = document.getElementById('ts-checkout-error');
  try {
    const response = await fetch(`${API_URL}/orders`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const errData = await response.json();
      throw new Error(errData.detail || 'Failed to place order');
    }

    const order = await response.json();
    console.log('Order created successfully on backend:', order);

    document.getElementById('ts-checkout-form-wrap').style.display = 'none';
    document.getElementById('ts-checkout-success').style.display = 'block';

    notifyAdminOrder({
      name: payload.customer_name,
      phone: payload.customer_phone,
      address: payload.shipping_address,
      payment: selectedPaymentMethod,
      items: cart.map(item => `${item.quantity}× ${item.name}`).join(', '),
      subtotal: cart.reduce((sum, item) => sum + (item.price * item.quantity), 0)
    });

    cart = [];
    saveCart();
    updateCartBadge();
  } catch (err) {
    console.error('Error placing order:', err);
    errorEl.innerText = err.message || 'Server error. Please try again.';
    errorEl.style.display = 'block';
  }
}

function resetCheckoutForm() {
  document.getElementById('ts-checkout-form-wrap').style.display = 'block';
  document.getElementById('ts-checkout-success').style.display = 'none';
  document.getElementById('ts-checkout-modal').classList.remove('active');
  
  document.getElementById('ts-addr-name').value = '';
  document.getElementById('ts-addr-email').value = '';
  document.getElementById('ts-addr-phone').value = '';
  document.getElementById('ts-addr-line').value = '';
  document.getElementById('ts-addr-city').value = '';
  document.getElementById('ts-addr-state').value = '';
  document.getElementById('ts-addr-pincode').value = '';
  
  showView('home');
}

// Category sidebar toggles
function setActiveNav(category) {
  document.querySelectorAll('.ts-nav-links a').forEach(link => {
    if (link.dataset.filter === category) {
      link.classList.add('active');
    } else {
      link.classList.remove('active');
    }
  });
}

function filterProducts(category) {
  showView('products');
  setActiveNav(category);

  const filters = document.querySelectorAll('.ts-filter-list li');
  filters.forEach(filter => {
    if (filter.getAttribute('onclick') && filter.getAttribute('onclick').includes(`'${category}'`)) {
      filter.classList.add('active');
    } else {
      filter.classList.remove('active');
    }
  });

  if (category === 'all') {
    renderProducts(products, category);
    return;
  }

  if (category === 'collections') {
    renderProducts(products, category);
    return;
  }

  if (category === 'men') {
    renderProducts(products, category);
    return;
  }

  if (category === 'new-arrivals') {
    renderProducts(products.filter(p => p.badge === 'NEW'), category);
    return;
  }

  if (category === 'offers') {
    renderProducts(products.filter(p => p.badge === 'HOT' || p.badge === 'LIMITED'), category);
    return;
  }

  renderProducts(products.filter(p => p.category === category), category);
}

// Search input toggles
function searchProducts(val) {
  const query = val.toLowerCase().trim();
  showView('products');

  const filters = document.querySelectorAll('.ts-filter-list li');
  filters.forEach(f => f.classList.remove('active'));
  if (filters.length > 0) filters[0].classList.add('active');

  const sideSearch = document.getElementById('ts-prod-search');
  const navSearch = document.getElementById('ts-nav-search');
  if (sideSearch && sideSearch.value !== val) sideSearch.value = val;
  if (navSearch && navSearch.value !== val) navSearch.value = val;

  if (!query) {
    renderProducts(products);
    return;
  }
  renderProducts(products.filter(p => 
    p.name.toLowerCase().includes(query) || p.category.toLowerCase().includes(query)
  ));
}

function shopSearch() {
  const navSearch = document.getElementById('ts-nav-search');
  const sideSearch = document.getElementById('ts-prod-search');
  const query = (navSearch?.value || sideSearch?.value || '').trim();

  if (!query) {
    filterProducts('all');
    return;
  }

  searchProducts(query);
}

function renderProducts(items, category = 'all') {
  const grid = document.getElementById('ts-products-grid');
  const noResults = document.getElementById('ts-no-results');

  if (!grid) return;

  if (items.length === 0) {
    grid.innerHTML = '';
    noResults.style.display = 'block';
    return;
  }

  noResults.style.display = 'none';
  const hidePrice = category === 'collections' || category === 'new-arrivals' || category === 'men';
  const hideActions = hidePrice;

  grid.innerHTML = items.map(p => `
    <div class="ts-product-card">
      <div class="ts-product-img-wrapper">
        <img class="ts-product-img" src="${getProductImage(p.img)}" alt="${p.name}">
        ${p.badge ? `<div class="ts-product-badge">${p.badge}</div>` : ''}
      </div>
      <div class="ts-product-info">
        <span class="ts-product-title">${p.name}</span>
        <span class="ts-product-category">${p.category.toUpperCase()} COLLECTION</span>
        ${hidePrice ? '' : `
        <div class="ts-product-price-row">
          <span class="ts-product-price-new">₹${p.price.toLocaleString('en-IN')}</span>
          <span class="ts-product-price-old">₹${p.oldPrice.toLocaleString('en-IN')}</span>
        </div>
        `}
        ${hideActions ? '' : `
        <div class="ts-product-btn-row">
          <button class="ts-btn-add-cart" onclick="addToCart(${p.id})">ADD TO CART</button>
          <button class="ts-btn-buy-now" onclick="buyNow(${p.id})">BUY NOW</button>
        </div>
        `}
      </div>
    </div>
  `).join('');
}

function notifyAdminOrder(orderData) {
  const message = [
    'New TRIOSTORE Order Received!',
    `Customer: ${orderData.name}`,
    `Phone: ${orderData.phone}`,
    `Address: ${orderData.address}`,
    `Payment: ${orderData.payment.toUpperCase()}`,
    `Items: ${orderData.items}`,
    `Subtotal: ₹${orderData.subtotal.toLocaleString('en-IN')}`
  ].join('\n');

  const encoded = encodeURIComponent(message);
  const isMobile = /Mobi|Android|iPhone|iPad|iPod/i.test(navigator.userAgent);

  ADMIN_NUMBERS.forEach(number => {
    const url = isMobile
      ? `sms:+91${number}?body=${encoded}`
      : `https://wa.me/91${number}?text=${encoded}`;

    const link = document.createElement('a');
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  });

  const adminNote = document.getElementById('ts-admin-notification');
  if (adminNote) {
    adminNote.innerText = `Admin notification sent to ${ADMIN_NUMBERS.join(' and ')}.`;
  }

  showToast(`Admin notified: ${ADMIN_NUMBERS.join(', ')}`);
}

// Toast Notifications
function showToast(message) {
  const toast = document.createElement('div');
  toast.innerText = message;
  toast.style.position = 'fixed';
  toast.style.bottom = '30px';
  toast.style.right = '30px';
  toast.style.backgroundColor = 'var(--gold)';
  toast.style.color = '#000000';
  toast.style.padding = '12px 24px';
  toast.style.fontSize = '12px';
  toast.style.fontWeight = '700';
  toast.style.letterSpacing = '1px';
  toast.style.zIndex = '2000';
  toast.style.boxShadow = '0 10px 30px rgba(0,0,0,0.5)';
  toast.style.textTransform = 'uppercase';
  
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'opacity 0.5s ease';
    toast.style.opacity = '0';
    setTimeout(() => document.body.removeChild(toast), 500);
  }, 2500);
}

const wheelRewards = [
  '5% OFF',
  '10% OFF',
  '15% OFF',
  'FREE SUNGLASSES',
  'FREE CAP',
  'BETTER LUCK NEXT TIME',
  '₹350 VOUCHER '
];

let wheelRotation = 0;
let isSpinning = false;

function initSpinWheel() {
  const wheel = document.getElementById('wheel');
  const spinButton = document.getElementById('spin-button');
  const resultEl = document.getElementById('result');
  if (!wheel || !spinButton || !resultEl) return;

  const ctx = wheel.getContext('2d');
  if (!ctx) return;

  const segmentCount = wheelRewards.length;
  const segmentAngle = (2 * Math.PI) / segmentCount;
  const size = 400;
  const dpr = window.devicePixelRatio || 1;

  wheel.width = size * dpr;
  wheel.height = size * dpr;
  wheel.style.width = `${size}px`;
  wheel.style.height = `${size}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  function drawWheel(rotation = wheelRotation) {
    const radius = size / 2;
    ctx.clearRect(0, 0, size, size);

    ctx.save();
    ctx.translate(radius, radius);
    ctx.rotate(rotation);

    for (let i = 0; i < segmentCount; i++) {
      const startAngle = i * segmentAngle;
      const endAngle = startAngle + segmentAngle;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, radius - 16, startAngle, endAngle);
      ctx.closePath();
      ctx.fillStyle = i % 2 === 0 ? '#221f18' : '#191714';
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = 'rgba(201, 168, 76, 0.24)';
      ctx.stroke();

      const textAngle = startAngle + segmentAngle / 2;
      ctx.save();
      ctx.rotate(textAngle);
      ctx.translate(radius - 80, 0);
      ctx.rotate(Math.PI / 2);
      ctx.fillStyle = '#ffffff';
      ctx.font = '700 12px Montserrat';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const label = wheelRewards[i];
      const lines = label.split(' ');
      if (lines.length > 1) {
        ctx.fillText(lines[0], 0, -8);
        ctx.fillText(lines.slice(1).join(' '), 0, 8);
      } else {
        ctx.fillText(label, 0, 0);
      }
      ctx.restore();
    }

    ctx.beginPath();
    ctx.arc(0, 0, 56, 0, Math.PI * 2);
    ctx.fillStyle = '#0f0e0b';
    ctx.fill();
    ctx.lineWidth = 6;
    ctx.strokeStyle = 'rgba(201, 168, 76, 0.35)';
    ctx.stroke();

    ctx.fillStyle = '#ffffff';
    ctx.font = '700 16px Montserrat';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('SPIN', 0, -8);
    ctx.fillText('TO WIN', 0, 12);

    ctx.restore();
  }

  function normalizeAngle(angle) {
    const full = Math.PI * 2;
    return ((angle % full) + full) % full;
  }

  function getRewardIndex(rotation) {
    const normalizedRotation = normalizeAngle(rotation);
    const pointerAngle = normalizeAngle(-Math.PI / 2 - normalizedRotation);
    const index = Math.floor(pointerAngle / segmentAngle);
    return index % segmentCount;
  }

  function easeOutCubic(t) {
    return 1 - Math.pow(1 - t, 3);
  }

  function spin() {
    if (isSpinning) return;
    isSpinning = true;
    spinButton.disabled = true;
    resultEl.textContent = 'Spinning...';

    const selectedIndex = Math.floor(Math.random() * segmentCount);
    const extraTurns = 4 + Math.floor(Math.random() * 3);
    const targetAngle = selectedIndex * segmentAngle + segmentAngle / 2;
    const targetRotation = extraTurns * 2 * Math.PI + (-Math.PI / 2 - targetAngle);
    const startRotation = wheelRotation;
    const duration = 3200;
    const startTime = performance.now();

    function animate(time) {
      const elapsed = time - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = easeOutCubic(progress);
      wheelRotation = startRotation + (targetRotation - startRotation) * eased;
      drawWheel(wheelRotation);

      if (progress < 1) {
        requestAnimationFrame(animate);
      } else {
        const rewardIndex = getRewardIndex(wheelRotation);
        const reward = wheelRewards[rewardIndex];
        // Ensure wheelRotation is normalized and redraw final state
        wheelRotation = normalizeAngle(wheelRotation);
        drawWheel(wheelRotation);

        // Removed visual wedge highlight to avoid overlapping overlay

        // Debug/log to ensure selected vs resolved index
        console.log('Spin result -> selectedIndex:', selectedIndex, 'resolvedIndex:', rewardIndex, 'reward:', reward);

        resultEl.innerHTML = `YOU WON <strong>${reward}</strong>!`;
        spinButton.disabled = false;
        isSpinning = false;
      }
    }

    requestAnimationFrame(animate);
  }

  drawWheel();
  spinButton.addEventListener('click', spin);
}