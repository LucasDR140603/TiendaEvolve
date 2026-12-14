import Catalog from './pages/Catalog.tsx'
import Header from './components/Header.tsx'

export default function App(){
    return (
        <>
            <Header/>
            <main>
                <Catalog/>
            </main>
        </>
    )
}