import Catalog from './pages/Catalog.tsx'
import Header from './components/Header.tsx'
import { CartProvider } from './cart.tsx'
import { BrowserRouter } from 'react-router-dom'

export default function App(){
    return (
        <>
            <BrowserRouter>
                <CartProvider>
                    <Header/>
                    <main>
                        <Catalog/>
                    </main>
                </CartProvider>
            </BrowserRouter>
        </>
    )
}