import { h, type FunctionalComponent } from 'vue'
import DefaultTheme from 'vitepress/theme'
import '../ocots-tokens.css'
import './custom.css'

// The personal sites behave as one site on different subdomains: the shared navigation bar
// (vitepress/nav.ts) links them with absolute URLs, which VitePress would open in a new tab.
// Here, every link that stays inside the current site is rewritten to a relative one, so
// same-subdomain URLs keep the router (no reload), and links between the sites open in the
// same tab (browser navigation instead of a router push).
const OWN = ['ocots.github.io', 'ocourses.github.io', 'oresearchlab.github.io']
const localPath = (u: URL) => u.pathname + u.search + u.hash

const Layout: FunctionalComponent = (_, { slots }) => h(DefaultTheme.Layout, null, slots)

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp() {
    if (typeof window === 'undefined') return
    document.addEventListener(
      'click',
      (e) => {
        const ev = e as MouseEvent
        if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.defaultPrevented) return
        const a = (e.target as Element)?.closest?.('a') as HTMLAnchorElement | null
        if (!a?.href) return
        const u = new URL(a.href)
        if (u.origin === location.origin) {
          // Open the page through the router, without a reload.
          if (a.getAttribute('target') === '_blank' || u.href !== u.pathname) a.setAttribute('href', localPath(u))
        } else if (OWN.includes(u.hostname)) {
          // Sister site: same tab, real navigation.
          e.preventDefault()
          a.target = '_self'
          window.open(u.href, '_self')
        }
      },
      { capture: true },
    )
  },
}
