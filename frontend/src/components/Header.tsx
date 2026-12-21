import {Link} from 'react-router-dom'
import { useCart } from '../cart'
export default function Header(){
    const {itemCount}=useCart()
    return <header>
        <h1>
            Evolve Shop
        </h1>
        <button>Cart ({itemCount})</button>
    </header>
}