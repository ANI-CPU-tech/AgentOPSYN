/** localStorage key for the theme preference. No value means "system". */
export const THEME_STORAGE_KEY = 'runwise.theme';

/**
 * Runs in <head> before the first paint, so a saved or OS dark theme never flashes light.
 * Mirrors resolve() in lib/theme.ts.
 */
export const THEME_SCRIPT = `(function(){var p=null;try{p=localStorage.getItem(${JSON.stringify(THEME_STORAGE_KEY)})}catch(e){}var d=p==="dark"||(p!=="light"&&window.matchMedia("(prefers-color-scheme: dark)").matches);document.documentElement.setAttribute("data-theme",d?"dark":"light")})()`;
