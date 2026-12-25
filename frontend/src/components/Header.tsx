import {Link} from 'react-router-dom'
import { useCart } from '../cart'
import AccountMenu from './AccountMenu'
export default function Header(){
    const {itemCount}=useCart()
    return <header>
        <h1>
            Evolve Shop
        </h1>
        <div>
            <Link to="/cart">Cart ({itemCount})</Link>
            <AccountMenu />
        </div>
    </header>
}