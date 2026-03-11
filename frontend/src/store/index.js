/**
 * Zustand global store — holds UI state such as the selected alert and sidebar open state.
 * Server state (packages, alerts) is managed by React Query.
 */
import { create } from "zustand";

const useStore = create((set) => ({
  selectedAlertId: null,
  setSelectedAlertId: (id) => set({ selectedAlertId: id }),

  sidebarOpen: true,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
}));

export default useStore;
