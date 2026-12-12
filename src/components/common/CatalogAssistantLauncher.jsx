import { useEffect, useRef, useState } from "react";
import { MessageCircle } from "lucide-react";
import { useLocation } from "react-router-dom";
import authService from "../../services/AuthService";
import CatalogAssistant from "../SellerDashboard/CatalogAssistant";

function chatIdentity() {
  const user = authService.getCurrentUser();
  return user ? `${user.role}:${user.id}` : "guest";
}

export default function CatalogAssistantLauncher() {
  const location = useLocation();
  const openAfterLogin = location.state?.openCustomerCatalogAssistant === true;
  const [isOpen, setIsOpen] = useState(openAfterLogin);
  const [identity, setIdentity] = useState(chatIdentity);
  const launcher = useRef(null);
  const widget = useRef(null);
  const panel = useRef(null);
  const wasOpen = useRef(false);

  useEffect(() => {
    const syncIdentity = () => setIdentity(chatIdentity());
    window.addEventListener("userStateChanged", syncIdentity);
    syncIdentity();
    return () => window.removeEventListener("userStateChanged", syncIdentity);
  }, []);

  useEffect(() => {
    if (openAfterLogin) setIsOpen(true);
  }, [location.key, openAfterLogin]);

  useEffect(() => {
    if (isOpen) panel.current?.focus();
    else if (wasOpen.current) launcher.current?.focus();
    wasOpen.current = isOpen;
  }, [isOpen]);

  useEffect(() => {
    const viewport = window.visualViewport;
    const navbar = document.getElementById("agrilink-navbar");
    const element = widget.current;

    function fitPanel() {
      const layoutHeight = document.documentElement.clientHeight;
      const viewportHeight = viewport?.height ?? layoutHeight;
      const keyboardOffset = Math.max(0, layoutHeight - viewportHeight - (viewport?.offsetTop ?? 0));
      const topSpace = keyboardOffset > 0 ? 0 : navbar?.offsetHeight ?? 0;
      element.style.setProperty("--chat-keyboard", `${keyboardOffset}px`);
      const bottomOffset = Number.parseFloat(window.getComputedStyle(element).bottom);
      const bottomSpace = Number.isFinite(bottomOffset) ? Math.max(0, bottomOffset - keyboardOffset) : 12;
      element.style.setProperty("--chat-available-height", `${Math.max(0, viewportHeight - topSpace - bottomSpace - 12)}px`);
    }

    const observer = new ResizeObserver(fitPanel);
    if (navbar) observer.observe(navbar);
    window.addEventListener("resize", fitPanel);
    viewport?.addEventListener("resize", fitPanel);
    viewport?.addEventListener("scroll", fitPanel);
    fitPanel();

    return () => {
      observer.disconnect();
      window.removeEventListener("resize", fitPanel);
      viewport?.removeEventListener("resize", fitPanel);
      viewport?.removeEventListener("scroll", fitPanel);
    };
  }, [location.pathname]);

  function hidePanel() {
    setIsOpen(false);
  }

  return (
    <div ref={widget}
      className="fixed bottom-[calc(max(0.75rem,env(safe-area-inset-bottom))_+_var(--chat-keyboard,0px))] right-3 z-[55] sm:right-6">
      <section
        id="storefront-catalog-chat"
        ref={panel}
        role="dialog"
        aria-label="AgriLink AI Assistant"
        tabIndex={-1}
        hidden={!isOpen}
        onKeyDown={(event) => {
          if (event.key === "Escape") {
            event.stopPropagation();
            hidePanel();
          }
        }}
        style={{ maxHeight: "var(--chat-available-height, calc(100dvh - 7rem))" }}
        className="h-[38rem] w-[calc(100vw_-_1.5rem)] max-w-[25rem] overflow-hidden rounded-2xl border border-emerald-950/15 bg-white shadow-xl outline-none"
      >
        <CatalogAssistant
          key={identity}
          onMinimize={hidePanel}
          onClose={hidePanel}
        />
      </section>
      {!isOpen && <button
        type="button"
        ref={launcher}
        aria-label="Open AgriLink AI Assistant"
        aria-expanded={isOpen}
        aria-controls="storefront-catalog-chat"
        title="AgriLink AI Assistant"
        onClick={() => setIsOpen(true)}
        className="ml-auto flex min-h-12 items-center justify-center gap-2.5 rounded-full border-2 border-white bg-emerald-950 px-4 text-white shadow-lg transition-colors hover:bg-emerald-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 sm:min-h-14 sm:px-5"
      >
        <MessageCircle size={22} aria-hidden="true" />
        <span className="text-sm font-semibold sm:text-base">AgriLink AI Assistant</span>
      </button>}
    </div>
  );
}
