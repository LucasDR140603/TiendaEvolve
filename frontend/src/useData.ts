import { useEffect, useState } from "react"
import type { ApiError } from "./api"
export type State<T> =
  | { phase: "loading" }
  | { phase: "ready"; data: T }
  | { phase: "error"; status: number; detail: string }

export function useData<T>(load:()=>Promise<T>,deps: unknown[]=[]):State<T>{
    const [state,setState]=useState<State<T>>({phase:"loading"})
    useEffect(() => {
        let stale = false;
        setState({ phase: "loading" });
        load().then(
            (data) => {
                if (!stale) setState({ phase: "ready", data });
            },
            (e: ApiError) => {
                if (!stale) setState({ phase: "error", status: e.status, detail: e.detail });
            },
        )
        return () => {
            stale = true;
        }
    }, deps)
    return state
}