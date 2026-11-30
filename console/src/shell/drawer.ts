/** A phone's drawer, opened from the header a page wears: the shell holds it, the header asks for it. */

import { createContext, useContext } from "react";

const OpenDrawer = createContext<(() => void) | null>(null);

export const DrawerOpener = OpenDrawer.Provider;

/** What opens the drawer, or null outside the shell (a desk's page never asks). */
export function useOpenDrawer(): (() => void) | null {
  return useContext(OpenDrawer);
}
