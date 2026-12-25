import Catalog from './pages/Catalog.tsx'
import Header from './components/Header.tsx'
import { CartProvider } from './cart.tsx'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Cart from './pages/Cart.tsx'
import { SessionProvider } from './session.tsx'
import Auth from './pages/Auth.tsx'
import Account from './pages/Account.tsx'

export default function App(){
    return (
        <>
            <BrowserRouter>
                <SessionProvider>
                    <CartProvider>
                        <Header/>
                        <main>
                            <Routes>
                                <Route path="/" element={<Catalog />} />
                                <Route path="/cart" element={<Cart />} />
                                <Route path="/auth" element={<Auth />} />
                                <Route path="/account" element={<Account/>}/>
                            </Routes>
                        </main>
                    </CartProvider>
                </SessionProvider>
            </BrowserRouter>
        </>
    )
}