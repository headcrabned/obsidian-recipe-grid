// The browser button. Reads the recipe from the open page, so logins and sites that block downloads work too.
// install_button.py squeezes this into one bookmark: keep comments on their own lines and end statements with ;
(() => {
  const list = x => Array.isArray(x) ? x : x == null ? [] : [x];
  const plain = s => { const d = new DOMParser().parseFromString(String(s), 'text/html'); return d.body.textContent.trim(); };
  const find = n => {
    if (!n || typeof n !== 'object') return null;
    if (!Array.isArray(n) && list(n['@type']).includes('Recipe')) return n;
    for (const v of Object.values(n)) { const r = find(v); if (r) return r; }
    return null;
  };
  const steps = x => list(x).flatMap(i => typeof i === 'string' ? i.split(/\n+/) : i.itemListElement ? ['[' + (i.name || '') + ']', ...steps(i.itemListElement)] : [i.text || i.name || '']);
  let r = null;
  for (const s of document.querySelectorAll('script[type="application/ld+json"]')) {
    try { r = r || find(JSON.parse(s.textContent)); } catch (e) {}
  }
  let text;
  if (r && list(r.recipeIngredient).length) {
    text = '# ' + plain(r.name) + '\nyield: ' + list(r.recipeYield).join(', ') + '  prep: ' + (r.prepTime || 'None') + '  cook: ' + (r.cookTime || 'None') + '  total: ' + (r.totalTime || 'None')
      + '\n\n## Ingredients\n' + list(r.recipeIngredient).map(i => '- ' + plain(i)).join('\n')
      + '\n\n## Steps\n' + steps(r.recipeInstructions).map(plain).filter(Boolean).map((s, i) => (i + 1) + '. ' + s).join('\n');
  } else {
    text = String(getSelection()).trim() || (document.querySelector('main, article') || document.body).innerText;
    const amounts = new Set(text.toLowerCase().match(/(\d|[½⅓⅔¼¾⅛]|\ban?|\bone|\btwo|\bhalf)[\s-]*(cups?|tbsps?|tablespoons?|tsps?|teaspoons?|oz|ounces?|lbs?|pounds?|g|grams?|kg|ml|cl|lit(er|re)s?|quarts?|pints?|shots?|jiggers?|parts?|dash(es)?|splash|pinch|cloves?|cans?|sticks?|sprigs?)\b/g));
    if (amounts.size < 2) { alert("This doesn't look like a recipe, so nothing was sent.\n\nIf it is one, select the recipe text and press the button again."); return; }
  }
  // one command-line argument holds at most 128 KB on Linux
  let link;
  do { link = 'recipe:' + encodeURIComponent(JSON.stringify({ url: location.href.split('#')[0], text })); text = text.slice(0, text.length * 0.8); } while (link.length > 100000);
  location.href = link;
})();
