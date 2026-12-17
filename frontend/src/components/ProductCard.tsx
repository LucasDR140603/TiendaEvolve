import type { Product } from "../api";

export default function ProductCard({product}:{product:Product}){
    return <div>
        <img src={product.image_url}/>
    </div>
}