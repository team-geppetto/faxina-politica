import { createContext, useContext } from "react";
import { OFFICES, type Office, type OfficeMeta } from "./data";

/** Cargo atual (rótulos cargo-aware) disponível para toda a árvore de componentes. */
export const OfficeContext = createContext<OfficeMeta>(OFFICES.camara);

export function useOffice(): OfficeMeta {
  return useContext(OfficeContext);
}

export function officeMeta(office: Office): OfficeMeta {
  return OFFICES[office];
}
