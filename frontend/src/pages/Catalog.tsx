import {useEffect,useRef,useState} from "react"
import {listProducts,reportProductView,type ApiError,type Product} from "../api"
import ProductCard from "../components/ProductCard"
const CATEGORIES=["laptops","monitors","peripherals","storage","networking"]
export default function Catalog(){
    const [category,setCategory]=useState<string | undefined>()
    const [items,setItems]=useState<Product[]>([])
    const [nextCursor,setNextCursor]=useState<number | null>(0)
    const [loading,setLoading]=useState<boolean>(false)
    const [error,setError]=useState<string | null>(null)
    const sentinel=useRef<HTMLDivElement>(null)
    const generation=useRef(0)
    const [selected,setSelected]=useState<Product | undefined>()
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
                {CATEGORIES.map((c)=>(
                    <button key={c} className='chip' aria-pressed={category===c} onClick={()=>{selectCategory(c)}}>
                        {c}
                    </button>
                ))}
            </div>
            <br/>
            <div className="grid">
                {items.map((product)=>(
                    <ProductCard key={product.id} product={product}/>
                ))}
            </div>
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