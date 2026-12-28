import type { Product } from "../api";
import { useRef,useEffect } from "react";
import PriceHistory from "./PriceHistory";
export default function ProductModal({product,onClose}:{product:Product,onClose:()=>void}){
    const dialog=useRef<HTMLDialogElement>(null)
    useEffect(()=>{
        dialog.current?.showModal()
    })
    return (
        <dialog 
            ref={dialog}
            className='modal'
            aria-labelledby="product-modal-title"
            onClose={onClose}
            onClick={(event)=>{
                if (event.target===dialog.current) dialog.current?.close()
            }}
        >
            <div className="modal-body">
                <img
                    className="modal-image"
                    src={product.image_url}
                    alt={product.name}
                    width="400"
                    height="300"
                />
                <div className="modal-text">
                    <h2 id="product-modal-title">{product.name}</h2>
                    <p className="modal-price">{product.price_cents}</p>
                    {product.stock>0?(
                        <span className="badge badge-ok">In stock</span>
                    ):(
                        <span className="badge">Out of stock</span>
                    )}
                    <p className="modal-description">{product.description}</p>
                </div>
            </div>
            <PriceHistory productId={product.id} />
            <button
                type="button"
                className="modal-close"
                aria-label="close"
                onClick={()=>dialog.current?.close()}
            >
                &times;
            </button>
        </dialog>
    )
}