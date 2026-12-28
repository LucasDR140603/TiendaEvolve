import {useEffect,useRef,useState} from "react"
import {listProducts,reportProductView,request,type ApiError,type Category,type Product} from "../api"
import ProductCard from "../components/ProductCard"
import ProductModal from "../components/ProductModal"
export default function Catalog(){
    const [categories,setCategories]=useState<Category[]>([])
    const [category,setCategory]=useState<string | undefined>()
    const [items,setItems]=useState<Product[]>([])
    const [nextCursor,setNextCursor]=useState<number | null>(0)
    const [loading,setLoading]=useState<boolean>(false)
    const [error,setError]=useState<string | null>(null)
    const sentinel=useRef<HTMLDivElement>(null)
    const generation=useRef(0)
    const [selected,setSelected]=useState<Product | null>()
    function loadPage(cursor:number){
        const mine=generation.current
        setLoading(true)
        listProducts({category,cursor}).then(
            (page)=>{
                if (mine!==generation.current) return
                setItems((current)=>[...current,...page.items])
                setNextCursor(page.next_cursor)
                setLoading(false)
            },
            (e:ApiError)=>{
                if (mine!==generation.current) return
                setError(e.detail)
                setLoading(false)
            }
        )
        request("/categories").then(
            (res)=>{
                setCategories(res as Category[])
            }
        )
    }
    
    function selectCategory(next:string | undefined){
        if (next===category) return;
        generation.current+=1
        setCategory(next)
        setItems([])
        setNextCursor(0)
        setLoading(false)
        setError(null)
    }
    function openProduct(product:Product){
        setSelected(product)
        reportProductView(product.id)
    }
    function capitalize(str:string) {
        if (!str) return "";
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
    useEffect(()=>{
        const element=sentinel.current
        if (!element || nextCursor===null || loading || error) return
        const observer=new IntersectionObserver(([entry])=>{
            if (entry && entry.isIntersecting) loadPage(nextCursor)
        })
        observer.observe(element)
        return ()=>observer.disconnect()
    },[category,nextCursor,loading,error])
    return (
        <>
            <div className="filters">
                <button className="chip" aria-pressed={category===undefined} onClick={()=>{selectCategory(undefined)}}>
                    All
                </button>
                {categories.map((c)=>(
                    <button key={c.id} className='chip' aria-pressed={category===c.name} onClick={()=>{selectCategory(c.name)}}>
                        {capitalize(c.name)}
                    </button>
                ))}
            </div>
            <br/>
            <div className="grid">
                {items.map((product)=>(
                    <ProductCard key={product.id} product={product} onOpen={()=>openProduct(product)}/>
                ))}
            </div>
            {selected && <ProductModal product={selected} onClose={() => setSelected(null)} />}
            <div ref={sentinel} className="sentinel"/>
            {loading && <p className='status'>Loading...</p>}
            {error && (
                <p className='status error'>
                    {error}{" "}
                    <button className="chip" onClick={()=>{setError(null)}}>Try again</button>
                </p>
            )}
        </>
    )
}