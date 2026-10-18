import { createContext, useContext, useReducer, type Dispatch, type ReactNode } from "react";
import {
  initialPrototype,
  prototypeReducer,
  type PrototypeAction,
  type PrototypeState,
} from "./state";

const PrototypeContext = createContext<{
  state: PrototypeState;
  dispatch: Dispatch<PrototypeAction>;
} | null>(null);

export function PrototypeProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(prototypeReducer, undefined, initialPrototype);
  return (
    <PrototypeContext.Provider value={{ state, dispatch }}>{children}</PrototypeContext.Provider>
  );
}

export function usePrototype() {
  const context = useContext(PrototypeContext);
  if (!context) throw new Error("PrototypeProvider is required");
  return context;
}
