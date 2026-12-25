import { createContext,useContext,useEffect,useState,type ReactNode } from "react";
import {type ApiError, type Cart,type PlacedOrder, CART_TOKEN_KEY, getCart, createCart, setCartItem, removeCartItem, createOrder} from './api'
type CartValue={
    cart: Cart | null
    itemCount: number
    error: string | null
    clearError:()=>void
    setQuantity:(productId:number,quantity:number)=>Promise<void>
    removeItem:(productId:number)=>Promise<void>
    placeOrder:()=>Promise<PlacedOrder | null>
}
const CartContext=createContext<CartValue | null>(null)

export function useCart():CartValue{
    const value=useContext(CartContext)
    if (value==null) throw new Error("useCart used outside CartProvider")
    return value
}

export function CartProvider({children}:{children:ReactNode}){
    const [cart,setCart]=useState<Cart | null>(null)
    const [error,setError]=useState<string | null>(null)
    useEffect(()=>{
        if (!localStorage.getItem(CART_TOKEN_KEY)) return;
        getCart().then(setCart,(e:ApiError)=>{
            if (e.status===404) localStorage.removeItem(CART_TOKEN_KEY)
        })
    },[])
    async function run(action:()=>Promise<Cart>){
        setError(null)
        try{
            setCart(await action())
        } catch (e){
            setError((e as ApiError).detail)
        }
    }
    async function setQuantity(productId: number, quantity: number){
        await run(async()=>{
            if (!localStorage.getItem(CART_TOKEN_KEY)){
                localStorage.setItem(CART_TOKEN_KEY,(await createCart()).token)
            }
            return setCartItem(productId,quantity)
        })
    }
    async function removeItem(productId:number){
        await run(()=>removeCartItem(productId))
    }
    async function placeOrder(): Promise<PlacedOrder | null> {
        setError(null);
        try {
            const order = await createOrder();
            localStorage.removeItem(CART_TOKEN_KEY);
            setCart(null);
            return order;
        } catch (e) {
            setError((e as ApiError).detail);
            return null;
        }
    }
    const itemCount=cart?.items.reduce((total,item)=>total+item.quantity,0)??0
    return (
        <CartContext.Provider
            value={{
                cart,
                itemCount,
                error,
                clearError:()=>setError(null),
                setQuantity,
                removeItem,
                placeOrder
            }}>
            {children}
        </CartContext.Provider>
    )
}