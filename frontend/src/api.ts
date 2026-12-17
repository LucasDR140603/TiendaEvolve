const BASE=import.meta.env.VITE_API_URL??"http://localhost:8000"

export type ApiError={status:number;detail:string};
export async function request<T>(path:string,options?:RequestInit):Promise<T>{
    let response:Response
    try{
        response=await fetch(BASE+path,options)
    }catch{
        throw {status:0,detail:"Could not reach the server"} satisfies ApiError
    }
    if (!response.ok){
        const body=await response.json().catch(()=>null)
        const detail=typeof body?.detail==='string'?body.detail:response.statusText
        throw {status:response.status,detail} satisfies ApiError
    }
    return response.json() as Promise<T>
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