// ==UserScript==
// @name         Claude Code Web — Dead Zone Fix
// @namespace    https://claude.ai
// @version      1.0.0
// @description  Fixes the black dead-zone strips beside the sidebar and text input on claude.ai
// @author       buttonmasher6969420
// @match        https://claude.ai/*
// @grant        GM_addStyle
// @run-at       document-start
// ==/UserScript==

(function () {
  'use strict';

  const css = `
    /* 1. Root background — prevents dark bleed-through in clipped areas */
    .dframe-root {
      background-color: var(--bg-100, #0e0e10) !important;
    }

    /* 2. overflow-x:clip → overflow-x:hidden on primary pane wrapper
          clip skips BFC creation, so paint leaks to parent background;
          hidden forces a proper BFC and hides cleanly */
    .dframe-pane.dframe-primary > .flex-1.min-h-0.relative.flex.flex-col {
      overflow-x: hidden !important;
    }

    /* 3. Sidebar fills its exact allocated column — no gap strip */
    .dframe-sidebar {
      min-width: var(--df-sidebar-width, 296px);
      max-width: var(--df-sidebar-width, 296px);
      background-color: var(--bg-100, #0e0e10);
    }

    /* 4. No gap between sidebar and content area */
    .dframe-content-inner {
      gap: 0 !important;
    }

    /* 5. Content host is flush — no padding showing root background */
    .dframe-content-host {
      padding: 0 !important;
    }
  `;

  if (typeof GM_addStyle !== 'undefined') {
    GM_addStyle(css);
  } else {
    const style = document.createElement('style');
    style.textContent = css;
    (document.head || document.documentElement).appendChild(style);
  }
})();
