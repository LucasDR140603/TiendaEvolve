import {createContext,useContext,useEffect,useState,type ReactNode} from 'react'
import { AUTH_TOKEN_KEY,getMe,listAddresses,registerUser,saveAddress,signIn,signOut,type User, type ApiError, type Address, type AddressInput, type AddressKind, deleteAddress} from './api'

type SessionValue = {
  user: User | null;
  loading: boolean;
  addresses: Address[] | null;
  shippingAddress: Address | null;
  signIn: (email: string, password: string) => Promise<string | null>;
  register: (email: string, password: string, fullName: string) => Promise<string | null>;
  signOut: () => Promise<void>;
  saveAddress: (kind: AddressKind, values: AddressInput) => Promise<string | null>;
  removeAddress: (kind: AddressKind) => Promise<string | null>;
};

const SessionContext=createContext<SessionValue | null>(null)

export function useSession():SessionValue{
    const value=useContext(SessionContext)
    if (value===null) throw new Error("useSession used outlide SessionProvider")
    return value
}

export function SessionProvider({children}:{children:ReactNode}){
    const [user,setUser]=useState<User | null>(null)
    const [addresses, setAddresses] = useState<Address[] | null>(null)
    const [loading,setLoading]=useState(true)
    useEffect(()=>{
        if (!localStorage.getItem(AUTH_TOKEN_KEY)) {
            setLoading(false);
            return;
        }
        getMe()
            .then(setUser)
            .catch(() => setUser(null))
            .finally(() => setLoading(false));
    },[])
    useEffect(() => {
        if (!user) {
            setAddresses(null)
            return
        }
        listAddresses().then(setAddresses, () => setAddresses([]));
    }, [user])
    async function doSignIn(email: string, password: string): Promise<string | null> {
        try {
            const { token } = await signIn(email, password);
            localStorage.setItem(AUTH_TOKEN_KEY, token);
            setUser(await getMe());
            return null;
        } catch (e) {
            return (e as ApiError).detail;
        }
    }
    async function doRegister(
        email: string,
        password: string,
        fullName: string,
    ): Promise<string | null> {
        try {
            await registerUser(email, password, fullName);
            return doSignIn(email, password);
        } catch (e) {
            return (e as ApiError).detail;
        }
    }
    async function doSignOut() {
        await signOut().catch(() => undefined);
        localStorage.removeItem(AUTH_TOKEN_KEY);
        setUser(null);
    }
    async function doSaveAddress(kind:AddressKind,values:AddressInput):Promise<string | null>{
        try {
            const saved = await saveAddress(kind, values);
            setAddresses((current) => [...(current ?? []).filter((a) => a.kind !== kind), saved]);
            return null;
        } catch (e) {
            return (e as ApiError).detail;
        }
    }
    async function doRemoveAddress(kind: AddressKind): Promise<string | null> {
        try {
            await deleteAddress(kind);
            setAddresses((current) => (current ?? []).filter((a) => a.kind !== kind));
            return null;
        } catch (e) {
            return (e as ApiError).detail;
        }
    }
    return (
    <SessionContext.Provider
        value={{
            user,
            loading,
            addresses,
            shippingAddress: addresses?.find((a) => a.kind === "shipping") ?? null,
            signIn: doSignIn,
            register: doRegister,
            signOut: doSignOut,
            saveAddress: doSaveAddress,
            removeAddress: doRemoveAddress,
        }}
        >
        {children}
        </SessionContext.Provider>
    );
}
