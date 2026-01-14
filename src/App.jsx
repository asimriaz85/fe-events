import { useState, useEffect } from 'react'
import ProductList from './components/ProductList'
import Cart from './components/Cart'
import Checkout from './components/Checkout'
import './App.css'

const EVENT_REDIRECT_IDS = {
  add_to_cart: 1,
  checkout_initiated: 2,
  checkout_complete: 3,
}

const getApiUrl = () => {
  const configUrl = window.APP_CONFIG?.API_URL
  if (configUrl && configUrl !== '__API_URL__') {
    return configUrl
  }
  return '/api'
}

const logEventToBackend = async (eventName, customerId, partnerId = 2) => {
  try {
    const response = await fetch(`${getApiUrl()}/log`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'partner-id': partnerId.toString(),
      },
      body: JSON.stringify({
        customer_id: customerId,
        redirect_id: EVENT_REDIRECT_IDS[eventName] || 1,
        event_name: eventName.toUpperCase().replace(/_/g, ' '),
      }),
    })
    if (!response.ok) {
      console.error('Failed to log event:', response.status)
    }
  } catch (error) {
    console.error('Error logging event:', error)
  }
}

function App() {
  const [cart, setCart] = useState([])
  const [showCheckout, setShowCheckout] = useState(false)
  const [customerId, setCustomerId] = useState('anonymous')

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const customerIdParam = params.get('customer_id')
    if (customerIdParam) {
      setCustomerId(customerIdParam)
    }
  }, [])

  const products = [
    { id: 1, name: 'Laptop', price: 999.99, image: '/images/laptop.svg' },
    { id: 2, name: 'Smartphone', price: 699.99, image: '/images/smartphone.svg' },
    { id: 3, name: 'Headphones', price: 149.99, image: '/images/headphones.svg' },
    { id: 4, name: 'Keyboard', price: 79.99, image: '/images/keyboard.svg' },
    { id: 5, name: 'Mouse', price: 39.99, image: '/images/mouse.svg' },
    { id: 6, name: 'Monitor', price: 299.99, image: '/images/monitor.svg' },
  ]

  const addToCart = (product) => {
    const existingItem = cart.find(item => item.id === product.id)

    // Log add to cart event
    const eventData = {
      event: 'add_to_cart',
      timestamp: new Date().toISOString(),
      product: {
        id: product.id,
        name: product.name,
        price: product.price
      },
      quantity: existingItem ? existingItem.quantity + 1 : 1
    }
    console.log('🛒 Add to Cart Event:', eventData)
    logEventToBackend('add_to_cart', customerId)

    if (existingItem) {
      setCart(cart.map(item =>
        item.id === product.id
          ? { ...item, quantity: item.quantity + 1 }
          : item
      ))
    } else {
      setCart([...cart, { ...product, quantity: 1 }])
    }
  }

  const removeFromCart = (productId) => {
    setCart(cart.filter(item => item.id !== productId))
  }

  const updateQuantity = (productId, quantity) => {
    if (quantity <= 0) {
      removeFromCart(productId)
    } else {
      setCart(cart.map(item =>
        item.id === productId
          ? { ...item, quantity }
          : item
      ))
    }
  }

  const getTotalPrice = () => {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0).toFixed(2)
  }

  const handleCheckoutInitiated = () => {
    // Log checkout initiated event
    const eventData = {
      event: 'checkout_initiated',
      timestamp: new Date().toISOString(),
      cart: cart.map(item => ({
        id: item.id,
        name: item.name,
        price: item.price,
        quantity: item.quantity
      })),
      total: getTotalPrice(),
      itemCount: cart.reduce((sum, item) => sum + item.quantity, 0)
    }
    console.log('🚀 Checkout Initiated Event:', eventData)
    logEventToBackend('checkout_initiated', customerId)
    setShowCheckout(true)
  }

  const handleCheckoutComplete = (formData) => {
    // Log checkout event
    const eventData = {
      event: 'checkout_complete',
      timestamp: new Date().toISOString(),
      customer: {
        name: formData.name,
        email: formData.email,
        phone: formData.phone,
        address: formData.address,
        city: formData.city,
        zipCode: formData.zipCode
      },
      cart: cart.map(item => ({
        id: item.id,
        name: item.name,
        price: item.price,
        quantity: item.quantity,
        subtotal: (item.price * item.quantity).toFixed(2)
      })),
      total: getTotalPrice(),
      itemCount: cart.reduce((sum, item) => sum + item.quantity, 0)
    }
    console.log('✅ Checkout Complete Event:', eventData)
    logEventToBackend('checkout_complete', customerId)

    alert(`Order placed successfully!\n\nName: ${formData.name}\nEmail: ${formData.email}\nTotal: $${getTotalPrice()}`)
    setCart([])
    setShowCheckout(false)
  }

  if (showCheckout) {
    return (
      <div className="app">
        <Checkout
          cart={cart}
          totalPrice={getTotalPrice()}
          onComplete={handleCheckoutComplete}
          onBack={() => setShowCheckout(false)}
        />
      </div>
    )
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Jazz Store</h1>
        <div className="cart-summary">
          <span>Cart: {cart.reduce((sum, item) => sum + item.quantity, 0)} items</span>
          <span>${getTotalPrice()}</span>
        </div>
      </header>

      <main className="main-content">
        <div className="products-section">
          <ProductList products={products} onAddToCart={addToCart} />
        </div>

        <div className="cart-section">
          <Cart
            cart={cart}
            onRemove={removeFromCart}
            onUpdateQuantity={updateQuantity}
            totalPrice={getTotalPrice()}
            onCheckout={handleCheckoutInitiated}
          />
        </div>
      </main>
    </div>
  )
}

export default App
