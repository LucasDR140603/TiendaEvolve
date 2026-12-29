const BASE=import.meta.env.VITE_API_URL??"http://localhost:8000"

export type ApiError={status:number;detail:string};
export const CART_TOKEN_KEY = "cart_token";
export const AUTH_TOKEN_KEY = "auth_token";
export async function request<T>(path:string,options?:RequestInit):Promise<T>{
    const cartToken = localStorage.getItem(CART_TOKEN_KEY);
    const authToken = localStorage.getItem(AUTH_TOKEN_KEY);
    const headers: Record<string, string> = {
        ...(options?.body ? { "Content-Type": "application/json" } : {}),
        ...(cartToken ? { "X-Cart-Token": cartToken } : {}),
        ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    };
    let response:Response
    try{
        response=await fetch(BASE+path,{...options,headers})
    }catch{
        throw {status:0,detail:"Could not reach the server"} satisfies ApiError
    }
    if (response.status === 401 && authToken) localStorage.removeItem(AUTH_TOKEN_KEY);
    if (response.status === 204) return undefined as T;
    if (!response.ok){
        const body=await response.json().catch(()=>null)
        const detail=typeof body?.detail==='string'?body.detail:response.statusText
        throw {status:response.status,detail} satisfies ApiError
    }
    return response.json() as Promise<T>
}
export type User = { id: number; email: string; full_name: string; created_at: string };

export type Category={
    id:number
    name:string
}
export type Product={
    id:number
    name:string
    description:string
    category_id:number
    price_cents:number
    stock:number
    image_url:string
}
export type ProductPage={items:Product[];next_cursor:number | null}
export type CartItem = {
  product_id: number;
  name: string;
  image_url: string;
  price_cents: number;
  quantity: number;
  subtotal_cents: number;
};

export type AddressKind = "shipping" | "billing";

export type Address = {
  id: number;
  kind: AddressKind;
  recipient_name: string;
  street: string;
  city: string;
  postal_code: string;
  country: string;
};
export type AddressInput = Omit<Address, "id" | "kind">;

export type OrderItem = {
  product_id: number;
  name: string;
  quantity: number;
  price_cents: number;
};
export type Order = {
  id: number;
  customer_email: string;
  status: string;
  total_cents: number;
  created_at: string;
  payment_intent_id:string | null;
  // The address this order went to, as it was on the day. Null for an order placed
  // without signing in.
  shipping_address: Address | null;
  items: OrderItem[];
};

export type PlacedOrder = Order & { checkout_url: string };
export type Cart = { token: string; items: CartItem[]; total_cents: number };
export type PriceChange = {
  changed_at: string;
  previous_price_cents: number;
  price_cents: number;
};

export const getCart=()=>request<Cart>("/cart")
export const createCart=()=>request<Cart>("/cart",{method:"POST"})
export const setCartItem=(productId:number,quantity:number)=>
    request<Cart>(`/cart/items/${productId}`,{
        method:"PUT",
        body:JSON.stringify({quantity})
    })
export const removeCartItem=(productId:number)=>request<Cart>(`/cart/items/${productId}`,{method:"DELETE"})
export const createOrder = () => request<PlacedOrder>("/orders", { method: "POST" });
export const listOrders=()=>request<Order[]>('/orders')
export function listProducts({category,cursor}:{category?:string;cursor?:number}={}):Promise<ProductPage>{
    const params=new URLSearchParams()
    if (category) params.set("category",category)
    if (cursor!==undefined) params.set("cursor",String(cursor))
    const query=params.toString()
    return request<ProductPage>(`/products/${query?`?${query}`:""}`)
}

export const getProduct=(id:number)=>request<Product>(`/products/${id}`)

export function reportProductView(id:number){
    fetch(`${BASE}/products/${id}/views`,{method:"POST"}).catch(()=>{})
}

export const getMe=()=>request<User>("/me")
export const registerUser=(email:string,password:string,fullname:string)=>request<User>("/users",{
    method:"POST",
    body: JSON.stringify({email,password,full_name:fullname})
})
export const signOut = () => request<void>("/logout", { method: "POST" });
export const signIn = (email: string, password: string) =>
  request<{ token: string }>("/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
export const listAddresses = () => request<Address[]>("/me/addresses");
export const saveAddress = (kind: AddressKind, address: AddressInput) =>
  request<Address>(`/me/addresses/${kind}`, {
    method: "PUT",
    body: JSON.stringify(address),
  });

export const deleteAddress = (kind: AddressKind) =>
  request<void>(`/me/addresses/${kind}`, { method: "DELETE" });

export const getPriceHistory = (id: number) =>
  request<PriceChange[]>(`/products/${id}/price-history`);