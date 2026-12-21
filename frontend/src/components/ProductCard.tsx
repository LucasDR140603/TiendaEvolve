import type { Product } from "../api";

export default function ProductCard({product}:{product:Product}){
    return <article className="product-card">
        <div>
            <img src={product.image_url} style={{width:'100%'}}/>
        </div>
        <div>
            <h2>{product.name}</h2>
            <p>{product.price_cents/100} €</p>
        </div>
    </article>
}