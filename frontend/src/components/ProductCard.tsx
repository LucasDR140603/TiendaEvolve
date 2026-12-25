import type { Product } from "../api";
import { useCart } from "../cart";

export default function ProductCard({product,onOpen}:{product:Product,onOpen:()=>void}){
    const {cart,setQuantity}=useCart()
    const inCart=cart?.items.find((item)=>item.product_id===product.id)?.quantity??0
    return <article className="product-card">
        <div>
            <img src={product.image_url} style={{width:'100%'}}/>
        </div>
        <div>
            <h2 style={{cursor:'pointer'}} onClick={onOpen}>{product.name}</h2>
            <p>{product.price_cents/100} €</p>
        </div>
        <div>
            <button type='button' disabled={product.stock==0} onClick={()=>{setQuantity(product.id,inCart+1)}}>{inCart > 0 ? `Add to cart (${inCart})` : "Add to cart"}</button>
        </div>
    </article>
}